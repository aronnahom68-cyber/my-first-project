"""Core toolkit for the master commercial: native 1920x1080 (CW=1920), 3D logo from the real mark, kinetic type, camera quads, post."""
import os
os.environ.setdefault("CW", "1920")
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from engine import *
from engine import _blur, _vig

K = W / 1280.0
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = "#262624"
BLACK = np.array([0.012, 0.011, 0.01], np.float32)


def px(v):
    return int(round(v * K))


def kf(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * sstep((t - t0) / (t1 - t0))
    return pts[-1][1]


def blk():
    return np.zeros((H, W, 3), np.float32)


# ------------------------------------------------------------ fonts
_T1 = "/usr/share/fonts/X11/Type1/%s.pfb"
_ff = {}


def F(kind, size):
    size = max(6, int(round(size)))
    key = (kind, size)
    if key not in _ff:
        if kind == "black":
            _ff[key] = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", size)
        elif kind == "bold":
            _ff[key] = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", size)
        elif kind == "med":
            _ff[key] = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf", size)
        elif kind == "reg":
            _ff[key] = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", size)
        elif kind == "serif":
            _ff[key] = ImageFont.truetype(_T1 % "c0648bt_", size)
        elif kind == "serif_b":
            _ff[key] = ImageFont.truetype(_T1 % "c0632bt_", size)
        elif kind == "serif_i":
            _ff[key] = ImageFont.truetype(_T1 % "c0649bt_", size)
        elif kind == "serif_bi":
            _ff[key] = ImageFont.truetype(_T1 % "c0633bt_", size)
        else:
            _ff[key] = ImageFont.truetype("/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf", size)
    return _ff[key]


# ------------------------------------------------------------ post
def bloom3(a, k=1.0, thr=0.22):
    src = np.clip((a - thr) * 1.25, 0, 1.0)
    b = _blur(src, 6, 3.2) * 0.5 + _blur(src, 12, 4.5) * 0.5 + _blur(src, 24, 5.5) * 0.6
    return a + b * k


def post3(img, t, dur, seed, fin=0.0, fout=0.0, expo=1.35, bk=0.8, flash=None, shake=0.0, ca=1.2, glitch=0.0, grain=0.010, vig=0.55, cream=False):
    rng = np.random.default_rng(seed)
    if shake > 0.3:
        img = np.roll(img, (int(rng.normal(0, shake * K)), int(rng.normal(0, shake * K))), (0, 1))
    img = bloom3(img, bk) if bk > 0 else img
    if flash is not None:
        img = img + flash
    if cream:
        img = np.clip(img, 0, 1)
    else:
        img = 1.0 - np.exp(-img * expo)
        img = np.clip(img - 0.01, 0, 1)
    c = ca * K + glitch * 14 * K
    s = int(round(c))
    if s:
        img = np.stack([np.roll(img[..., 0], s, 1), img[..., 1], np.roll(img[..., 2], -s, 1)], -1)
    if glitch > 0.03:
        for _ in range(int(5 + 18 * glitch)):
            y0 = int(rng.integers(0, H - 8))
            hh = int(rng.integers(4, 50 * glitch * K + 8))
            img[y0:y0 + hh] = np.roll(img[y0:y0 + hh], int(rng.normal(0, 90 * glitch * K)), 1)
    if not cream:
        img = img * (_vig ** vig)
    img = img + rng.standard_normal((H, W, 1), dtype=np.float32) * grain
    f = 1.0
    if fin > 0:
        f = min(f, sstep(t / fin))
    if fout > 0:
        f = min(f, sstep((dur - t) / fout))
    return u8(np.clip(img, 0, 1) * f)


# ------------------------------------------------------------ real-logo 3D (from claude.com icon)
class Logo:
    def __init__(self):
        a = Image.open(os.path.join(HERE, "assets", "claude_icon.png")).convert("RGBA").split()[3]
        a = a.resize((768, 768), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.4))
        m = np.asarray(a, np.float32) / 255
        m = np.clip((m - 0.5) * 7 + 0.5, 0, 1)
        self.m = m
        ys, xs = np.nonzero(m > 0.5)
        self.cx, self.cy = xs.mean(), ys.mean()
        self.U = 392.0                                   # px per unit (icon radius ~ 1)
        yy, xx = np.mgrid[0:768, 0:768].astype(np.float32)
        self.X = (xx - self.cx) / self.U
        self.Y = (yy - self.cy) / self.U
        self.R0 = np.hypot(self.X, self.Y)
        self.T0 = np.arctan2(self.Y, self.X)
        tb = ((self.T0 + math.pi) / (2 * math.pi) * 360).astype(np.int32) % 360
        prof = np.zeros(360, np.float32)
        np.maximum.at(prof, tb[m > 0.5], self.R0[m > 0.5])
        for _ in range(3):
            prof = np.maximum(prof, np.maximum(np.roll(prof, 1), np.roll(prof, -1)) * 0.995)
        self.prof = prof
        self.tb = tb
        # height field: puffy plate
        hb = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
        inner = np.clip((hb - 0.5) / 0.5, 0, 1)
        self.D = 0.13
        z = self.D * (0.30 + 0.70 * np.sqrt(inner)) * (m > 0.5)
        gy, gx = np.gradient(z)
        gx, gy = gx * self.U, gy * self.U
        self.z = z
        nz = np.ones_like(z)
        nrm = np.sqrt(gx ** 2 + gy ** 2 + nz ** 2)
        nx, ny, nzz = -gx / nrm, -gy / nrm, nz / nrm
        ins = (m > 0.5)
        sel = ins & (((np.arange(768)[:, None] % 2) == 0) & ((np.arange(768)[None, :] % 2) == 0))
        ii = np.nonzero(sel)
        P_front = np.stack([self.X[ii], self.Y[ii], z[ii]], -1)
        N_front = np.stack([nx[ii], ny[ii], nzz[ii]], -1)
        N_front = N_front + np.stack([P_front[:, 0] * 0.55, P_front[:, 1] * 0.55, np.zeros(len(P_front), np.float32)], -1)
        N_front = N_front / np.linalg.norm(N_front, axis=1, keepdims=True)
        P_back = P_front * np.array([1, 1, -1], np.float32)
        N_back = N_front * np.array([1, 1, -1], np.float32)
        # side walls from boundary pixels
        er = np.asarray(Image.fromarray((ins * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)), np.uint8) > 0
        bd = ins & ~er
        bi = np.nonzero(bd)
        bx, by_ = self.X[bi], self.Y[bi]
        gmx = np.gradient(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32), axis=1)
        gmy = np.gradient(np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32), axis=0)
        wx, wy = -gmx[bi], -gmy[bi]
        wn = np.sqrt(wx ** 2 + wy ** 2) + 1e-6
        wx, wy = wx / wn, wy / wn
        zf = z[bi]
        pw, nw = [], []
        for k in range(10):
            zz = zf * (-1 + 2 * k / 9)
            pw.append(np.stack([bx, by_, zz], -1))
            nw.append(np.stack([wx, wy, np.zeros_like(wx)], -1))
        self.P = np.concatenate([P_front, P_back] + pw).astype(np.float32)
        self.N = np.concatenate([N_front, N_back] + nw).astype(np.float32)
        self.wall = np.zeros(len(self.P), bool)
        self.wall[len(P_front) * 2:] = True
        self.R = np.hypot(self.P[:, 0], self.P[:, 1])
        self.TH = np.arctan2(self.P[:, 1], self.P[:, 0])
        self.TB = ((self.TH + math.pi) / (2 * math.pi) * 360).astype(np.int32) % 360
        self.RM = self.prof[self.TB]
        self.SEC = ((self.TH + math.pi) / (2 * math.pi) * 12).astype(np.int32) % 12
        # random targets for particle morphs
        r = np.random.default_rng(4)
        ii2 = np.nonzero(ins)
        pick = r.integers(0, len(ii2[0]), 12000)
        self.pts2d = np.stack([self.X[ii2][pick], self.Y[ii2][pick]], -1).astype(np.float32)

    def render(self, yaw, pitch, roll, size, cx, cy, phase=0.0, grow=None, alpha=1.0, shine=1.0, glow_edge=0.45):
        """size = px per unit (icon radius). grow: 12 sector growth values (None = full)."""
        P, N = self.P, self.N
        if grow is not None:
            g = np.asarray(grow, np.float32)[self.SEC]
            keep = (self.R <= g * self.RM + 0.001) | (self.R < 0.14 * np.minimum(1, g.mean() * 3))
            front = self.R > (g * self.RM - 0.07)
        else:
            keep = np.ones(len(P), bool)
            front = np.zeros(len(P), bool)
        wallk = self.wall[keep]
        Pk, Nk = P[keep], N[keep]
        cyw, syw = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        cr, sr = math.cos(roll), math.sin(roll)
        Ry = np.array([[cyw, 0, syw], [0, 1, 0], [-syw, 0, cyw]], np.float32)
        Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], np.float32)
        Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]], np.float32)
        M = (Rz @ Rx @ Ry).astype(np.float32)
        Pv = Pk @ M.T
        Nv = Nk @ M.T
        # lights (view space, +z toward viewer, y down)
        def nrm(v):
            v = np.array(v, np.float32)
            return v / np.linalg.norm(v)
        L1 = nrm([-0.55 + 0.5 * math.cos(phase), -0.6, 0.62])
        L2 = nrm([0.75, 0.25 + 0.3 * math.sin(phase * 0.7), 0.45])
        V = np.array([0, 0, 1], np.float32)
        nv = Nv @ V
        d1 = np.clip((Nv @ L1 + 0.25) / 1.25, 0, 1)
        d2 = np.clip(Nv @ L2, 0, 1)
        H1 = nrm(L1 + V)
        s1 = np.clip(Nv @ H1, 0, 1) ** 70
        s1b = np.clip(Nv @ H1, 0, 1) ** 10
        H2 = nrm(L2 + V)
        s2 = np.clip(Nv @ H2, 0, 1) ** 40
        fres = (1 - np.clip(nv, 0, 1)) ** 3
        rx = 2 * nv * Nv[:, 0] - V[0]
        ry = 2 * nv * Nv[:, 1] - V[1]
        env = np.exp(-((rx - 0.25) ** 2 * 5 + (ry + 0.55) ** 2 * 9)) * 0.9 + np.exp(-((rx + 0.55) ** 2 * 8 + (ry - 0.35) ** 2 * 6)) * 0.35
        alb = ORANGE * np.array([1.0, 0.95, 0.9], np.float32)
        col = alb[None] * (0.05 + 0.85 * d1)[:, None] + np.array([0.45, 0.6, 1.0], np.float32)[None] * (0.07 * d2)[:, None] \
            + np.array([1.0, 0.86, 0.72], np.float32)[None] * (s1 * 1.1 * shine + s1b * 0.12)[:, None] \
            + np.array([0.6, 0.75, 1.0], np.float32)[None] * (s2 * 0.35 * shine)[:, None] \
            + (alb[None] * 0.55 + 0.25) * (env * 0.55 * shine)[:, None] + np.array([1.0, 0.5, 0.3], np.float32)[None] * (fres * 0.35)[:, None]
        if grow is not None and glow_edge > 0:
            e = front[keep].astype(np.float32)
            col = col + e[:, None] * np.array([1.0, 0.8, 0.6], np.float32)[None] * 0.9 * glow_edge
        # perspective
        cam = 5.0
        zc = cam - Pv[:, 2]
        sc = size * cam / zc
        sx = cx + Pv[:, 0] * sc
        sy = cy + Pv[:, 1] * sc
        vis = (nv > -0.02) | wallk
        order = np.argsort(Pv[:, 2])
        order = order[vis[order]]
        sx, sy, col, sc = sx[order], sy[order], col[order], sc[order]
        xi = np.clip(sx.astype(np.int32), 0, W - 3)
        yi = np.clip(sy.astype(np.int32), 0, H - 3)
        buf = np.zeros((H, W, 3), np.float32)
        cov = np.zeros((H, W), np.float32)
        ok = (sx > 1) & (sx < W - 3) & (sy > 1) & (sy < H - 3)
        xi, yi, col = xi[ok], yi[ok], col[ok]
        r2 = 2 if size < 330 * K else 3
        for dy in range(r2):
            for dx in range(r2):
                buf[yi + dy, xi + dx] = col
                cov[yi + dy, xi + dx] = 1.0
        # soften edges
        covb = np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9 * K)), np.float32) / 255
        bufb = np.stack([np.asarray(Image.fromarray(u8(np.clip(buf[..., k], 0, 1.5) / 1.5)).filter(ImageFilter.GaussianBlur(1.0 * K)), np.float32) / 255 * 1.5 for k in range(3)], -1)
        return bufb * covb[..., None] * alpha

    def flat(self, size_px, grow=None, color=(217, 119, 87)):
        """crisp flat logo as float alpha mask (size_px x size_px)"""
        m = self.m
        if grow is not None:
            g = np.asarray(grow, np.float32)[((self.T0 + math.pi) / (2 * math.pi) * 12).astype(np.int32) % 12]
            rm = self.prof[self.tb]
            m = m * np.clip((g * rm - self.R0) * 30 + 0.5, 0, 1)
            m = np.maximum(m * 0, m)
        im = Image.fromarray((m * 255).astype(np.uint8)).resize((size_px, size_px), Image.LANCZOS)
        return np.asarray(im, np.float32) / 255


