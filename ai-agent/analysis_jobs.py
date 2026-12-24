"""Background log analysis with live progress.

An uploaded batch is analysed in a worker thread, so the analysis keeps running when the browser tab is closed or
reloaded; the result is stored in History as before. The page polls the job for its stage, current file, events read
and an estimated time left. One analysis runs at a time (large uploads need the memory); others wait in the queue."""
import secrets
import threading
import time

_LOCK = threading.Lock()
_RUN = threading.Semaphore(1)
JOBS = {}
KEEP_S = 3600          # a finished job is kept this long for the page to collect

STAGES = {"queued": "Waiting for the previous analysis to finish", "expand": "Opening archives",
          "read": "Reading and checking events", "correlate": "Correlating findings and incidents",
          "evidence": "Collecting the evidence lines", "score": "Scoring risk and mapping ATT&CK",
          "store": "Saving to History and starting the hunt", "done": "Finished", "error": "Failed"}


def _prune():
    now = time.time()
    for k in [k for k, j in JOBS.items() if j["state"] in ("done", "error") and now - j["finished"] > KEEP_S]:
        JOBS.pop(k, None)


def public(j, with_result=False):
    out = {k: v for k, v in j.items() if k not in ("result", "_t_read")}
    out["stage_text"] = STAGES.get(j["stage"], j["stage"])
    now = j["finished"] or time.time()
    out["elapsed_s"] = round(now - j["started"], 1) if j["started"] else 0
    out["percent"], out["eta_s"] = _estimate(j, now)
    if with_result and j["state"] == "done":
        out["result"] = j["result"]
    return out


def _estimate(j, now):
    """Reading the events is ~85% of the work; the passes after it the rest."""
    if j["state"] == "done":
        return 100, 0
    if j["state"] in ("queued", "error") or not j["started"]:
        return 0, None
    tot = max(j["bytes_total"], 1)
    frac = min(1.0, j["bytes_done"] / tot)
    after = {"expand": 0.0, "read": 0.0, "correlate": 0.4, "evidence": 0.6, "score": 0.85, "store": 0.95}.get(j["stage"], 0)
    pct = round(85 * frac + 15 * after, 1) if j["stage"] != "expand" else 1
    t_read = now - (j.get("_t_read") or now)
    eta = None
    if j["stage"] == "read" and frac > 0.02 and t_read > 2:
        eta = round(t_read / frac * (1 - frac) + t_read * 0.15)
    elif j["stage"] in ("correlate", "evidence", "score", "store"):
        eta = round(max(1, (j.get("read_s") or 10) * 0.15 * (1 - after)))
    return min(pct, 99), eta


def start(files, actor, name, work):
    """files: [(path, display name)]; work(progress) -> stored result. Returns the job."""
    _prune()
    jid = secrets.token_hex(8)
    j = {"id": jid, "actor": actor, "name": name, "state": "queued", "stage": "queued", "created": time.time(),
         "started": 0, "finished": 0, "files_total": len(files), "files_done": 0, "file": "", "events": 0,
         "bytes_total": sum(_size(p) for p, _ in files), "bytes_done": 0, "error": "", "analysis_id": "",
         "findings": 0, "incidents": 0, "result": None, "_t_read": 0, "read_s": 0}
    with _LOCK:
        JOBS[jid] = j

    def progress(stage, **kw):
        with _LOCK:
            if stage == "read" and j["stage"] != "read":
                j["_t_read"] = time.time()
            if stage != "read" and j["stage"] == "read":
                j["read_s"] = round(time.time() - j["_t_read"], 1)
                j["bytes_done"] = j["bytes_total"]
            j["stage"] = stage
            for k, v in kw.items():
                if k in j:
                    j[k] = v

    def run():
        with _RUN:
            j["state"], j["started"] = "running", time.time()
            try:
                res = work(progress)
                progress("done")
                j.update(state="done", result=res, analysis_id=(res or {}).get("analysis_id", ""),
                         findings=len((res or {}).get("findings") or []), incidents=len((res or {}).get("incidents") or []))
            except Exception as e:  # noqa: BLE001 — reported to the page, the server keeps running
                j.update(state="error", stage="error", error=str(e)[:500] or type(e).__name__)
            finally:
                j["finished"] = time.time()
    threading.Thread(target=run, name=f"analysis-{jid}", daemon=True).start()
    return j


def _size(p):
    try:
        return p.stat().st_size
    except OSError:
        return 0


def get(jid):
    _prune()
    return JOBS.get(str(jid or ""))


def mine(actor):
    _prune()
    return [public(j) for j in sorted(JOBS.values(), key=lambda x: -x["created"]) if j["actor"] == actor][:10]
