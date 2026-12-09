"""Write captions (SRT) and chapter timestamps from the timeline.   python3 ep_captions.py"""
import os
import re
import ep_render as R

items, TOTAL = R.timeline()


def ts(x):
    ms = int(round(x * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def chunks(text, maxc=84):
    """sentences, long ones split at commas / conjunctions into caption-sized pieces"""
    out = []
    for snt in re.split(r"(?<=[.?!])\s+", text.strip()):
        while len(snt) > maxc:
            cut = max(snt.rfind(", ", 0, maxc), snt.rfind(" and ", 0, maxc), snt.rfind(" or ", 0, maxc))
            cut = cut if cut > 25 else snt.rfind(" ", 0, maxc)
            out.append(snt[:cut + 1].strip())
            snt = snt[cut + 1:].strip()
        out.append(snt)
    return [c for c in out if c]


def two_lines(c, w=42):
    if len(c) <= w:
        return c
    mid = len(c) // 2
    sp = min((i for i, ch in enumerate(c) if ch == " "), key=lambda i: abs(i - mid))
    return c[:sp] + "\n" + c[sp + 1:]


srt = []
chap = []
n = 1
for it in items:
    st = it["f0"] / R.FPS
    if it["kind"] == "chapter":
        chap.append((st, ("Chapter %s: " % "I II III IV V VI VII".split()[it["n"] - 1] if it["n"] < 8 else "Conclusion: ") + it["title"]))
    if it["kind"] != "seg":
        continue
    cs = chunks(it["txt"])
    tot = sum(len(c) for c in cs)
    t = st + it["lead"]
    for c in cs:
        d = it["sp"] * len(c) / tot
        srt.append("%d\n%s --> %s\n%s\n" % (n, ts(t), ts(t + d - 0.05), two_lines(c)))
        n += 1
        t += d
open(os.path.join(R.HERE, "captions.en.srt"), "w").write("\n".join(srt))
with open(os.path.join(R.HERE, "out", "chapters.txt"), "w") as f:
    f.write("0:00 Introduction\n")
    for st, name in chap:
        f.write("%d:%02d %s\n" % (st // 60, st % 60, name))
print(open(os.path.join(R.HERE, "out", "chapters.txt")).read(), n - 1, "captions")
