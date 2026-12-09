"""MoneyMind brand kit: shared marks, plates and type, in the art direction of the Buffett documentary."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "..", "buffett"))
from doc_core import CHAR, CHAR2, CREAM, PAPER, GOLD, GOLD_L, GOLD_D, RED, INK, MUTE, WHITE, FONTS, FD  # noqa

OUT = os.path.join(ROOT, "export")
os.makedirs(OUT, exist_ok=True)


def font(kind, size):
    p = FONTS[kind]
    return ImageFont.truetype(p if p.startswith("/") else os.path.join(FD, p), int(size))


def grid(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return xx / w, yy / h


def dark(w, h, cx=0.42, cy=0.38, warm=1.0, seed=3, grain=5.0):
    """Charcoal plate with one warm off-axis light, vignette and film grain."""
    x, y = grid(w, h)
    asp = w / h
    d = np.sqrt(((x - cx) * asp) ** 2 + (y - cy) ** 2) / max(asp, 1.0)
    u = np.clip(d / 0.95, 0, 1)[..., None] ** 1.25
    c_in = np.array([46, 39, 31], np.float32) * warm + np.array(CHAR2, np.float32) * (1 - warm)
    arr = c_in * (1 - u) + np.array([9, 9, 8], np.float32) * u
    rng = np.random.default_rng(seed)
    arr += rng.standard_normal((h, w, 1)).astype(np.float32) * grain
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGB")


def paper(w, h, seed=1):
    rng = np.random.default_rng(seed)
    n1 = rng.standard_normal((h // 8 + 1, w // 8 + 1)).astype(np.float32)
    n1 = np.asarray(Image.fromarray(((n1 * 30 + 128).clip(0, 255)).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) - 128
    n2 = rng.standard_normal((h, w)).astype(np.float32) * 4
    x, y = grid(w, h)
    vig = 1 - 0.22 * (((x - 0.5) * 1.4) ** 2 + ((y - 0.5) * 1.6) ** 2)
    arr = (np.array(PAPER, np.float32) + (n1 * 0.18 + n2)[..., None]) * vig[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGB")


def glow(img, x, y, r, color, alpha, power=2.0):
    w, h = img.size
    xx, yy = grid(w, h)
    d = np.sqrt((xx * w - x) ** 2 + (yy * h - y) ** 2) / r
    a = (np.clip(1 - d, 0, 1) ** power * alpha)[..., None]
    arr = np.asarray(img, np.float32) + a * np.array(color, np.float32)
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGB")


# ------------------------------------------------------------------ the mark
def keyhole_mask(S, cx, cy, s, gap=0):
    """The MoneyMind 'Aperture': a keyhole of light. s = overall height.
    Head circle radius .30s; stem flares downward like shoulders."""
    ss = 4
    m = Image.new("L", (S * ss, S * ss), 0)
    d = ImageDraw.Draw(m)
    r = 0.27 * s * ss
    hx, hy = cx * ss, (cy - 0.5 * s + 0.27 * s) * ss
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=255)
    bot = (cy + 0.5 * s) * ss
    tw, bw = 0.12 * s * ss, 0.27 * s * ss
    if gap:
        # the opening separates into head and shoulders: a keyhole that is also a person
        top = hy + r + gap * s * ss
        tw2 = 0.15 * s * ss
        trap = Image.new("L", m.size, 0)
        ImageDraw.Draw(trap).polygon([(hx - tw2, top), (hx + tw2, top), (hx + bw, bot), (hx - bw, bot)], fill=255)
        ell = Image.new("L", m.size, 0)
        ry = (bot - top) * 1.0
        ImageDraw.Draw(ell).ellipse([hx - bw * 1.05, top, hx + bw * 1.05, top + 2 * ry], fill=255)
        body = ImageChops.multiply(trap, ell)
        m = ImageChops.lighter(m, body)
    else:
        top = hy + r * 0.5
        tw, bw = 0.085 * s * ss, 0.215 * s * ss
        d.polygon([(hx - tw, top), (hx + tw, top), (hx + bw, bot), (hx - bw, bot)], fill=255)
    return m.resize((S, S), Image.LANCZOS)


def light_fill(mask, top=(250, 240, 218), bottom=GOLD):
    w, h = mask.size
    a = np.asarray(mask, np.float32) / 255
    ys = np.nonzero(a.max(1) > 0.01)[0]
    y0, y1 = ys.min(), ys.max()
    t = np.clip((np.arange(h, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None, None] ** 1.4
    col = np.array(top, np.float32) * (1 - t) + np.array(bottom, np.float32) * t
    return col * np.ones((h, w, 3), np.float32), a[..., None]


def comp(base, rgb, a):
    b = np.asarray(base, np.float32)
    return Image.fromarray((b * (1 - a) + rgb * a).clip(0, 255).astype(np.uint8), "RGB")


def draw_mark(img, cx, cy, s, spill=True, ring=None, ring_color=GOLD, ring_w=None, flat=False):
    """Paint the Aperture onto img (RGB). cx,cy in px, s = height px."""
    w, h = img.size
    S = max(w, h)
    m = keyhole_mask(S, cx, cy, s).crop((0, 0, w, h))
    if spill and not flat:
        # light falling through the keyhole onto the dark: a faint, soft cone below it
        cone = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(cone)
        b = cy + 0.5 * s
        d.polygon([(cx - 0.27 * s, b), (cx + 0.27 * s, b), (cx + 0.95 * s, b + 1.3 * s), (cx - 0.95 * s, b + 1.3 * s)], fill=255)
        cone = cone.filter(ImageFilter.GaussianBlur(s * 0.18))
        ca = (np.asarray(cone, np.float32) / 255)[..., None]
        _, yy = grid(w, h)
        fall = np.clip(1 - (yy[..., None] * h - b) / (1.3 * s), 0, 1) ** 1.6
        arr = np.asarray(img, np.float32) + ca * fall * 0.11 * np.array(GOLD_L, np.float32)
        img = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGB")
        # halo hugging the opening (restrained)
        halo = m.filter(ImageFilter.GaussianBlur(s * 0.06))
        ha = (np.asarray(halo, np.float32) / 255)[..., None]
        img = Image.fromarray((np.asarray(img, np.float32) + ha * 0.22 * np.array(GOLD, np.float32)).clip(0, 255).astype(np.uint8), "RGB")
    if flat:
        rgb, a = np.ones((h, w, 3), np.float32) * np.array(flat, np.float32), (np.asarray(m, np.float32) / 255)[..., None]
    else:
        rgb, a = light_fill(m)
    img = comp(img, rgb, a)
    if ring:
        ss = 4
        rl = Image.new("L", (w * ss, h * ss), 0)
        d = ImageDraw.Draw(rl)
        R = ring * ss
        lw = int((ring_w or max(2, ring * 0.016)) * ss)
        d.ellipse([cx * ss - R, cy * ss - R, cx * ss + R, cy * ss + R], outline=255, width=lw)
        # north point: a single small notch of light at the top of the ring
        pr = lw * 1.9
        d.ellipse([cx * ss - pr, cy * ss - R - pr + lw / 2, cx * ss + pr, cy * ss - R + pr + lw / 2], fill=255)
        rl = rl.resize((w, h), Image.LANCZOS)
        ra = (np.asarray(rl, np.float32) / 255)[..., None]
        img = comp(img, np.ones((h, w, 3), np.float32) * np.array(ring_color, np.float32), ra * 0.9)
    return img


def tracked(d, xy, s, f, fill, track=0.0, anchor="mm"):
    """Draw letter-spaced text (track in em/1000)."""
    sp = f.size * track / 1000
    widths = [f.getlength(ch) for ch in s]
    tw = sum(widths) + sp * (len(s) - 1)
    x, y = xy
    if anchor[0] == "m":
        x -= tw / 2
    elif anchor[0] == "r":
        x -= tw
    for ch, cw in zip(s, widths):
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
        x += cw + sp
    return tw


def vignette(img, k=0.35):
    w, h = img.size
    x, y = grid(w, h)
    v = 1 - k * (((x - 0.5) * 1.3) ** 2 + ((y - 0.5) * 1.5) ** 2) * 2
    return Image.fromarray((np.asarray(img, np.float32) * np.clip(v, 0, 1)[..., None]).clip(0, 255).astype(np.uint8))
