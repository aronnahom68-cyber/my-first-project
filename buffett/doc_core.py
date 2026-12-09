"""Core toolkit for the Warren Buffett documentary: fonts, palette, easing, cached text sprites,
plates, line-art reveal, particles and the film-look post pass. 1920x1080, 30 fps."""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 1920, 1080
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts")

CHAR = (22, 21, 19)
CHAR2 = (34, 32, 29)
CREAM = (238, 229, 209)
PAPER = (231, 220, 196)
GOLD = (201, 163, 78)
GOLD_L = (226, 196, 128)
GOLD_D = (140, 110, 50)
RED = (138, 30, 30)
INK = (44, 38, 31)
MUTE = (146, 138, 124)
WHITE = (246, 241, 230)

FONTS = {
    "serif": "eb-garamond-400-normal.ttf",
    "serif_i": "eb-garamond-400-italic.ttf",
    "serif_m": "eb-garamond-500-normal.ttf",
    "serif_b": "eb-garamond-600-normal.ttf",
    "corm": "cormorant-garamond-500-normal.ttf",
    "corm_b": "cormorant-garamond-600-normal.ttf",
    "corm_i": "cormorant-garamond-500-italic.ttf",
    "disp": "playfair-display-700-normal.ttf",
    "disp_i": "playfair-display-400-italic.ttf",
    "sans": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "sans_m": "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf",
    "sans_b": "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",
    "mono": "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
}
_fc = {}


def fnt(kind, size):
    k = (kind, int(size))
    if k not in _fc:
        p = FONTS[kind]
        _fc[k] = ImageFont.truetype(p if p.startswith("/") else os.path.join(FD, p), int(size))
    return _fc[k]


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else float(t >= a)


