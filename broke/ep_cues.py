"""Find sound-effect cue times by sampling every scene and recording when its stamps, cards and questions start.
python3 ep_cues.py  ->  out/cues.json   (list per item index: [[kind, t0], ...], times relative to item start)"""
import json
import os
import ep_render as R
import ep_scenes_a as A
import ep_scenes_b as B

REC = set()


def wrap(kind, fn, pos, color_pos=None, only=None):
    def f(*a, **k):
        t0 = a[pos] if len(a) > pos else k.get("t0")
        col = (a[color_pos] if color_pos is not None and len(a) > color_pos else k.get("color"))
        if only is None or col == only:
            REC.add((kind, round(float(t0), 2)))
        return fn(*a, **k)
    return f


for M in (A, B):
    M.red_stamp = wrap("red", M.red_stamp, 5)
    M.question = wrap("question", M.question, 3)
    M.stamp = wrap("redlabel", M.stamp, 5, 6, A.RED_L)
B.card = wrap("card", B.card, 5)

items, TOTAL = R.timeline()
out = []
for i, it in enumerate(items):
    REC.clear()
    if it["kind"] == "seg":
        sc = R.make(it)
        t = 0.0
        while t < it["dur"]:
            sc.frame(t)
            t += 0.75
        sc.frame(it["dur"] - 0.05)
    out.append(sorted([[k, t0] for k, t0 in REC if 0 <= t0 < it["dur"]], key=lambda x: x[1]))
    print(i, it.get("key", it["kind"]), out[-1], flush=True)
os.makedirs(os.path.join(R.HERE, "out"), exist_ok=True)
json.dump(out, open(os.path.join(R.HERE, "out", "cues.json"), "w"))
