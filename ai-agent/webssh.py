"""Browser SSH: a WebSocket <-> pseudo-terminal relay to the system `ssh` client.

The browser terminal (xterm.js) talks to /api/ssh/ws over a WebSocket. The agent starts
    ssh -F /dev/null -o UserKnownHostsFile=data/ssh/known_hosts -o StrictHostKeyChecking=ask ... -p PORT -- USER@HOST
in a pseudo-terminal and relays bytes both ways. Passwords, key passphrases and the host-key question are typed
by the analyst in the terminal itself and go straight to ssh: the agent never sees, stores or logs them.

Limits: signed-in users only, same-origin WebSocket only (no cross-site hijacking), only hosts that are in the
Systems monitor device list, no agent / port / X11 forwarding, no ProxyCommand, a cap on concurrent sessions,
and an idle timeout. Every session start and end is written to the audit log.
Needs Linux or macOS (pty) and the OpenSSH client (apt install openssh-client).
"""
import base64
import hashlib
import json
import os
import select
import shutil
import signal
import socket
import struct
import threading
import time
import warnings

import config_store

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_FRAME = 1 << 20
_sessions = {}
_lock = threading.Lock()


def available():
    """(ok, reason)"""
    if os.name != "posix":
        return False, "browser SSH needs Linux or macOS (pseudo-terminals)"
    if not shutil.which("ssh"):
        return False, "the OpenSSH client is not installed (sudo apt install -y openssh-client)"
    return True, ""


def sessions():
    with _lock:
        return [{k: v for k, v in s.items() if k != "pid"} for s in _sessions.values()]


def known_hosts_path():
    d = config_store.DATA_DIR / "ssh"
    d.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(d, 0o700)
    except OSError:
        pass
    p = d / "known_hosts"
    if not p.exists():
        p.touch(mode=0o600)
    return p


def accept_key(key):
    return base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()


# ------------------------------------------------------------------ WebSocket frames

def _encode(payload, opcode=2):
    n = len(payload)
    if n < 126:
        head = struct.pack("!BB", 0x80 | opcode, n)
    elif n < 65536:
        head = struct.pack("!BBH", 0x80 | opcode, 126, n)
    else:
        head = struct.pack("!BBQ", 0x80 | opcode, 127, n)
    return head + payload


