"""Timeline + renderer for the Buffett documentary.
python3 doc_render.py timeline
python3 doc_render.py preview OUTDIR k:t,t,...   (k = timeline item index)
python3 doc_render.py item k OUTDIR             (renders item k to OUTDIR/item_kk.mp4)"""
import json
import os
import subprocess
import sys
import time
from doc_core import W, H, FPS, post, HERE
import doc_scenes as S

SEGS = json.load(open(os.path.join(HERE, "segments.json")))
VO = os.path.join(HERE, "vo")
CHAPTERS = {3: (2, "The Boy from Omaha"), 6: (3, "The Principles That Built an Empire"), 11: (4, "Charlie Munger and the Power of Good Thinking"),
            14: (5, "The Man Behind the Billions"), 17: (6, "What His Death Means"), 19: (7, "What He Leaves Behind")}
CLS = {0: S.Lamp, 1: S.Announce, 3: S.BoyMap, 4: S.FirstStock, 5: S.Graham, 6: S.Ledger, 7: S.Mill, 8: S.Hub, 9: S.FearGreed,
       10: S.Compound, 11: S.Munger, 12: S.Sees, 13: S.Stage, 14: S.House, 15: S.Complex, 16: S.Giving, 17: S.Calendar,
       18: S.Future, 19: S.Principles, 20: S.Final}
LEAD = {0: 1.5, 19: 1.6, 20: 1.4}
TAIL = {1: 1.6, 10: 3.6, 13: 3.8, 15: 4.0, 16: 3.6, 17: 1.4, 18: 1.2, 19: 1.6, 20: 3.4}
FIRST_CH = {1: "The End of an Era"}
# one curiosity line per chapter card: a question that chapter answers (ch.7 closes the cold-open loop)
HOOKS = {2: "Where does a lifetime of patience begin?", 3: "The rules were simple. Why did so few follow them?",
         4: "Who tells you when you\u2019re wrong?", 5: "Who was he, away from the money?",
         6: "Can a culture outlive the man who built it?", 7: "Take away the money. What\u2019s left?"}
# quiet questions to the viewer, held in the tail after the narration of these segments
QUESTIONS = {10: "What in your life is quietly compounding?", 13: "Who is your Charlie?", 15: "Can someone be admirable and still get things wrong?",
             16: "Would you have kept it?"}
COLD = dict(dur=5.2, lead=0.25)
TITLE_DUR = 4.8


def vo_len(i):
    p = os.path.join(VO, "s%02d.wav" % i)
    if os.path.exists(p):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout
        return float(out), True
    return len(SEGS[i]["text"]) * 0.0625, False


def timeline():
    items = []  # dict(kind, idx, dur, lead, sp, txt, vo)
    items.append(dict(kind="cold", dur=COLD["dur"], lead=COLD["lead"], start=0.0))
    t = COLD["dur"]
    items.append(dict(kind="title", idx=2, dur=TITLE_DUR, start=t))  # title straight after the hook
    t += TITLE_DUR
    for i, sgm in enumerate(SEGS):
        if i in CHAPTERS:
            n, title = CHAPTERS[i]
            items.append(dict(kind="chapter", n=n, title=title, dur=5.4, start=t))
            t += 5.4
        if i == 2:
            continue
        if i == 21:
            items.append(dict(kind="end", idx=21, dur=7.0, start=t))
            t += 7.0
            continue
        sp, real = vo_len(i)
        lead = LEAD.get(i, 0.8)
        dur = lead + sp + TAIL.get(i, 0.9)
        items.append(dict(kind="seg", idx=i, dur=round(dur, 3), lead=lead, sp=sp, real=real, txt=sgm["text"], start=t))
        t += dur
    items.append(dict(kind="credits", dur=9.0, start=t))
    t += 9.0
    for k, it in enumerate(items):
        it["prev"] = items[k - 1]["kind"] if k else None
        it["next"] = items[k + 1]["kind"] if k + 1 < len(items) else None
    # snap all starts/durations to frames
    acc = 0
    for it in items:
        nf = int(round(it["dur"] * FPS))
        it["f0"], it["nf"] = acc, nf
        acc += nf
    return items, acc / FPS


def make(it):
    if it["kind"] == "cold":
        return S.ColdOpen(it["dur"], it["lead"], 2.0, "")
    if it["kind"] == "chapter":
        return S.Chapter(it["n"], it["title"], it["dur"], HOOKS.get(it["n"]))
    if it["kind"] == "title":
        return S.Title(it["dur"], 0, it["dur"], "")
    if it["kind"] == "end":
        return S.EndCard(it["dur"], 0, it["dur"], "")
    if it["kind"] == "credits":
        return S.Credits(it["dur"], 0, it["dur"], "")
    return CLS[it["idx"]](it["dur"], it["lead"], it["sp"], it["txt"])


PH = os.path.join(HERE, "photos")
# seg index -> (file, phrase, hold seconds, caption, x)
PHOTOS = {
    0: [("portrait_bw.jpg", "He didn't run", "and lived in the same", "WARREN E. BUFFETT \u00b7 1930 \u2013 2026", W / 2)],
    5: [("young.jpg", "Harvard Business School", 6.0, "WARREN BUFFETT AS A YOUNG MAN", W / 2)],
    8: [("office_bw.jpg", "Then he started buying", 5.5, None, W / 2)],
    13: [("smiling_stage.jpg", "answering questions", "Munger would lean", None, W / 2)],
    14: [("portrait_hand.jpg", "He wrote his shareholder", "Dexter Shoe", None, W / 2, 0.55)],
    15: [("young.jpg", "He called his own luck", "He never pretended", None, W / 2)],
    16: [("collage_check.jpg", "And then there was the money", 4.5, None, W / 2)],
}


