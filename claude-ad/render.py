"""usage: render.py preview <outdir> [scene_idx ...]   |   render.py scene <idx> <outdir>"""
import os
import subprocess
import sys
import time
import numpy as np
from PIL import Image
from engine import *
import scenes

S = scenes.SCENES
DUR = [c.n / FPS for c in S]
START = [sum(DUR[:i]) for i in range(len(S))]
TOTAL = sum(DUR)


def run_frame(sc, i, idx):
    img, kw = sc.frame(i)
    t = START[idx] + i / FPS
    g = kw.pop("glitch", 0.0)
    g = g * math.exp(-i / 4.0) if i < 12 else g
    return post(img.astype(np.float32), t, i / FPS, TOTAL, glitch=g, seed=idx * 100000 + i, **kw)


def preview(outdir, idxs):
    os.makedirs(outdir, exist_ok=True)
    pts = {0: [20, 70, 118, 140], 1: [30, 90, 150, 200], 2: [40, 100, 170, 210], 3: [40, 100, 160, 205],
           4: [40, 70, 130, 200], 5: [30, 75, 110, 138], 6: [20, 70, 120, 190]}
    for idx in idxs:
        sc = S[idx]()
        want = set(pts[idx])
        for i in range(max(want) + 1):
            if i in want:
                a = run_frame(sc, i, idx)
                Image.fromarray(a).save(f"{outdir}/s{idx}_{i:03d}.png")
            else:
                sc.frame(i)  # advance state
        print("preview scene", idx, flush=True)


def render(idx, outdir):
    os.makedirs(outdir, exist_ok=True)
    sc = S[idx]()
    tmp = f"{outdir}/tmp_scene{idx}.mp4"
    final = f"{outdir}/scene{idx}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-g", "30", "-bf", "2", "-an", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(sc.n):
        p.stdin.write(run_frame(sc, i, idx).tobytes())
        if i % 30 == 0:
            print(f"scene {idx}: {i}/{sc.n}  {time.time() - t0:.0f}s", flush=True)
    p.stdin.close()
    if p.wait() == 0:
        os.rename(tmp, final)
        print("done", final, flush=True)
    else:
        sys.exit(1)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2], [int(a) for a in sys.argv[3:]] or range(len(S)))
    else:
        render(int(sys.argv[2]), sys.argv[3])
