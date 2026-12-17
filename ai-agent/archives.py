"""Safe expansion of .zip archives of log exports (SIEM exports and EVTX collections are often zipped).

Defences: no path from the archive is ever used as a path on disk (members are written under a generated
name), symlinks / encrypted / directory entries are skipped, the number of members, the total size actually
written and the compression ratio are capped (zip bombs), and nested archives are opened one level deep only.
"""
import re
import shutil
import stat
import zipfile
from pathlib import Path

MAX_MEMBERS = 10000
MAX_TOTAL = 16 * 1024 ** 3          # bytes actually written for one archive
MAX_RATIO = 400                     # uncompressed / compressed, for members over 50 MB
MAX_DEPTH = 2                       # archive inside an archive: one level
SKIP = re.compile(r"(^|/)(__MACOSX|\.)")


def is_zip(path):
    try:
        with open(path, "rb") as fh:
            if fh.read(4) != b"PK\x03\x04":
                return False
        return zipfile.is_zipfile(path)
    except OSError:
        return False


def _safe_name(name):
    base = name.replace("\\", "/").rsplit("/", 1)[-1]
    base = re.sub(r"[^A-Za-z0-9._%@+-]", "_", base).lstrip(".")[:120]
    return base or "member"


def expand(path, dest, display, depth=1, budget=None):
    """Extract the members of `path` into `dest`. Returns ([(file, display_name)], [errors])."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    budget = budget if budget is not None else [MAX_TOTAL]
    out, errors = [], []
    try:
        zf = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as e:
        return [], [f"{display}: not a readable zip archive ({e})"]
    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_MEMBERS:
            errors.append(f"{display}: {len(infos)} members - only the first {MAX_MEMBERS} are read")
            infos = infos[:MAX_MEMBERS]
        for i, info in enumerate(infos):
            name = info.filename
            if info.is_dir() or SKIP.search(name):
                continue
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                errors.append(f"{display}/{name}: symbolic link skipped")
                continue
            if info.flag_bits & 0x1:
                errors.append(f"{display}/{name}: encrypted member skipped (extract it with the password first)")
                continue
            if info.file_size > 50 * 1024 ** 2 and info.compress_size and \
                    info.file_size / info.compress_size > MAX_RATIO:
                errors.append(f"{display}/{name}: refused - compression ratio over {MAX_RATIO}:1 (possible zip bomb)")
                continue
            target = dest / f"{i:05d}_{_safe_name(name)}"
            shown = f"{display}/{name}"[:300]
            try:
                with zf.open(info) as src, open(target, "wb") as dst:
                    while True:
                        chunk = src.read(1024 * 1024)
                        if not chunk:
                            break
                        budget[0] -= len(chunk)
                        if budget[0] < 0:
                            raise ValueError(f"archive expands to more than {MAX_TOTAL // 1024 ** 3} GB")
                        dst.write(chunk)
            except (ValueError, zipfile.BadZipFile, OSError, NotImplementedError, EOFError) as e:
                target.unlink(missing_ok=True)
                errors.append(f"{shown}: {str(e)[:200]}")
                if budget[0] < 0:
                    break
                continue
            if is_zip(target):
                if depth < MAX_DEPTH:
                    sub, err = expand(target, dest / f"{i:05d}_d", shown, depth + 1, budget)
                    out += sub
                    errors += err
                else:
                    errors.append(f"{shown}: archive nested too deeply - skipped")
                target.unlink(missing_ok=True)
                continue
            out.append((target, shown))
    return out, errors


def expand_all(files, workdir):
    """files: [(path, display)]. Archives are replaced by their members (extracted under `workdir`).
    Returns (files, errors_by_display, used_workdir)."""
    result, errors, used = [], {}, False
    for n, (path, name) in enumerate(files):
        if is_zip(path):
            used = True
            members, err = expand(path, Path(workdir) / f"a{n:03d}", name)
            result += members
            if err or not members:
                errors[name] = err or [f"{name}: the archive contains no files"]
        else:
            result.append((path, name))
    return result, errors, used


def cleanup(workdir):
    shutil.rmtree(workdir, ignore_errors=True)