def render_frame(sc, t, it=None):
    img, kw = sc.frame(t)
    if it is not None and it.get("kind") == "seg":
        from doc_core import photo_moment
        for fn, ph, hold, cap, x, *dm in PHOTOS.get(it["idx"], []):
            t0 = sc.P(ph) - 0.3
            t1 = t0 + hold if not isinstance(hold, str) else sc.P(hold) - 0.1
            img, a = photo_moment(img, os.path.join(PH, fn), t, t0, t1, x, H / 2 - 30, 640, cap, dim=dm[0] if dm else 0.78)
            if a > 0:
                kw = dict(kw, grain=kw.get("grain", 5) * (1 - 0.6 * a))
        q = QUESTIONS.get(it["idx"])
        if q:
            from PIL import Image as _I
            from doc_core import sm, seg, rise, GOLD_L
            tq = sc.lead + sc.sp + 0.35
            a = sm(seg(t, tq, tq + 0.9))
            if a > 0:
                img = _I.blend(img, _I.new("RGB", img.size, (6, 6, 5)), 0.9 * a)
                rise(img, q, "corm_i", 64, W / 2, H / 2, t, tq + 0.2, GOLD_L, 1.0, 12)
    return post(camera(img, t, sc, it), t, **_snappy(kw, t, sc, it))


def _snappy(kw, t, sc, it):
    """Shorter dips between scenes for momentum (the cold open and the first scene keep their own timing)."""
    if it is None:
        return kw
    if it.get("kind") == "chapter":
        return dict(kw, fade=1.0)
    if it.get("kind") != "seg" or it.get("idx") == 0:
        return kw
    from doc_core import seg
    fi = 1.0 if it.get("prev") == "chapter" else seg(t, 0, 0.35)
    fo = 1.0 if it.get("next") == "chapter" else 1 - seg(t, sc.dur - 0.35, sc.dur)
    return dict(kw, fade=max(kw.get("fade", 1.0), min(fi, fo)))


_NB = {}


def frame_for(items, k, sc, t):
    """Frame k at time t; chapter cards dissolve from the outgoing scene and into the incoming one."""
    it = items[k]
    out = render_frame(sc, t, it)
    if it["kind"] != "chapter":
        return out
    import numpy as np
    from doc_core import sm, seg
    if k not in _NB:
        pv, nx = items[k - 1], items[k + 1]
        _NB[k] = (render_frame(make(pv), pv["nf"] / FPS - 1.0 / FPS, pv).astype(np.float32),
                  render_frame(make(nx), 0.0, nx).astype(np.float32))
    a_prev, a_next = _NB[k]
    o = out.astype(np.float32)
    ai = sm(seg(t, 0.0, 0.9))
    ao = sm(seg(t, sc.dur - 0.9, sc.dur))
    o = a_prev * (1 - ai) + o * ai
    o = o * (1 - ao) + a_next * ao
    return np.clip(o, 0, 255).astype(np.uint8)


def camera(img, t, sc, it):
    """A slow push with a gentle sideways drift on every scene, so no shot sits still."""
    if it is None or it.get("kind") in ("cold", "credits"):
        return img
    from doc_core import eio
    u = eio(min(1.0, max(0.0, t / max(sc.dur, 0.1))))
    z = 1.0 + 0.035 * u
    side = 1 if (it.get("f0", 0) // 7) % 2 else -1
    dx = side * 16 * (u - 0.5)
    w, h = W / z, H / z
    x0 = min(max((W - w) / 2 + dx, 0.0), W - w)
    y0 = (H - h) / 2
    from PIL import Image as _I
    return img.resize((W, H), _I.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


if __name__ == "__main__":
    items, total = timeline()
    cmd = sys.argv[1]
    if cmd == "timeline":
        for k, it in enumerate(items):
            print(k, it["kind"], it.get("idx", ""), "%.1f" % (it["f0"] / FPS), "%.1f" % it["dur"], "" if it["kind"] != "seg" else ("VO" if it["real"] else "est"))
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
                Image.fromarray(frame_for(items, k, sc, tt)).save(os.path.join(out, "p%02d_%05.1f.png" % (k, tt)))
            print("preview", k)
    elif cmd == "item":
        out = sys.argv[3]
        os.makedirs(out, exist_ok=True)
        if sys.argv[2] == "teaser":  # Part-1 ending card (not in the full timeline)
            k = "teaser"
            it = dict(kind="teaser", dur=6.0, nf=int(6.0 * FPS), f0=7)
            sc = S.Teaser(6.0)
            fn = os.path.join(out, "teaser.mp4")
        else:
            k = int(sys.argv[2])
            it = items[k]
            sc = make(it)
            fn = os.path.join(out, "item_%02d.mp4" % k)
        tmp = fn + ".tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        t0 = time.time()
        for f in range(it["nf"]):
            p.stdin.write((render_frame(sc, f / FPS, it) if k == "teaser" else frame_for(items, k, sc, f / FPS)).tobytes())
            if f % 150 == 0:
                print("item %s: %d/%d %.0fs" % (k, f, it["nf"], time.time() - t0), flush=True)
        p.stdin.close()
        p.wait()
        os.replace(tmp, fn)
        print("done", fn)
