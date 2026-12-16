"""AI hunt agent: the local model hunts through the event store with read-only tools.

The model never sees the database directly and can never change anything. Each step it answers with one JSON
object - a tool call or the final answer - and the agent runs the tool and returns a truncated result:

    {"tool": "search",   "query": "event_id=4625 | dcount user by src_ip"}
    {"tool": "timeline", "type": "ip", "value": "203.0.113.50"}
    {"tool": "event",    "id": 1234}
    {"tool": "ioc_hits"}
    {"tool": "pack",     "id": "HP-T1558-003"}
    {"answer": "... markdown citing evidence as [EV-1234] ..."}

At most MAX_STEPS tool calls. Event ids cited in the answer are checked against the events the tools actually
returned, so invented evidence is flagged. Works with any chat model (no native function calling needed).
"""
import json
import re

import hunt

MAX_STEPS = 8
TOOL_CHARS = 3500

SYSTEM = """You are a senior threat hunter. You investigate a question by querying a local, read-only store of
security events (imported SIEM CSV exports, Windows .evtx, live and uploaded logs). Times are UTC.

Reply with exactly ONE JSON object and nothing else. Either call a tool:
  {"tool": "search", "query": "<hunt query>", "why": "<one line>"}
  {"tool": "timeline", "type": "ip|user|host|domain|hash|process", "value": "<value>", "why": "..."}
  {"tool": "event", "id": <event id>}
  {"tool": "ioc_hits"}                       (indicator matches found by retro-hunting)
  {"tool": "pack", "id": "<hunt pack id>"}   (ready ATT&CK hunts, ids listed below)
or give the final answer:
  {"answer": "<markdown>"}

Rules:
- Use tools before answering. Start broad (counts, top values), then drill down (timeline, single events).
- In the answer cite evidence as [EV-<id>] using event ids that tools returned. Never invent ids, IPs, users or times.
- Say clearly what is confirmed by evidence, what is suspicious, and what could not be checked (missing data).
- End the answer with next hunting steps (queries the analyst can run).

Hunt query language:
QUERY_HELP

Examples:
  event_id=4625 last=7d | dcount user by src_ip | where dcount >= 10
  auth=failure user=admin* | count by src_ip, host
  src_ip=@external dst_port in (22, 3389) | count by src_ip, dst_ip
  powershell -enc | table ts, host, user, command
  event_id=4769 "0x17" | dcount service by user

Hunt packs: PACKS"""


def _system():
    packs = "; ".join(f"{p['id']} {p['name']}" for p in hunt.PACKS)
    return SYSTEM.replace("QUERY_HELP", hunt.QUERY_HELP).replace("PACKS", packs)