LOGO = None


def logo():
    global LOGO
    if LOGO is None:
        LOGO = Logo()
    return LOGO


# ------------------------------------------------------------ kinetic type
_gl = {}


def glyph(ch, kind, size):
    key = (ch, kind, size)
    if key not in _gl:
        f = F(kind, size)
        pad = int(size * 0.35)
        bb = f.getbbox(ch)
        w = int(f.getlength(ch)) + 2 * pad
        im = Image.new("L", (w, int(size * 1.7) + 2 * pad), 0)
        ImageDraw.Draw(im).text((pad, pad), ch, font=f, fill=255)
        _gl[key] = (im, pad, f.getlength(ch))
    return _gl[key]


def run_width(s, kind, size, tracking=0):
    f = F(kind, size)
    return sum(f.getlength(c) for c in s) + tracking * (len(s) - 1)


def slam(s, kind, size, cx, cy, t, t0, color=CREAM, stagger=0.045, dur=0.32, s0=2.6, tracking=0, anchor="m", colors=None, blur=1.0, rise=0.0):
    """letters slam in from large scale w/ blur. returns HDR layer. cy = vertical centre of caps."""
    size = px(size)
    tracking = px(tracking)
    out = blk()
    w = run_width(s, kind, size, tracking)
    x = cx - w / 2 if anchor == "m" else cx
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    minp = 1.0
    f = F(kind, size)
    for i, ch in enumerate(s):
        adv = f.getlength(ch)
        p = clamp((t - t0 - i * stagger) / dur)
        if ch != " " and p > 0:
            minp = min(minp, p)
            sc = 1 + (s0 - 1) * (1 - eo5(p)) ** 1.2
            im, pad, _ = glyph(ch, kind, size)
            if abs(sc - 1) > 0.01:
                im = im.resize((max(2, int(im.width * sc)), max(2, int(im.height * sc))), Image.BICUBIC)
            gx = x + adv / 2 - im.width / 2
            gy = cy - im.height / (1.7 * 2 / 1.7) / 2 - 0.0
            gy = cy - (size * 0.35 + size * 0.72) * sc + pad * 0 + rise * (1 - eo5(p)) - (size * 0.0)
            gy = cy - im.height / 2 + size * 0.0 + rise * (1 - eo5(p))
            c = colors[i] if colors else color
            a = clamp(p * 3.0)
            col = tuple(int(clamp(v * a) * 255) for v in c)
            canvas.paste(Image.new("RGB", im.size, col), (int(gx), int(gy)), im)
        x += adv + tracking
    if minp < 0.98 and blur > 0:
        canvas = canvas.filter(ImageFilter.GaussianBlur((1 - minp) * 7 * K * blur))
    return from_layer(canvas)


