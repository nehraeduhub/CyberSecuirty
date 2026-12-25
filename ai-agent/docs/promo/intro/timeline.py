import json
D = "/tmp/claude-0/s/269850736061/scratchpad/video3/"
lines = json.load(open(D + "vo/lines.json"))
t, sc = 0.0, []
for l in lines:
    lead = {"hook": 1.0, "logo": 0.7}.get(l["key"], 0.45)
    tail = 2.6 if l["key"] == "credit" else 0.7
    sc.append({"key": l["key"], "start": round(t, 3), "vo": lead, "voAt": round(t + lead, 3), "dur": l["dur"], "end": round(t + lead + l["dur"] + tail, 3)})
    t += lead + l["dur"] + tail
json.dump({"scenes": sc, "total": round(t, 2)}, open(D + "timeline.json", "w"), indent=1)
print("total", round(t, 2))
