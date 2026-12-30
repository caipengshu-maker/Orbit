"""Summarize real captured frame times separately from the performance probe."""
from pathlib import Path
from math import ceil
import json

evidence = Path(__file__).resolve().parents[1] / "evidence"

def read(name):
    return json.loads((evidence / (name+".json")).read_text("utf-8"))

def intervals(samples):
    steps = sorted(round(b-a, 2) for a,b in zip(samples,samples[1:]) if b>a)
    return {"intervals":len(steps), "p50Ms":steps[ceil(.5*len(steps))-1],
            "p95Ms":steps[ceil(.95*len(steps))-1],"maxMs":max(steps)}

report = {
    "scope":"Visible transparent window capture. Capture includes readback overhead. Distinct playhead times exclude repeated samples; not hardware presentation timestamps. Cold ready is from QA script start, not user launch.",
    "capture":{}
}
for mode in ("arrival","arrival-cold","arrival-hidpi"):
    replay = read(mode)
    frames = replay["frames"]
    assert frames[0][5] == 0 and not frames[0][2]
    parts = {part: min(float(f[1]) for f in frames if part in f[2].split(","))
             for part in ("claw","eye","head","body","tail","core")}
    assert parts["claw"] < parts["eye"] < parts["head"] < parts["body"] < parts["tail"]
    report["capture"][mode] = {
        "dpi": replay["dpi"], "frames":len(frames),"firstBodyPixels":frames[0][5],
        "firstVisibleReadMs":frames[0][0], "firstPartSeconds":parts,
        "capture":intervals([f[0] for f in frames]),
        "playhead":intervals([float(f[1])*1000 for f in frames if f[1]])
    }
    if mode=="arrival-cold":
        report["capture"][mode]["scriptToFirstCaptureMs"]=round(replay["readyMs"]+frames[0][0],2)

perf = read("performance-helio")
entry = perf["entry"]
assert len(entry)>12
report["entry"] = {
    "scope":"Separate performance run after two full library swaps; about 250 ms apart. Observed maxima, not continuous peaks. CPU includes swap interval in first sample. Working sets include shared pages. Private bytes are not resident or GPU memory.",
    "samples":len(entry), "windowMs":entry[-1]["ms"]-entry[0]["ms"],
    "maxCpuPercent":max(x["cpu"] for x in entry),
    "maxWorkingSetMiB":max(x["mb"] for x in entry),
    "maxPrivateBytesMiB":max(x["privateMiB"] for x in entry)
}
for suffix in ("","-helio"):
    probe = read("performance"+suffix)
    assert probe["miniSeconds"]>=300
    seq = [(x["id"],x["geometries"],x["textures"]) for x in probe["runs"]]
    assert seq[:11]==seq[11:22] and len(set(x[0] for x in seq))==11
text = json.dumps(report,indent=2)+"\n"
(evidence/"arrival-metrics.json").write_text(text,"utf-8")
print(text)