def static_text(s, kind, size, cx, cy, color=CREAM, tracking=0, alpha=1.0, anchor="m", blur=0.0):
    size = px(size)
    tracking = px(tracking)
    f = F(kind, size)
    w = run_width(s, kind, size, tracking)
    x = cx - w / 2 if anchor == "m" else (cx - w if anchor == "r" else cx)
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    col = tuple(int(clamp(v * alpha) * 255) for v in color)
    for ch in s:
        d.text((x, cy - size * 0.72), ch, font=f, fill=col)
        x += f.getlength(ch) + tracking
    if blur > 0.3:
        im = im.filter(ImageFilter.GaussianBlur(blur * K))
    return from_layer(im)


def hwarp(arr, amp, freq=0.012, phase=0.0, vamp=0.0):
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    sh = (amp * np.sin(ys * freq + phase) + amp * 0.5 * np.sin(ys * freq * 2.7 - phase * 1.3)).astype(np.int32)
    xi = np.clip(xs + sh, 0, W - 1)
    return arr[ys, xi]


def ring(img_layer_draw, cx, cy, r, col, a, w=3):
    img_layer_draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col255(col, a), width=max(1, int(w * K)))


def shock(t, t0, cx, cy, col=ORANGE, speed=1900, life=0.9, rings=3, w=4):
    q = t - t0
    if q < 0 or q > life:
        return None
    L, d = new_layer()
    for k in range(rings):
        r = q * speed * K * (1 - k * 0.18) + 8
        a = (1 - q / life) * (0.95 - 0.25 * k)
        if a > 0:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col255(col if k else CREAM, a), width=max(1, int((w - k) * K)))
    return from_layer(L)


