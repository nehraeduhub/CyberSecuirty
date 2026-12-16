"""Terminal commands for threat hunting and offline EVTX forensics.

    python3 agent.py hunt-import /exports/siem/2026/            # bulk import (folders recurse; duplicates skipped)
    python3 agent.py hunt "event_id=4625 | dcount user by src_ip | where dcount >= 10"
    python3 agent.py evtx Security.evtx System.evtx --report case.md
"""
import json
import sys
import time
from pathlib import Path

import domain_forensics
import evtx
import hunt
import trust


def _print_table(rows, cols, limit=60):
    if not rows:
        print("  (no results)")
        return
    cols = [c for c in cols if any(r.get(c) not in (None, "") for r in rows)]
    widths = {c: min(max(len(c), *(len(str(r.get(c, "") or "")) for r in rows[:limit])), 48) for c in cols}
    print("  " + "  ".join(c.ljust(widths[c]) for c in cols))
    for r in rows[:limit]:
        print("  " + "  ".join(str(r.get(c, "") if r.get(c) is not None else "")[:48].ljust(widths[c]) for c in cols))
    if len(rows) > limit:
        print(f"  ... {len(rows) - limit} more")


def cmd_import(cfg, args):
    paths = [Path(p) for p in args.paths]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        sys.exit(f"  [!] not found: {', '.join(missing)}")
    t0 = time.time()

    def progress(p):
        print(f"\r  {p['file_index']}/{p['files']} {p['file'][:50]:50}  {p['events']:>10,} events", end="", flush=True)

    res = hunt.import_files(paths, args.name or paths[0].name, "cli", float(cfg.get("tz_hours") or 0), cfg,
                            progress=progress)
    print()
    for f in res["files"]:
        print(f"  {f['status']:17} {f['name'][:60]:60} {f['events']:>10,} events"
              + (f"  ({f.get('error')})" if f.get("error") else ""))
    dt = max(time.time() - t0, 0.001)
    print(f"\n  Imported {res['events']:,} events in {dt:.1f} s ({res['events'] / dt:,.0f}/s); "
          f"{res['skipped']} already imported, {res['failed']} failed.")
    if res.get("retro_hits"):
        print(f"  [!] {res['retro_hits']} indicator matches found in the new events (Threat Hunting > Indicators)")
    st = hunt.stats()
    print(f"  Store: {st['events']:,} events, {st['first']} -> {st['last']}, {st['bytes'] / 1e6:,.0f} MB")


def cmd_hunt(cfg, args):
    try:
        res = hunt.query(args.query, args.time_from, args.time_to, limit=hunt.MAX_ROWS if args.csv else None)
    except hunt.HuntError as e:
        sys.exit(f"  [!] {e}\n\n{hunt.QUERY_HELP}")
    cols = [c for c in res["columns"] if c not in ("dataset", "file", "line", "ref")] if res["mode"] == "events" \
        else res["columns"]
    _print_table(res["rows"], cols)
    print(f"\n  {res['total']:,} result(s) in {res['ms']} ms")
    if args.csv:
        import hunt_api
        Path(args.csv).write_text(hunt_api._csv(res["rows"], res["columns"]), encoding="utf-8")
        print(f"  Saved {args.csv}")


def cmd_evtx(cfg, args):
    files = []
    for p in map(Path, args.files):
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.is_file() and evtx.is_evtx(f))
        elif p.is_file():
            if not evtx.is_evtx(p):
                print(f"  [!] skipped {p}: not an .evtx file")
                continue
            files.append(p)
        else:
            print(f"  [!] not found: {p}")
    if not files:
        sys.exit("  [!] no .evtx files to analyse")
    try:
        inv = trust.Inventory.load()
    except Exception:  # noqa: BLE001
        inv = None
    print(f"  Reading {len(files)} file(s) (read-only) ...")
    res = domain_forensics.analyse_files([(f, f.name) for f in files], trust=inv,
                                         progress=lambda d, t, n: print(f"\r  {d}/{t} files, {n:,} events", end="",
                                                                       flush=True))
    print()
    if args.xml:
        out = Path(args.xml)
        out.mkdir(parents=True, exist_ok=True)
        for f in files:
            evtx.to_xml_file(f, out / (f.stem + ".xml"))
        print(f"  XML exports written to {out}")
    if not args.no_index:
        s = hunt.import_files(files, f"EVTX: {args.name or files[0].name}", "cli", cfg=cfg, kind="evtx_case")
        print(f"  Added {s['events']:,} events to the threat-hunting store ({s['skipped']} file(s) already there)")
    if args.json:
        print(json.dumps(res, indent=2, default=str))
        return
    md = domain_forensics.markdown(res, args.name or "")
    if args.report:
        Path(args.report).write_text(md, encoding="utf-8")
        print(f"  Report saved: {args.report}")
    v = res["verdict"]
    print(f"\n  VERDICT: {v['level'].upper()} - {v['text']}")
    if v["tactics"]:
        print("  Attack path: " + " -> ".join(v["tactics"]))
    print()
    for f in res["findings"]:
        print(f"  [{f['severity'].upper():8}] {f['title']}  ({f['technique']['id']}, {f['count']} events)")
        if f["users"]:
            print(f"             accounts: {', '.join(f['users'][:6])}")
        for e in f["evidence"][:2]:
            print(f"             {e['ref']}  {e['ts'][:19]}  {e['summary'][:110]}")
    for g in res["coverage_gaps"]:
        print(f"  [i] {g}")
    for f in res["files"]:
        st = f.get("stats", {})
        print(f"  {f['name']}: {st.get('records', 0):,} records, SHA-256 {f['sha256_before'][:16]}..., "
              f"{'unchanged' if f.get('unchanged') else 'CHANGED'}" + (f", error: {f['error']}" if f.get("error") else ""))


def main(cfg, args):
    if args.cmd == "hunt-import":
        return cmd_import(cfg, args)
    if args.cmd == "hunt":
        return cmd_hunt(cfg, args)
    return cmd_evtx(cfg, args)