def sm(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def eo(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def eio(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def lerp(a, b, u):
    return a + (b - a) * u


def mix(c1, c2, u):
    return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- text sprites
_tc = {}


def text_sprite(s, kind, size, color, track=0.0):
    """RGBA sprite of a single line of text (cached). track in em/1000."""
    key = (s, kind, int(size), color, track)
    if key in _tc:
        return _tc[key]
    f = fnt(kind, size)
    if track == 0:
        bb = f.getbbox(s)
        w, h = bb[2] - bb[0] + 8, int(size * 1.45)
        im = Image.new("RGBA", (max(1, w), h), color + (0,))
        d = ImageDraw.Draw(im)
        d.text((4 - bb[0], int(size * 0.18)), s, font=f, fill=color + (255,))
    else:
        adv = [f.getlength(ch) + size * track / 1000 for ch in s]
        w = int(sum(adv) - size * track / 1000) + 8
        h = int(size * 1.45)
        im = Image.new("RGBA", (max(1, w), h), color + (0,))
        d = ImageDraw.Draw(im)
        x = 4
        for ch, a in zip(s, adv):
            d.text((x, int(size * 0.18)), ch, font=f, fill=color + (255,))
            x += a
    _tc[key] = im
    return im


def put(img, spr, x, y, alpha=1.0, anchor="mm", scale=1.0):
    """Paste sprite on RGB img with alpha. anchor: l/m/r + t/m/b."""
    if alpha <= 0.003:
        return
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    w, h = spr.size
    ax = {"l": 0, "m": w / 2, "r": w}[anchor[0]]
    ay = {"t": 0, "m": h / 2, "b": h}[anchor[1]]
    a = spr.getchannel("A")
    if alpha < 0.997:
        a = a.point(lambda v, k=alpha: int(v * k))
    img.paste(spr.convert("RGB"), (int(round(x - ax)), int(round(y - ay))), a)


def text(img, s, kind, size, x, y, color=CREAM, alpha=1.0, anchor="mm", track=0.0, scale=1.0):
    put(img, text_sprite(s, kind, size, color, track), x, y, alpha, anchor, scale)


def text_w(s, kind, size, track=0.0):
    return text_sprite(s, kind, size, (255, 255, 255), track).width - 8


def rise(img, s, kind, size, x, y, t, t0, color=CREAM, dur=0.9, dy=18, anchor="mm", track=0.0, out=None):
    """Fade + rise in at t0; optional fade out window out=(a,b)."""
    u = eo(seg(t, t0, t0 + dur))
    a = u
    if out:
        a *= 1 - sm(seg(t, out[0], out[1]))
    text(img, s, kind, size, x, y + dy * (1 - u), color, a, anchor, track)


def wrap(s, kind, size, maxw):
    f = fnt(kind, size)
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        tr = (cur + " " + w_).strip()
        if f.getlength(tr) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = tr
    if cur:
        lines.append(cur)
    return lines


def para(img, s, kind, size, x, y, t, t0, color=CREAM, maxw=1300, lh=1.32, stagger=0.25, anchor="mm", out=None, dur=1.0):
    lines = wrap(s, kind, size, maxw)
    n = len(lines)
    y0 = y - (n - 1) * size * lh / 2 if anchor[1] == "m" else y
    for i, ln in enumerate(lines):
        rise(img, ln, kind, size, x, y0 + i * size * lh, t, t0 + i * stagger, color, dur, 14, anchor[0] + "m", out=out)
    return n


def typewriter(img, s, kind, size, x, y, t, t0, cps=28, color=CREAM, anchor="lm", alpha=1.0):
    n = int(max(0, (t - t0) * cps))
    if n <= 0:
        return 0
    sub = s[:n]
    text(img, sub, kind, size, x, y, color, alpha, anchor)
    return n


# ---------------------------------------------------------------- plates & sprites
_gc = {}


def glow(r, color, power=2.0):
    key = (int(r), color, power)
    if key not in _gc:
        n = int(r) * 2
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
        a = np.clip(1 - d, 0, 1) ** power
        arr = np.zeros((n, n, 4), np.uint8)
        arr[..., :3] = color
        arr[..., 3] = (a * 255).astype(np.uint8)
        _gc[key] = Image.fromarray(arr, "RGBA")
    return _gc[key]


def add_glow(img, x, y, r, color, alpha=1.0, power=2.0):
    """Additive warm light."""
    if alpha <= 0.01:
        return
    g = glow(r, color, power)
    a = np.asarray(g, np.float32)
    rgb = (a[..., :3] * (a[..., 3:4] / 255.0) * alpha).astype(np.uint8)
    lay = Image.fromarray(rgb, "RGB")
    x0, y0 = int(x - r), int(y - r)
    box = (max(0, x0), max(0, y0), min(W, x0 + lay.width), min(H, y0 + lay.height))
    if box[2] <= box[0] or box[3] <= box[1]:
        return
    crop = img.crop(box)
    l2 = lay.crop((box[0] - x0, box[1] - y0, box[2] - x0, box[3] - y0))
    img.paste(ImageChops.add(crop, l2), box[:2])


def radial_plate(c_in, c_out, cx=0.5, cy=0.45, rad=0.9, w=W, h=H):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx / w - cx) * 1.6) ** 2 + (yy / h - cy) ** 2) / rad
    u = np.clip(d, 0, 1)[..., None] ** 1.3
    arr = np.array(c_in, np.float32) * (1 - u) + np.array(c_out, np.float32) * u
    return Image.fromarray(arr.astype(np.uint8), "RGB")


_pc = {}


def dark_plate(warm=1.0):
    k = ("dark", warm)
    if k not in _pc:
        _pc[k] = radial_plate(mix(CHAR2, (58, 48, 36), 0.5 * warm), (10, 10, 9))
    return _pc[k]