def _extract_json(text):
    """First balanced {...} object in the reply (models often wrap JSON in ``` fences or add words)."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    start = text.find("{")
    while start != -1:
        depth, q, esc = 0, False, False
        for i in range(start, len(text)):
            ch = text[i]
            if q:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    q = False
                continue
            if ch == '"':
                q = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(text[start:i + 1])
                        if isinstance(obj, dict):
                            return obj
                    except ValueError:
                        pass
                    break
        start = text.find("{", start + 1)
    return None


def _table(rows, cols, limit=40):
    if not rows:
        return "(no rows)"
    cols = [c for c in cols if any(r.get(c) not in (None, "") for r in rows)]
    out = [" | ".join(cols)]
    for r in rows[:limit]:
        out.append(" | ".join(str(r.get(c, ""))[:120].replace("\n", " ") for c in cols))
    if len(rows) > limit:
        out.append(f"... {len(rows) - limit} more rows")
    return "\n".join(out)


def run_tool(call, seen_ids):
    """Execute one tool call. Returns (text for the model, short summary for the UI)."""
    tool = str(call.get("tool") or "").lower()
    try:
        if tool == "search":
            q = str(call.get("query") or "")
            res = hunt.query(q, limit=60)
            ids = [r["id"] for r in res["rows"] if "id" in r]
            seen_ids.update(ids)
            if res["mode"] == "events":
                cols = ["id", "ts", "event_id", "host", "user", "src_ip", "dst_ip", "dst_port", "process", "command",
                        "domain", "url", "auth", "message"]
                rows = [dict(r, id=f"EV-{r['id']}") for r in res["rows"]]
                body = f"{res['total']} matching events (showing {len(rows)}):\n" + _table(rows, cols)
            else:
                body = f"{len(res['rows'])} groups:\n" + _table(res["rows"], res["columns"])
            return body[:TOOL_CHARS], f"search: {q} -> {res['total']} {res['mode']}"
        if tool == "timeline":
            kind, value = str(call.get("type") or "ip"), str(call.get("value") or "")
            res = hunt.timeline(kind, value, limit=80)
            seen_ids.update(e["id"] for e in res["events"])
            peers = "; ".join(f"{k}: " + ", ".join(f"{p['value']}({p['count']})" for p in v[:6])
                              for k, v in res["peers"].items() if v)
            rows = [dict(e, id=f"EV-{e['id']}") for e in res["events"]]
            head = (f"{kind} {value}: {res['total']} events, {res['first']} -> {res['last']}; auth {res['auth']}\n"
                    f"related: {peers}\n" + (f"trust: {res['trust'].get('category')}\n" if res.get("trust") else "") +
                    (f"indicator hits: {res['ioc_hits']}\n" if res["ioc_hits"] else ""))
            body = head + _table(rows, ["id", "ts", "event_id", "host", "user", "src_ip", "dst_ip", "dst_port",
                                        "process", "command", "domain", "auth", "message"], 50)
            return body[:TOOL_CHARS], f"timeline {kind} {value} -> {res['total']} events"
        if tool == "event":
            ev = hunt.event(int(re.sub(r"\D", "", str(call.get("id") or "")) or 0))
            if not ev:
                return "no such event", "event: not found"
            seen_ids.add(ev["id"])
            body = json.dumps({k: v for k, v in ev.items() if k not in ("dataset",)}, default=str)[:TOOL_CHARS]
            return body, f"event EV-{ev['id']}"
        if tool == "ioc_hits":
            res = hunt.ioc_hits(limit=40)
            seen_ids.update(h["event"] for h in res["hits"])
            body = "indicators seen in the store:\n" + _table(res["summary"], ["ioc_type", "ioc_value", "source",
                                                                               "events", "first", "last"], 30)
            body += "\nexamples:\n" + _table([dict(h, event=f"EV-{h['event']}") for h in res["hits"]],
                                              ["event", "ts", "ioc_value", "field", "host", "user", "src_ip", "dst_ip"], 20)
            return body[:TOOL_CHARS], f"ioc_hits -> {len(res['summary'])} indicators"
        if tool == "pack":
            res = hunt.run_pack(str(call.get("id") or ""))
            seen_ids.update(r["id"] for r in res["rows"] if isinstance(r.get("id"), int))
            rows = [dict(r, id=f"EV-{r['id']}") if isinstance(r.get("id"), int) else r for r in res["rows"]]
            body = f"pack {res['pack']['name']} ({res['pack']['technique']}): {res['total']} results\n" + \
                _table(rows, res["columns"])
            return body[:TOOL_CHARS], f"pack {res['pack']['id']} -> {res['total']}"
    except hunt.HuntError as e:
        return f"ERROR: {e}", f"{tool}: error {e}"
    except (TypeError, ValueError) as e:
        return f"ERROR: bad arguments ({e})", f"{tool}: bad arguments"
    return "ERROR: unknown tool. Use search, timeline, event, ioc_hits, pack or give the answer.", "unknown tool"


def validate(answer, seen_ids):
    cited = [int(x) for x in re.findall(r"\bEV-(\d+)\b", answer)]
    unknown = sorted({c for c in cited if c not in seen_ids})
    return {"cited": len(set(cited)), "unknown": unknown, "ok": not unknown and bool(cited)}


def run(question, chat, emit=None, max_steps=MAX_STEPS):
    """chat(messages) -> reply text. emit(dict) receives the steps as they happen.
    Returns {"answer", "steps", "validation"}."""
    emit = emit or (lambda e: None)
    if not hunt.db_path().exists():
        msg = "The threat-hunting store is empty. Import SIEM exports or .evtx files first."
        emit({"type": "answer", "text": msg})
        return {"answer": msg, "steps": [], "validation": {"cited": 0, "unknown": [], "ok": False}}
    messages = [{"role": "system", "content": _system()},
                {"role": "user", "content": f"Hunting question: {question}\nReply with one JSON object."}]
    seen, steps, bad = set(), [], 0
    answer = None
    for step in range(max_steps + 2):
        reply = chat(messages)
        call = _extract_json(reply)
        if call is None:
            bad += 1
            if bad >= 2:
                answer = reply.strip()
                break
            messages += [{"role": "assistant", "content": reply[:2000]},
                         {"role": "user", "content": "Reply with ONE JSON object only: a tool call or {\"answer\": ...}."}]
            continue
        if "answer" in call:
            answer = str(call["answer"])
            break
        if step >= max_steps:
            messages += [{"role": "assistant", "content": json.dumps(call)},
                         {"role": "user", "content": "No more tool calls. Give the final {\"answer\": ...} now."}]
            continue
        emit({"type": "step", "n": step + 1, "call": call})
        result, summary = run_tool(call, seen)
        steps.append({"call": call, "summary": summary})
        emit({"type": "result", "n": step + 1, "summary": summary, "preview": result[:600]})
        messages += [{"role": "assistant", "content": json.dumps(call)},
                     {"role": "user", "content": f"Tool result:\n{result}\n\nNext JSON object (tool call or answer)."}]
    if answer is None:
        answer = "The model did not produce an answer within the step limit."
    v = validate(answer, seen)
    emit({"type": "answer", "text": answer, "validation": v})
    return {"answer": answer, "steps": steps, "validation": v}
