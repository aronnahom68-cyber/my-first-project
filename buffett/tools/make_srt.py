"""Captions (SRT) for the documentary, timed from the narration clips.
Each segment's text is split into short caption lines; line boundaries are snapped to real pauses in the VO.
usage: python3 tools/make_srt.py OUT.srt [last_item_index]"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import doc_render as R

def pauses(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-38dB:d=0.16", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    return [((a + b) / 2) for a, b in zip(st, en)]

def chunks(text, maxc=78):
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    out = []
    for s_ in sents:
        while len(s_) > maxc:
            cut = max(s_.rfind(p, 0, maxc) for p in [", ", " — ", "; ", ": ", "... "])
            if cut < 20:
                cut = s_.rfind(" ", 0, maxc)
            k = cut + (2 if s_[cut:cut + 2] in (", ", "; ", ": ") else 1)
            out.append(s_[:k].strip())
            s_ = s_[k:].strip()
        if s_:
            out.append(s_)
    merged = []
    for c in out:  # fold tiny fragments ("I Am.", "They argued.") into the previous line
        if merged and (len(c) < 14 or len(merged[-1]) < 14) and len(merged[-1]) + len(c) < 92:
            merged[-1] = merged[-1] + " " + c
        else:
            merged.append(c)
    return merged

def ts(x):
    h, x = divmod(x, 3600); m, x = divmod(x, 60)
    return "%02d:%02d:%06.3f" % (h, m, x)

items, _ = R.timeline()
last = int(sys.argv[2]) if len(sys.argv) > 2 else len(items) - 1
cues = [(0.25, 2.25, "Take away the money, and what's left?")]
for k, it in enumerate(items[: last + 1]):
    if it["kind"] != "seg" or not it.get("real"):
        continue
    a = it["f0"] / R.FPS + it["lead"]
    sp = it["sp"]
    ps = pauses(os.path.join(R.VO, "s%02d.wav" % it["idx"]))
    cs = chunks(it["txt"])
    tot = sum(len(c) for c in cs)
    acc, bounds = 0, [0.0]
    for c in cs[:-1]:
        acc += len(c)
        guess = sp * acc / tot
        near = min(ps, key=lambda p: abs(p - guess)) if ps else guess
        bounds.append(near if abs(near - guess) < 1.2 and near > bounds[-1] + 0.6 else guess)
    bounds.append(sp)
    mind = [max(0.8, 0.045 * len(c)) for c in cs]
    for i in range(1, len(bounds) - 1):  # forward: every line gets its minimum time
        bounds[i] = max(bounds[i], bounds[i - 1] + mind[i - 1])
    for i in range(len(bounds) - 2, 0, -1):  # backward: and nothing runs past the clip
        bounds[i] = min(bounds[i], bounds[i + 1] - mind[i])
    for c, b0, b1 in zip(cs, bounds[:-1], bounds[1:]):
        cues.append((a + b0 + 0.05, a + b1 - 0.05, c.lstrip("— ").strip()))
with open(sys.argv[1], "w") as f:
    for n, (s0, s1, c) in enumerate(cues, 1):
        f.write("%d\n%s --> %s\n%s\n\n" % (n, ts(s0).replace(".", ","), ts(s1).replace(".", ","), c))
print(len(cues), "cues ->", sys.argv[1])