def paper_plate(w=W, h=H, seed=1):
    k = ("paper", w, h, seed)
    if k not in _pc:
        rng = np.random.default_rng(seed)
        base = np.array(PAPER, np.float32)[None, None]
        n1 = rng.standard_normal((h // 8 + 1, w // 8 + 1)).astype(np.float32)
        n1 = np.asarray(Image.fromarray(((n1 * 30 + 128).clip(0, 255)).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) - 128
        n2 = rng.standard_normal((h, w)).astype(np.float32) * 4
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        vig = 1 - 0.22 * (((xx / w - 0.5) * 1.4) ** 2 + ((yy / h - 0.5) * 1.6) ** 2)
        arr = (base + (n1 * 0.18 + n2)[..., None]) * vig[..., None]
        _pc[k] = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGB")
    return _pc[k]


def cam(plate, t, dur, z0=1.0, z1=1.08, px0=0.5, py0=0.5, px1=0.5, py1=0.5):
    """Ken Burns crop of a plate (any size >= W,H aspect) to W,H."""
    u = eio(seg(t, 0, dur))
    z = lerp(z0, z1, u)
    pw, ph = plate.size
    cw, ch = pw / z, pw / z * H / W
    if ch > ph:
        ch = ph / z
        cw = ch * W / H
    cx = lerp(px0, px1, u) * pw
    cy = lerp(py0, py1, u) * ph
    x0 = clamp(cx - cw / 2, 0, pw - cw)
    y0 = clamp(cy - ch / 2, 0, ph - ch)
    return plate.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)


def line_art(draw_fn, w=W, h=H, ss=2, color=GOLD, width=3):
    """Render line art supersampled; returns RGBA (antialiased)."""
    im = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    draw_fn(d, ss, width * ss)
    a = im.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), color + (0,))
    out.putalpha(a)
    return out


def wipe_mask(w, h, u, mode="lr", soft=0.08, cx=0.5, cy=0.5):
    """L mask revealing u in [0,1]."""
    if mode == "lr":
        x = np.linspace(0, 1, w, dtype=np.float32)
        m = np.clip((u * (1 + soft) - x) / soft, 0, 1)
        return Image.fromarray((np.tile(m, (h, 1)) * 255).astype(np.uint8), "L")
    if mode == "bt":
        y = np.linspace(1, 0, h, dtype=np.float32)
        m = np.clip((u * (1 + soft) - y) / soft, 0, 1)
        return Image.fromarray((np.tile(m[:, None], (1, w)) * 255).astype(np.uint8), "L")
    # radial
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx / w - cx) ** 2 * (w / h) ** 2 + (yy / h - cy) ** 2) / 1.2
    m = np.clip((u * (1 + soft) - d) / soft, 0, 1)
    return Image.fromarray((m * 255).astype(np.uint8), "L")


def reveal(img, art, u, mode="lr", alpha=1.0, offset=(0, 0), soft=0.08, cx=0.5, cy=0.5):
    if u <= 0 or alpha <= 0:
        return
    a = art.getchannel("A")
    if u < 1:
        a = ImageChops.multiply(a, wipe_mask(art.width, art.height, u, mode, soft, cx, cy))
    if alpha < 1:
        a = a.point(lambda v, k=alpha: int(v * k))
    img.paste(art.convert("RGB"), offset, a)


# ---------------------------------------------------------------- particles
class Dust:
    def __init__(s, n=70, seed=3, region=(0, 0, W, H), color=GOLD_L):
        r = np.random.default_rng(seed)
        s.p = r.random((n, 2)) * [region[2] - region[0], region[3] - region[1]] + region[:2]
        s.v = (r.random((n, 2)) - 0.5) * [14, 10] + [0, -4]
        s.sz = r.choice([2, 3, 4, 6], n, p=[0.45, 0.3, 0.18, 0.07])
        s.ph = r.random(n) * 6.28
        s.color = color
        s.spr = {k: glow(k * 2, color, 1.6) for k in (2, 3, 4, 6)}

    def draw(s, img, t, alpha=1.0):
        if alpha <= 0.01:
            return
        for (x, y), (vx, vy), z, ph in zip(s.p, s.v, s.sz, s.ph):
            xx = (x + vx * t + 8 * math.sin(t * 0.4 + ph)) % W
            yy = (y + vy * t) % H
            a = alpha * (0.35 + 0.35 * math.sin(t * 0.9 + ph * 3))
            put(img, s.spr[z], xx, yy, a)


