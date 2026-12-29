"""A small, standard-library replacement for the parts of `requests` the VAPT checks use.

The AI Guardians SOC portal runs on the Python standard library only, so the vulnerability-assessment checks
use this module instead of `requests`: get / post / request, a Session with default headers, and a Response with
status_code, headers, text, content, url, cookies, elapsed and history. Proxies from the environment are used
for public targets only; private / loopback targets are always reached directly.
"""
from __future__ import annotations

import ipaddress
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import timedelta
from http.cookies import CookieError, SimpleCookie

MAX_BODY = 5 * 1024 * 1024          # never read more than 5 MB of a response


class RequestException(Exception):
    pass


class ConnectionError(RequestException):  # noqa: A001 - same name as requests
    pass


class SSLError(ConnectionError):
    pass


class Timeout(RequestException):
    pass


class exceptions:                     # requests.exceptions.SSLError etc.
    RequestException = RequestException
    ConnectionError = ConnectionError
    SSLError = SSLError
    Timeout = Timeout


class Cookie:
    def __init__(self, name, value, secure, rest):
        self.name, self.value, self.secure, self._rest = name, value, secure, rest

    def has_nonstandard_attr(self, name):
        return name.lower() in {k.lower() for k in self._rest}


class CookieJar(list):
    def keys(self):
        return [c.name for c in self]

    def get(self, name, default=None):
        return next((c.value for c in self if c.name == name), default)


class Headers(dict):
    """Case-insensitive header map (last value wins, like requests)."""

    def __init__(self, pairs=()):
        super().__init__()
        self._names = {}
        for k, v in pairs:
            self[k] = v

    def __setitem__(self, k, v):
        low = k.lower()
        old = self._names.get(low)
        if old is not None and old != k:
            super().__delitem__(old)
        self._names[low] = k
        super().__setitem__(k, v)

    def __getitem__(self, k):
        return super().__getitem__(self._names[k.lower()])

    def __contains__(self, k):
        return isinstance(k, str) and k.lower() in self._names

    def get(self, k, default=None):
        return self[k] if k in self else default


class Response:
    def __init__(self, url, status, headers, body, elapsed, history):
        self.url, self.status_code, self.content = url, status, body
        self.headers = Headers(headers)
        self.elapsed, self.history = timedelta(seconds=elapsed), history
        self.ok = 200 <= status < 400
        self.cookies = CookieJar()
        for k, v in headers:
            if k.lower() != "set-cookie":
                continue
            jar = SimpleCookie()
            try:
                jar.load(v)
            except CookieError:
                continue
            for name, m in jar.items():
                rest = {}
                if m["httponly"]:
                    rest["HttpOnly"] = None
                if m["samesite"]:
                    rest["SameSite"] = m["samesite"]
                self.cookies.append(Cookie(name, m.value, bool(m["secure"]), rest))

    @property
    def encoding(self):
        ctype = self.headers.get("Content-Type", "") or ""
        for part in ctype.split(";"):
            k, _, v = part.strip().partition("=")
            if k.lower() == "charset" and v:
                return v.strip('"')
        return "utf-8"

    @property
    def text(self):
        try:
            return self.content.decode(self.encoding, errors="replace")
        except LookupError:
            return self.content.decode("utf-8", errors="replace")

    def json(self):
        import json
        return json.loads(self.text)


def _is_private(host):
    try:
        addrs = {i[4][0].split("%")[0] for i in socket.getaddrinfo(host, None)}
        return all(ipaddress.ip_address(a).is_private or ipaddress.ip_address(a).is_loopback for a in addrs)
    except (OSError, ValueError):
        return False


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


class _Track(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        self.chain = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.chain.append((req.full_url, code))
        if len(self.chain) > 10:
            raise urllib.error.HTTPError(req.full_url, code, "too many redirects", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(method, url, *, params=None, data=None, headers=None, timeout=15, allow_redirects=True, verify=True,
            **_ignored):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params, doseq=True)
    body = None
    hdrs = {"User-Agent": "AI-Guardians-SOC-VA/1.0", "Accept": "*/*"}
    hdrs.update(headers or {})
    if data is not None:
        if isinstance(data, dict):
            body = urllib.parse.urlencode(data, doseq=True).encode()
            hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
        else:
            body = data if isinstance(data, bytes) else str(data).encode()
    host = urllib.parse.urlsplit(url).hostname or ""
    ctx = ssl.create_default_context() if verify else ssl._create_unverified_context()  # noqa: S323 - operator choice
    track = _Track() if allow_redirects else _NoRedirect()
    handlers = [urllib.request.HTTPSHandler(context=ctx), track]
    if _is_private(host):
        handlers.append(urllib.request.ProxyHandler({}))
    opener = urllib.request.build_opener(*handlers)
    req = urllib.request.Request(url, data=body, headers=hdrs, method=method.upper())
    start = time.time()
    try:
        resp = opener.open(req, timeout=timeout)
        status, final, raw_headers = resp.status, resp.geturl(), list(resp.headers.items())
        content = resp.read(MAX_BODY)
        resp.close()
    except urllib.error.HTTPError as e:      # 4xx / 5xx / unfollowed 3xx are responses, not errors
        status, final, raw_headers = e.code, e.geturl() or url, list((e.headers or {}).items())
        try:
            content = e.read(MAX_BODY) if e.fp else b""
        except Exception:  # noqa: BLE001
            content = b""
    except urllib.error.URLError as e:
        reason = e.reason
        if isinstance(reason, ssl.SSLError) or isinstance(reason, ssl.CertificateError):
            raise SSLError(str(reason)) from None
        if isinstance(reason, (socket.timeout, TimeoutError)):
            raise Timeout(str(reason)) from None
        raise ConnectionError(str(reason)) from None
    except ssl.SSLError as e:
        raise SSLError(str(e)) from None
    except (socket.timeout, TimeoutError) as e:
        raise Timeout(str(e)) from None
    except (OSError, ValueError) as e:
        raise ConnectionError(str(e)) from None
    history = [Response(u, c, [], b"", 0, []) for u, c in getattr(track, "chain", [])]
    return Response(final, status, raw_headers, content, time.time() - start, history)


def get(url, **kw):
    return request("GET", url, **kw)


def post(url, data=None, **kw):
    return request("POST", url, data=data, **kw)


def head(url, **kw):
    kw.setdefault("allow_redirects", False)
    return request("HEAD", url, **kw)


def options(url, **kw):
    return request("OPTIONS", url, **kw)


class Session:
    def __init__(self):
        self.headers = {}

    def request(self, method, url, headers=None, **kw):
        h = dict(self.headers)
        h.update(headers or {})
        return request(method, url, headers=h, **kw)

    def get(self, url, **kw):
        return self.request("GET", url, **kw)

    def post(self, url, data=None, **kw):
        return self.request("POST", url, data=data, **kw)

    def head(self, url, **kw):
        kw.setdefault("allow_redirects", False)
        return self.request("HEAD", url, **kw)

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False
