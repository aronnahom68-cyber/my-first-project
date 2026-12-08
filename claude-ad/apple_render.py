"""apple_render.py preview <outdir> idx[:t,t,...] ...  |  apple_render.py scene <idx> <outdir>"""
import os
import subprocess
import sys
import time
from PIL import Image
from engine import FPS, W, H
from apple import post_clean
import apple_scenes as A

S = A.SCENES
DUR = [c.dur for c in S]
START = [sum(DUR[:i]) for i in range(len(S))]


def one(sc, i, idx, dur):
    img, kw = sc.frame(i)
    return post_clean(img.astype("float32"), i / FPS, dur, idx * 100000 + i, **kw)


def preview(outdir, specs):
    os.makedirs(outdir, exist_ok=True)
    for spec in specs:
        idx, _, ts = spec.partition(":")
        idx = int(idx)
        want = sorted(int(float(x) * FPS) for x in ts.split(",")) if ts else [int(S[idx].dur * FPS * f) for f in (.2, .5, .8)]
        sc = S[idx]()
        n = int(sc.dur * FPS)
        for i in range(max(want) + 1):
            if i in want:
                Image.fromarray(one(sc, i, idx, sc.dur)).save(f"{outdir}/a{idx}_{i:03d}.png")
            else:
                sc.frame(i)
        print("preview", idx, flush=True)


def render(idx, outdir):
    os.makedirs(outdir, exist_ok=True)
    sc = S[idx]()
    n = int(round(sc.dur * FPS))
    tmp, fin = f"{outdir}/tmp_a{idx}.mp4", f"{outdir}/a{idx}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-g", "30", "-an", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        p.stdin.write(one(sc, i, idx, sc.dur).tobytes())
        if i % 30 == 0:
            print(f"a{idx}: {i}/{n} {time.time() - t0:.0f}s", flush=True)
    p.stdin.close()
    if p.wait() == 0:
        os.rename(tmp, fin)
        print("done", fin, flush=True)
    else:
        sys.exit(1)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2], sys.argv[3:])
    else:
        render(int(sys.argv[2]), sys.argv[3])