# ---------------------------------------------------------------- post / film look
_post = {}


def _post_init():
    if _post:
        return
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.42 * (((xx / W - 0.5) * 1.25) ** 2 + ((yy / H - 0.5) * 1.5) ** 2) ** 1.1
    _post["vig"] = np.clip(v, 0, 1)[..., None].astype(np.float32)
    r = np.random.default_rng(11)
    _post["grain"] = [(r.standard_normal((H // 2, W // 2)).astype(np.float32)) for _ in range(6)]


def post(img, t, grain=5.0, vig=1.0, fade=1.0, warm=0.0, flicker=0.0, lift=0.0):
    _post_init()
    a = np.asarray(img, np.float32)
    if vig > 0:
        a = a * (1 - vig * (1 - _post["vig"]))
    if warm:
        a = a * np.array([1 + 0.04 * warm, 1 + 0.01 * warm, 1 - 0.05 * warm], np.float32)
    if lift:
        a = a + lift
    if flicker:
        a = a * (1 + flicker * (0.5 - ((math.sin(t * 37.1) * 43758.5) % 1)) * 0.06)
    if grain > 0:
        g = _post["grain"][int(t * FPS) % 6]
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)
        a = a + g[..., None] * (grain * 0.45)
    if fade < 1:
        a = a * max(0.0, fade)
    return np.clip(a, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- silhouette cut-outs (illustration, not a likeness)
_PROFILE = [(0.33, 0.30), (0.40, 0.15), (0.52, 0.11), (0.61, 0.16), (0.645, 0.24), (0.655, 0.29), (0.672, 0.33), (0.695, 0.375),
            (0.668, 0.392), (0.668, 0.41), (0.664, 0.425), (0.66, 0.447), (0.635, 0.475), (0.585, 0.49), (0.565, 0.545), (0.60, 0.60),
            (0.74, 0.68), (0.86, 0.80), (0.92, 1.0), (0.02, 1.0), (0.06, 0.82), (0.18, 0.68), (0.36, 0.60), (0.40, 0.52), (0.36, 0.44), (0.325, 0.38)]


def _spline(pts, n=12):
    out = []
    P = pts + pts[:3]
    for i in range(len(pts)):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(n):
            u = k / n
            u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in range(2)))
    return out


_sc = {}


def silhouette(h, fill=(18, 17, 15), rim=GOLD_L, paper=True, flip=False, glasses=True):
    """Paper cut-out of a man's head-and-shoulders profile (glasses, suit). Generic illustration."""
    key = (int(h), fill, rim, paper, flip, glasses)
    if key in _sc:
        return _sc[key]
    ss = 2
    S = int(h) * ss
    pts = [(x * S, y * S) for x, y in _spline(_PROFILE)]
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    d.polygon(pts, fill=255)
    # cut-out border (slightly larger shape) + shadow
    border = m.filter(ImageFilter.MaxFilter(int(S * 0.018) | 1))
    shadow = border.filter(ImageFilter.GaussianBlur(S * 0.02))
    W2 = S + int(S * 0.08)
    out = Image.new("RGBA", (W2, W2), (0, 0, 0, 0))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh.putalpha(shadow.point(lambda v: int(v * 0.55)))
    out.alpha_composite(sh, (int(S * 0.05), int(S * 0.05)))
    if paper:
        bd = Image.new("RGBA", (S, S), PAPER + (0,))
        bd.putalpha(border)
        out.alpha_composite(bd, (int(S * 0.02), int(S * 0.02)))
    body = Image.new("RGBA", (S, S), fill + (0,))
    body.putalpha(m)
    dd = ImageDraw.Draw(body)
    # suit lapel + shirt collar + tie hint, ear, glasses
    lc = tuple(min(255, c + 22) for c in fill) + (255,)
    dd.line([(0.565 * S, 0.56 * S), (0.52 * S, 0.72 * S), (0.62 * S, 1.0 * S)], fill=lc, width=max(2, S // 160))
    dd.polygon([(0.565 * S, 0.545 * S), (0.60 * S, 0.60 * S), (0.575 * S, 0.635 * S)], fill=(200, 192, 176, 255))
    dd.ellipse([0.46 * S, 0.29 * S, 0.51 * S, 0.37 * S], outline=lc, width=max(2, S // 200))
    if glasses:
        gc = tuple(rim) + (255,)
        dd.ellipse([0.595 * S, 0.275 * S, 0.663 * S, 0.325 * S], outline=gc, width=max(2, S // 150))
        dd.line([(0.595 * S, 0.297 * S), (0.495 * S, 0.31 * S)], fill=gc, width=max(2, S // 220))
    # rim light along the face edge
    edge = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
    xs = np.linspace(0, 1, S, dtype=np.float32)[None, :]
    ea = (np.asarray(edge, np.float32) * np.clip((xs - 0.5) * 3, 0, 1)).astype(np.uint8)
    rl = Image.new("RGBA", (S, S), tuple(rim) + (0,))
    rl.putalpha(Image.fromarray(ea).filter(ImageFilter.GaussianBlur(1)))
    body.alpha_composite(rl)
    out.alpha_composite(body, (int(S * 0.02), int(S * 0.02)))
    out = out.resize((W2 // ss, W2 // ss), Image.LANCZOS)
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    _sc[key] = out
    return out


def put_rgba(img, spr, x, y, alpha=1.0, anchor="mb"):
    put(img, spr, x, y, alpha, anchor)


# ---------------------------------------------------------------- photographs (supplied by the producer)
_ph = {}


def _print_sprite(path, max_h, max_scale=2.0, border=14):
    key = (path, max_h)
    if key not in _ph:
        im = Image.open(path).convert("RGB")
        s = min(max_h / im.height, max_scale)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        w, h = im.width + 2 * border, im.height + 2 * border
        pad = 40
        out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("L", out.size, 0)
        ImageDraw.Draw(sh).rectangle([pad + 10, pad + 16, pad + w + 10, pad + h + 16], fill=150)
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        shadow = Image.new("RGBA", out.size, (0, 0, 0, 0))
        shadow.putalpha(sh)
        out.alpha_composite(shadow)
        card = Image.new("RGBA", (w, h), (236, 228, 210, 255))
        card.paste(im, (border, border))
        out.alpha_composite(card, (pad, pad))
        _ph[key] = out
    return _ph[key]


def photo_moment(img, path, t, t0, t1, cx=W / 2, cy=H / 2 - 30, max_h=640, caption=None, dim=0.62):
    """Hold a framed print over the scene between t0 and t1 (with fades); returns visibility 0..1."""
    if t < t0 - 0.01 or t > t1 + 0.01:
        return img, 0.0
    a = sm(seg(t, t0, t0 + 0.9)) * (1 - sm(seg(t, t1 - 0.8, t1)))
    if a <= 0:
        return img, 0.0
    img = Image.blend(img, Image.new("RGB", (W, H), (8, 8, 7)), dim * a)
    spr = _print_sprite(path, max_h)
    sc = 1.0 + 0.035 * seg(t, t0, t1)
    put(img, spr, cx, cy + 16 * (1 - eo(seg(t, t0, t0 + 1.2))), a, "mm", sc)
    if caption:
        text(img, caption, "sans_m", 22, cx, cy + spr.height * sc / 2 + 6, CREAM, a, track=260)
    return img, a