def streak(t, t0, cy, color=CREAM, length=1.0, life=0.9, thick=2.0):
    q = t - t0
    if q < 0 or q > life:
        return None
    yy = np.arange(H, dtype=np.float32)[:, None]
    xs = np.arange(W, dtype=np.float32)[None, :]
    ln = W * length * (0.2 + 0.8 * eo3(q / 0.25))
    a = (1 - q / life) ** 1.5
    band = np.exp(-((yy - cy) / (thick * K)) ** 2) * np.exp(-np.abs((xs - W / 2) / ln) ** 1.6)
    return band[..., None] * np.asarray(color, np.float32) * a * 1.6


def glow(cx, cy, rx, ry, col, k):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    return g[..., None] * np.asarray(col, np.float32) * k


# ------------------------------------------------------------ camera quads
def cam_basis(yaw, pitch):
    return yaw, pitch


def world_to_cam(P, cpos, cyaw, cpitch):
    Q = P - np.asarray(cpos, np.float32)
    Q = rot_y(Q, -cyaw)
    Q = rot_x(Q, -cpitch)
    return Q


def blur_rgba(arr, r):
    r = float(r)
    if r < 0.8:
        return arr
    im = Image.fromarray(u8(arr)).convert("RGBA") if arr.shape[2] == 4 else Image.fromarray(u8(arr))
    sw, sh_ = max(8, im.width // 4), max(8, im.height // 4)
    sm = im.resize((sw, sh_), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4)).resize(im.size, Image.BICUBIC)
    return np.asarray(sm, np.float32) / 255


