import json
D = "/tmp/claude-0/s/269850736061/scratchpad/video/"
lines = json.load(open(D + "vo/lines.json"))
t, scenes = 0.0, []
for l in lines:
    lead = 1.4 if l["key"] == "hook" else 0.5
    tail = 3.2 if l["key"] == "credit" else 0.75
    if l["key"] == "logo": lead = 0.9
    scenes.append({"key": l["key"], "start": round(t, 3), "vo": lead, "voAt": round(t + lead, 3), "end": round(t + lead + l["dur"] + tail, 3), "k": 1})
    t += lead + l["dur"] + tail
json.dump({"scenes": scenes, "total": round(t, 2)}, open(D + "timeline.json", "w"), indent=1)
print("total", round(t, 2))
