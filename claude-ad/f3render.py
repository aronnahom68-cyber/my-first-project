"""f3render.py preview <out> idx:t,t ... | scene <idx> <out>"""
import os, subprocess, sys, time
from f3core import *
import f3scenes as A
S = A.SCENES
DUR = A.SC

def one(sc, i, idx):
    img, kw = sc.frame(i)
    return post3(img.astype(np.float32), i / FPS, DUR[idx], idx * 100000 + i, **kw)

def preview(out, specs):
    os.makedirs(out, exist_ok=True)
    for spec in specs:
        idx, _, ts = spec.partition(":")
        idx = int(idx); want = sorted(int(float(x) * FPS) for x in ts.split(","))
        sc = S[idx]()
        for i in range(max(want) + 1):
            if i in want:
                Image.fromarray(one(sc, i, idx)).save(f"{out}/f{idx}_{i:03d}.png")
            else:
                sc.frame(i)
        print("preview", idx, flush=True)

def render(idx, out):
    os.makedirs(out, exist_ok=True)
    sc = S[idx](); n = int(round(DUR[idx] * FPS))
    tmp, fin = f"{out}/tmp_f{idx}.mp4", f"{out}/f{idx}.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30", "-an", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); t0 = time.time()
    for i in range(n):
        p.stdin.write(one(sc, i, idx).tobytes())
        if i % 30 == 0: print(f"f{idx}: {i}/{n} {time.time()-t0:.0f}s", flush=True)
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, fin); print("done", fin, flush=True)
    else: sys.exit(1)

if __name__ == "__main__":
    if sys.argv[1] == "preview": preview(sys.argv[2], sys.argv[3:])
    else: render(int(sys.argv[2]), sys.argv[3])