def quad3(img, center, width, yaw, pitch, roll, cam, f=1500.0, dof=None):
    """place PIL RGBA img as a plane in 3D, return (rgba float array, depth) or (None,None)"""
    sw, sh = img.size
    w = width
    h = width * sh / sw
    c = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], np.float32)
    Pw = rot_z(rot_x(rot_y(c, yaw), pitch), roll) + np.asarray(center, np.float32)
    Q = world_to_cam(Pw, cam[0], cam[1], cam[2])
    if Q[:, 2].min() < 30:
        return None, None
    fx = f * K
    X = W / 2 + fx * Q[:, 0] / Q[:, 2]
    Y = H / 2 + fx * Q[:, 1] / Q[:, 2]
    if X.max() < -200 or X.min() > W + 200 or Y.max() < -200 or Y.min() > H + 200:
        return None, None
    try:
        co = persp_coeffs(list(zip(X.tolist(), Y.tolist())), [(0, 0), (sw, 0), (sw, sh), (0, sh)])
    except Exception:
        return None, None
    out = img.transform((W, H), Image.PERSPECTIVE, tuple(co), Image.BICUBIC)
    arr = np.asarray(out, np.float32) / 255
    zc = Q[:, 2].mean()
    if dof is not None:
        r = abs(zc - dof[0]) * dof[1]
        arr = blur_rgba(arr, r)
    return arr, zc


def over(base, rgba, gain=1.0):
    a = rgba[..., 3:4]
    return base * (1 - a) + rgba[..., :3] * a * gain


def ui_scale(width_world, zc, f=1500.0, logical_w=1100.0, lo=0.7, hi=2.6):
    projw = f * K * width_world / max(zc, 30)
    return float(clamp(projw / logical_w * 1.05, lo, hi))
