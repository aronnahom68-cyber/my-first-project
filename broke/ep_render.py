"""Timeline + renderer for MoneyMind Episode 02.
python3 ep_render.py timeline
python3 ep_render.py preview OUTDIR k:t,t,...   (k = timeline item index)
python3 ep_render.py item k OUTDIR             (renders item k to OUTDIR/item_kkk.mp4)"""
import json
import os
import subprocess
import sys
import time
from mm_core import W, H, FPS, post, HERE
import ep_scenes_b as S

SEGS = json.load(open(os.path.join(HERE, "segments.json")))
VO = os.path.join(HERE, "vo")
CHAPTERS = {"c1a": (1, "Where Does a Country Get Its Money?", "Where does a government’s money come from?"),
            "c2a": (2, "When Debt Becomes a Problem", "When does borrowing turn dangerous?"),
            "c3a": (3, "When the World Stops Trusting You", "What happens when no one will lend?"),
            "c4a": (4, "When the Crisis Becomes Real", "What does a default look like on the street?"),
            "c5a": (5, "What Happens to Ordinary People?", "Who pays the price?"),
            "c6a": (6, "Who Comes to Help?", "Who rescues a country?"),
            "c7a": (7, "Can a Country Come Back?", "Is there a way back?"),
            "c8a": (8, "The Price of a Broken Promise", "What do the numbers hide?")}
LEAD = {"i1": 1.6, "end": 0.9}
TAIL = {"i4": 1.4, "c1e": 1.2, "c2c": 1.3, "c2e": 1.8, "c3b": 1.4, "c3e": 1.4, "c4c": 3.2, "c4d": 1.4, "c4f": 2.6, "c4g": 1.6, "c5c": 1.8,
        "c5f": 1.4, "c5g": 1.4, "c6d": 2.6, "c7a": 1.6, "c7c": 1.8, "c8b": 1.4, "c8d": 1.4, "c8e": 4.4, "end": 4.2}
TITLE_DUR = 5.0
CH_DUR = 5.4


def vo_len(key):
    p = os.path.join(VO, key + ".wav")
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return float(out)


def timeline():
    items = []
    t = 0.0
    for sgm in SEGS:
        k = sgm["key"]
        if k in CHAPTERS:
            n, title, hook = CHAPTERS[k]
            items.append(dict(kind="chapter", n=n, title=title, hook=hook, dur=CH_DUR))
        sp = vo_len(k)
        lead = LEAD.get(k, 0.8)
        items.append(dict(kind="seg", key=k, cls=sgm["cls"], dur=round(lead + sp + TAIL.get(k, 0.9), 3), lead=lead, sp=sp, txt=sgm["text"]))
        if k == "i4":
            items.append(dict(kind="title", dur=TITLE_DUR))
    items.append(dict(kind="credits", dur=10.0))
    for i, it in enumerate(items):
        it["prev"] = items[i - 1]["kind"] if i else None
        it["next"] = items[i + 1]["kind"] if i + 1 < len(items) else None
    acc = 0
    for it in items:
        nf = int(round(it["dur"] * FPS))
        it["f0"], it["nf"] = acc, nf
        acc += nf
    return items, acc / FPS


def make(it):
    if it["kind"] == "chapter":
        return S.Chapter(it["n"], it["title"], it["dur"], it["hook"])
    if it["kind"] == "title":
        return S.Title(it["dur"], 0, it["dur"], "")
    if it["kind"] == "credits":
        return S.Credits(it["dur"], 0, it["dur"], "")
    return getattr(S, it["cls"])(it["dur"], it["lead"], it["sp"], it["txt"])


def render_frame(sc, t, it=None):
    img, kw = sc.frame(t)
    return post(camera(img, t, sc, it), t, **_snappy(kw, t, sc, it))


def _snappy(kw, t, sc, it):
    if it is None:
        return kw
    if it.get("kind") == "chapter":
        return dict(kw, fade=1.0)
    if it.get("kind") != "seg" or it.get("key") == "i1":
        return kw
    from mm_core import seg
    fi = 1.0 if it.get("prev") == "chapter" else seg(t, 0, 0.35)
    fo = 1.0 if it.get("next") == "chapter" else 1 - seg(t, sc.dur - 0.35, sc.dur)
    return dict(kw, fade=max(kw.get("fade", 1.0), min(fi, fo)))


_NB = {}


def frame_for(items, k, sc, t):
    it = items[k]
    out = render_frame(sc, t, it)
    if it["kind"] != "chapter":
        return out
    import numpy as np
    from mm_core import sm, seg
    if k not in _NB:
        pv, nx = items[k - 1], items[k + 1]
        _NB[k] = (render_frame(make(pv), pv["nf"] / FPS - 1.0 / FPS, pv).astype(np.float32), render_frame(make(nx), 0.0, nx).astype(np.float32))
    a_prev, a_next = _NB[k]
    o = out.astype(np.float32)
    ai = sm(seg(t, 0.0, 0.9))
    ao = sm(seg(t, sc.dur - 0.9, sc.dur))
    o = a_prev * (1 - ai) + o * ai
    o = o * (1 - ao) + a_next * ao
    return np.clip(o, 0, 255).astype(np.uint8)


def camera(img, t, sc, it):
    """Slow push with a gentle sideways drift on every scene (direction alternates)."""
    if it is None or it.get("kind") in ("credits",):
        return img
    from mm_core import eio
    from PIL import Image as _I
    u = eio(min(1.0, max(0.0, t / max(sc.dur, 0.1))))
    z = 1.0 + 0.035 * u
    side = 1 if (it.get("f0", 0) // 7) % 2 else -1
    dx = side * 16 * (u - 0.5)
    w, h = W / z, H / z
    x0 = min(max((W - w) / 2 + dx, 0.0), W - w)
    y0 = (H - h) / 2
    return img.resize((W, H), _I.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


if __name__ == "__main__":
    items, total = timeline()
    cmd = sys.argv[1]
    if cmd == "timeline":
        for k, it in enumerate(items):
            print(k, it["kind"], it.get("key", it.get("n", "")), "%.1f" % (it["f0"] / FPS), "%.1f" % it["dur"])
        print("TOTAL %.1f s = %.2f min" % (total, total / 60))
    elif cmd == "preview":
        from PIL import Image
        out = sys.argv[2]
        os.makedirs(out, exist_ok=True)
        for spec in sys.argv[3:]:
            k, ts = spec.split(":")
            k = int(k)
            sc = make(items[k])
            for tt in ts.split(","):
                tt = float(tt)
                Image.fromarray(frame_for(items, k, sc, tt)).save(os.path.join(out, "p%02d_%s_%05.1f.png" % (k, items[k].get("key", items[k]["kind"]), tt)))
            print("preview", k, flush=True)
    elif cmd == "item":
        out = sys.argv[3]
        os.makedirs(out, exist_ok=True)
        k = int(sys.argv[2])
        it = items[k]
        sc = make(it)
        fn = os.path.join(out, "item_%03d.mp4" % k)
        tmp = fn + ".tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        t0 = time.time()
        for f in range(it["nf"]):
            p.stdin.write(frame_for(items, k, sc, f / FPS).tobytes())
            if f % 300 == 0:
                print("item %d: %d/%d %.0fs" % (k, f, it["nf"], time.time() - t0), flush=True)
        p.stdin.close()
        p.wait()
        os.replace(tmp, fn)
        print("done", fn, "%.0fs" % (time.time() - t0), flush=True)
