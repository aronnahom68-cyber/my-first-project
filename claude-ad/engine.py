"""Shared engine for the Claude ad: math helpers, additive drawing, bloom, post-processing."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
W = int(os.environ.get('CW', 1280))
H = W * 9 // 16
FPS = 30
BPM = 100
BEAT = 60.0 / BPM            # 0.6 s
BAR = BEAT * 4               # 2.4 s

# Anthropic brand palette (brand-guidelines skill)
DARK = np.array([20, 20, 19], np.float32) / 255
CREAM = np.array([250, 249, 245], np.float32) / 255
ORANGE = np.array([217, 119, 87], np.float32) / 255
BLUE = np.array([106, 155, 204], np.float32) / 255
GREEN = np.array([120, 140, 93], np.float32) / 255
GRAY = np.array([176, 174, 165], np.float32) / 255

F_INTER = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
F_DISP = "/usr/share/fonts/opentype/inter/InterDisplay-{}.otf"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-{}.ttf"
F_SERIF = "/usr/share/fonts/X11/Type1/c0648bt_.pfb"

_fc = {}


def font(kind, weight, size):
    key = (kind, weight, size)
    if key not in _fc:
        try:
            if kind == "inter":
                p = F_INTER.format(weight)
            elif kind == "disp":
                p = F_DISP.format(weight)
            elif kind == "mono":
                p = F_MONO.format(weight)
            else:
                p = F_SERIF
            _fc[key] = ImageFont.truetype(p, size)
        except Exception:
            _fc[key] = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", size)
    return _fc[key]


# ---------- math ----------
def clamp(x, a=0.0, b=1.0):
    return np.clip(x, a, b) if isinstance(x, np.ndarray) else max(a, min(b, x))


def sstep(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def eo3(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def eo5(x):
    x = clamp(x)
    return 1 - (1 - x) ** 5


def ei3(x):
    x = clamp(x)
    return x ** 3


def eio(x):
    x = clamp(x)
    return np.where(x < 0.5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2) if isinstance(x, np.ndarray) else (4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2)


def back(x, s=1.9):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def pulse(t, period=BEAT, k=6.0):
    return math.exp(-((t % period) / period) * k)


def seg(t, a, b):
    """0..1 progress of t within [a,b]"""
    return clamp((t - a) / (b - a))


# ---------- buffers ----------
def blank():
    return np.zeros((H, W, 3), np.float32)


def u8(a):
    return np.clip(a * 255.0, 0, 255).astype(np.uint8)


def from_layer(im):
    return np.asarray(im, dtype=np.float32) / 255.0


def new_layer():
    im = Image.new("RGB", (W, H), (0, 0, 0))
    return im, ImageDraw.Draw(im)


def col255(c, k=1.0):
    return tuple(int(clamp(v * k) * 255) for v in c)


def splat(acc, x, y, col, amp):
    """bilinear additive splat of N points. col (N,3) or (3,), amp (N,) or scalar"""
    x = np.asarray(x, np.float32)
    y = np.asarray(y, np.float32)
    n = x.shape[0]
    col = np.broadcast_to(np.asarray(col, np.float32), (n, 3))
    amp = np.broadcast_to(np.asarray(amp, np.float32), (n,))
    xi = np.floor(x).astype(np.int32)
    yi = np.floor(y).astype(np.int32)
    fx = x - xi
    fy = y - yi
    ok = (xi >= 0) & (xi < W - 1) & (yi >= 0) & (yi < H - 1)
    if not ok.any():
        return
    xi, yi, fx, fy, c, a = xi[ok], yi[ok], fx[ok], fy[ok], col[ok], amp[ok]
    flat = acc.reshape(-1, 3)
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)),
                      (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        np.add.at(flat, (yi + dy) * W + (xi + dx), c * (a * w)[:, None])


def _blur(a, scale, radius):
    im = Image.fromarray(u8(a))
    sm = im.resize((W // scale, H // scale), Image.BILINEAR).filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(sm.resize((W, H), Image.BICUBIC), dtype=np.float32) / 255.0


def bloom(a, strength=1.0):
    src = np.clip((a - 0.22) * 1.25, 0, 1.0)
    b = _blur(src, 4, 3.5) * 0.5 + _blur(src, 8, 5) * 0.5 + _blur(src, 16, 6) * 0.55
    return a + b * strength


def text_tracked(d, cx, y, s, fnt, fill, tracking=0.0, anchor="m", alphas=None, dys=None):
    """draw letter-spaced text. anchor m=center, l=left. alphas/dys per-letter lists (alpha scales fill)."""
    widths = [fnt.getlength(ch) for ch in s]
    total = sum(widths) + tracking * (len(s) - 1)
    x = cx - total / 2 if anchor == "m" else cx
    for i, ch in enumerate(s):
        a = 1.0 if alphas is None else alphas[i]
        dy = 0 if dys is None else dys[i]
        if a > 0.01 and ch != " ":
            f = tuple(int(v * a) for v in fill)
            d.text((x, y + dy), ch, font=fnt, fill=f)
        x += widths[i] + tracking
    return total


def kinetic(d, x, y, s, fnt, fill, t, t0, dur=0.7, stagger=0.045, rise=46, tracking=0.0, anchor="l"):
    """per-letter staggered rise+fade reveal"""
    n = len(s)
    al, dy = [], []
    for i in range(n):
        p = eo5((t - t0 - i * stagger) / dur)
        al.append(p)
        dy.append((1 - p) * rise)
    return text_tracked(d, x, y, s, fnt, fill, tracking, anchor, al, dy)


def line_glow(d, p0, p1, col, w=2):
    d.line([p0, p1], fill=col, width=w)


# ---------- projection ----------
def rot_y(p, a):
    c, s = math.cos(a), math.sin(a)
    x, z = p[..., 0], p[..., 2]
    return np.stack([x * c + z * s, p[..., 1], -x * s + z * c], -1)


def rot_x(p, a):
    c, s = math.cos(a), math.sin(a)
    y, z = p[..., 1], p[..., 2]
    return np.stack([p[..., 0], y * c - z * s, y * s + z * c], -1)


def rot_z(p, a):
    c, s = math.cos(a), math.sin(a)
    x, y = p[..., 0], p[..., 1]
    return np.stack([x * c - y * s, x * s + y * c, p[..., 2]], -1)


def project(p, cx=W / 2, cy=H / 2, f=900.0, cam=900.0):
    z = p[..., 2] + cam
    z = np.maximum(z, 1.0)
    s = f / z
    return p[..., 0] * s + cx, p[..., 1] * s + cy, s, z


def persp_coeffs(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float))


# ---------- spark (logo) ----------
RAY_LEN = [1.0, 0.62, 0.86, 0.60, 0.95, 0.66, 1.0, 0.62, 0.88, 0.64, 0.93, 0.70]


def spark_targets(n, R, rng):
    """random points that fill a 12-ray spark, centred at 0,0"""
    pts = []
    k = len(RAY_LEN)
    ids = rng.integers(0, k, n)
    u = rng.random(n)
    r = (0.06 + 0.94 * np.sqrt(u)) * np.array(RAY_LEN)[ids] * R
    ang = ids * (2 * math.pi / k) + 0.18 * np.sin(ids * 1.7)
    half = 0.17 * R * (1 - r / (np.array(RAY_LEN)[ids] * R + 1e-6)) ** 0.8 + 0.02 * R
    off = rng.normal(0, 0.45, n) * half
    x = np.cos(ang) * r - np.sin(ang) * off
    y = np.sin(ang) * r + np.cos(ang) * off
    return np.stack([x, y], -1).astype(np.float32)


def draw_spark(d, cx, cy, R, rot=0.0, grow=None, col=(217, 119, 87), core=(255, 220, 190)):
    """vector spark: 12 tapered rays. grow: per-ray 0..1 (list) or None"""
    k = len(RAY_LEN)
    for i in range(k):
        g = 1.0 if grow is None else grow[i]
        if g <= 0.001:
            continue
        ang = rot + i * (2 * math.pi / k) + 0.18 * math.sin(i * 1.7)
        L = RAY_LEN[i] * R * g
        wb = 0.17 * R * 0.9
        ca, sa = math.cos(ang), math.sin(ang)
        pa = (cx + sa * -wb * 0.55 * g, cy + ca * wb * 0.55 * g)
        pb = (cx + sa * wb * 0.55 * g, cy - ca * wb * 0.55 * g)
        # polygon: base two corners -> mid shoulders -> tip
        mid = 0.55 * L
        sh = wb * 0.62 * g
        pts = [pa,
               (cx + ca * mid - sa * sh, cy + sa * mid + ca * sh),
               (cx + ca * L, cy + sa * L),
               (cx + ca * mid + sa * sh, cy + sa * mid - ca * sh),
               pb]
        d.polygon(pts, fill=col)
    d.ellipse([cx - R * 0.12, cy - R * 0.12, cx + R * 0.12, cy + R * 0.12], fill=core)


# ---------- post ----------
_rng = np.random.default_rng(7)
_vy, _vx = np.mgrid[0:H, 0:W].astype(np.float32)
_vig = 1.0 - 0.55 * (((_vx - W / 2) / (W * 0.62)) ** 2 + ((_vy - H / 2) / (H * 0.72)) ** 2)
_vig = np.clip(_vig, 0.25, 1.0)[..., None].astype(np.float32)
BAR_H = 34


def post(img, t, scene_t, total_t, beat_k=0.0, glitch=0.0, flash=0.0, fade=1.0, shake=0.0,
         hud_left="", hud_right="", ca=2.0, seed=0):
    """img: HDR float. Bloom, grade, CA, grain, glitch, letterbox HUD. returns uint8 HxWx3"""
    rng = np.random.default_rng(seed)
    if shake > 0.01:
        dx = int(rng.normal(0, shake)); dy = int(rng.normal(0, shake))
        img = np.roll(img, (dy, dx), (0, 1))
    img = bloom(img, 1.0)
    if flash > 0.001:
        img = img + flash * np.array([1.0, 0.82, 0.68], np.float32)
    # filmic-ish tone map
    img = 1.0 - np.exp(-img * 1.25)
    img = np.clip(img - 0.012, 0, 1)
    # chromatic aberration (radial-ish: stronger on edges via two shifts)
    s = int(round(ca + glitch * 10))
    if s > 0:
        r = np.roll(img[..., 0], s, 1)
        b = np.roll(img[..., 2], -s, 1)
        img = np.stack([r, img[..., 1], b], -1)
    # glitch: band displacement
    if glitch > 0.02:
        nb = int(6 + 18 * glitch)
        for _ in range(nb):
            y0 = int(rng.integers(0, H - 8))
            hh = int(rng.integers(4, 60 * glitch + 8))
            dx = int(rng.normal(0, 70 * glitch))
            img[y0:y0 + hh] = np.roll(img[y0:y0 + hh], dx, 1)
    # grade: cool shadows / warm highlights
    lum = img.mean(-1, keepdims=True)
    img = img + (1 - lum) ** 2 * np.array([-0.004, 0.006, 0.022], np.float32) \
        + lum ** 2 * np.array([0.03, 0.012, -0.02], np.float32)
    img = img * _vig
    img = img + rng.standard_normal((H, W, 1), dtype=np.float32) * 0.016
    img = np.clip(img, 0, 1) * fade
    out = u8(img)
    # letterbox + HUD
    out[:BAR_H] = 0
    out[-BAR_H:] = 0
    im = Image.fromarray(out)
    d = ImageDraw.Draw(im)
    f = font("mono", "Regular", 12)
    g = int(150 * fade)
    d.text((28, H - BAR_H + 10), hud_left, font=f, fill=(g, g, g - 6 if g > 6 else 0))
    tc = "%02d:%02d:%02d" % (int(t // 60), int(t % 60), int((t * FPS) % FPS))
    d.text((W - 28 - 70, H - BAR_H + 10), tc, font=f, fill=(g, g, g))
    d.text((28, 11), "CLAUDE  /  ADVERTISEMENT", font=f, fill=(int(g * 0.8),) * 3)
    d.text((W - 28 - f.getlength(hud_right), 11), hud_right, font=f, fill=(int(217 * fade * .8), int(119 * fade * .8), int(87 * fade * .8)))
    # progress line in bottom bar
    d.rectangle([0, H - 2, int(W * clamp(t / total_t)), H], fill=(int(217 * fade), int(119 * fade), int(87 * fade)))
    return np.asarray(im)