def _unmask(data, mask):
    n = len(data)
    if not n:
        return b""
    m = (mask * (n // 4 + 1))[:n]
    return (int.from_bytes(data, "big") ^ int.from_bytes(m, "big")).to_bytes(n, "big")


class FrameReader:
    """Incremental parser of client frames (which must be masked)."""

    def __init__(self):
        self.buf = b""
        self.frag = b""
        self.frag_op = None

    def feed(self, data):
        self.buf += data
        out = []
        while True:
            b = self.buf
            if len(b) < 2:
                break
            fin, op = b[0] & 0x80, b[0] & 0x0F
            masked, n = b[1] & 0x80, b[1] & 0x7F
            i = 2
            if n == 126:
                if len(b) < 4:
                    break
                n, i = struct.unpack("!H", b[2:4])[0], 4
            elif n == 127:
                if len(b) < 10:
                    break
                n, i = struct.unpack("!Q", b[2:10])[0], 10
            if not masked:
                raise ValueError("client frames must be masked")
            if n > MAX_FRAME:
                raise ValueError("frame too large")
            if len(b) < i + 4 + n:
                break
            mask = b[i:i + 4]
            data = _unmask(b[i + 4:i + 4 + n], mask)
            self.buf = b[i + 4 + n:]
            if op == 0:                              # continuation
                self.frag += data
                if len(self.frag) > MAX_FRAME:
                    raise ValueError("message too large")
                if fin:
                    out.append((self.frag_op, self.frag))
                    self.frag, self.frag_op = b"", None
            elif op in (1, 2) and not fin:
                self.frag, self.frag_op = data, op
            else:
                out.append((op, data))
        return out


# ------------------------------------------------------------------ session

def ssh_args(user, host, port):
    kh = known_hosts_path()
    return [shutil.which("ssh") or "ssh", "-F", "/dev/null",
            "-o", f"UserKnownHostsFile={kh}", "-o", "GlobalKnownHostsFile=/dev/null",
            "-o", "StrictHostKeyChecking=ask", "-o", "ProxyCommand=none", "-o", "ProxyJump=none",
            "-o", "ForwardAgent=no", "-o", "ForwardX11=no", "-o", "ClearAllForwardings=yes",
            "-o", "PermitLocalCommand=no", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=30",
            "-o", "ServerAliveCountMax=3", "-o", "LogLevel=ERROR",
            "-p", str(int(port)), "--", f"{user}@{host}"]


def run(sock, user, host, port, actor, device_name="", idle_minutes=30, cols=120, rows=32):
    """Relay one terminal session. Blocks until the session ends. sock: the upgraded client socket."""
    import fcntl
    import pty
    import termios

    sid = os.urandom(6).hex()
    args = ssh_args(user, host, port)
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "TERM": "xterm-256color", "LANG": os.environ.get("LANG", "C.UTF-8"),
           "HOME": str(known_hosts_path().parent)}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)   # fork in a threaded server: the child execs at once
        pid, fd = pty.fork()
    if pid == 0:                                              # child
        try:
            os.execve(args[0], args, env)
        finally:
            os._exit(127)
    try:
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    except OSError:
        pass
    started = time.time()
    with _lock:
        _sessions[sid] = {"id": sid, "actor": actor, "user": user, "host": host, "port": port, "name": device_name,
                          "started": config_store.now_iso(), "pid": pid}
    config_store.audit(actor, "ssh", "session_start", f"{user}@{host}:{port}", detail=device_name)
    reader = FrameReader()
    sock.settimeout(None)
    last = time.monotonic()
    reason = "closed"
    sent = recv = 0

    def send(payload, opcode=2):
        sock.sendall(_encode(payload, opcode))

    try:
        send(json.dumps({"type": "ready", "host": host, "user": user}).encode(), 1)
        while True:
            pending = getattr(sock, "pending", lambda: 0)()     # TLS: bytes already decrypted
            r, _, _ = select.select([sock, fd], [], [], 0 if pending else 1.0)
            if pending and sock not in r:
                r.append(sock)
            if time.monotonic() - last > idle_minutes * 60:
                reason = f"idle for {idle_minutes} min"
                send(f"\r\n\x1b[33m[session closed: idle for {idle_minutes} minutes]\x1b[0m\r\n".encode())
                break
            if fd in r:
                try:
                    data = os.read(fd, 65536)
                except OSError:
                    data = b""
                if not data:
                    reason = "ssh exited"
                    break
                recv += len(data)
                send(data)
            if sock in r:
                try:
                    data = sock.recv(65536)
                except (OSError, socket.timeout):
                    data = b""
                if not data:
                    reason = "browser closed"
                    break
                last = time.monotonic()
                stop = False
                for op, payload in reader.feed(data):
                    if op == 8:
                        stop = True
                        reason = "browser closed"
                        break
                    if op == 9:
                        send(payload, 10)
                    elif op == 2:
                        os.write(fd, payload)
                        sent += len(payload)
                    elif op == 1:
                        try:
                            msg = json.loads(payload.decode("utf-8", "replace"))
                        except ValueError:
                            continue
                        if msg.get("type") == "data":
                            b = str(msg.get("data", "")).encode("utf-8")
                            os.write(fd, b)
                            sent += len(b)
                        elif msg.get("type") == "resize":
                            try:
                                c = max(10, min(int(msg.get("cols", 80)), 500))
                                rw = max(5, min(int(msg.get("rows", 24)), 200))
                                fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rw, c, 0, 0))
                            except (OSError, TypeError, ValueError):
                                pass
                if stop:
                    break
    except ValueError as e:
        reason = f"protocol error: {e}"
    except OSError:
        reason = "connection lost"
    finally:
        for sig in (signal.SIGHUP, signal.SIGTERM):
            try:
                os.kill(pid, sig)
            except OSError:
                pass
        for _ in range(20):
            try:
                if os.waitpid(pid, os.WNOHANG)[0]:
                    break
            except ChildProcessError:
                break
            time.sleep(0.05)
        else:
            try:
                os.kill(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            except OSError:
                pass
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            sock.sendall(_encode(json.dumps({"type": "closed", "reason": reason}).encode(), 1))
            sock.sendall(_encode(struct.pack("!H", 1000), 8))
        except OSError:
            pass
        with _lock:
            _sessions.pop(sid, None)
        config_store.audit(actor, "ssh", "session_end", f"{user}@{host}:{port}",
                           detail=f"{reason}; {int(time.time() - started)} s; {sent} bytes typed, {recv} bytes shown")
