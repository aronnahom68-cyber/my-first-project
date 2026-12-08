"""'Apple-style' Claude launch film: black stage, glowing type, 3D logo, real product UI (chat, Artifacts, Claude Code, mobile)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import *
from engine import _vig, _blur
from scenes import tokens

# ---------------------------------------------------------------- palette (Claude dark UI)
BG = (38, 38, 36)
SIDE = (31, 30, 28)
PANEL = (48, 47, 45)
BORD = (72, 71, 67)
TXT = (236, 235, 230)
MUT = (150, 148, 140)
ORG = (217, 119, 87)
INK = (20, 20, 19)


def kf(t, pts):
    """smooth keyframes [(t,val),...]"""
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * sstep((t - t0) / (t1 - t0))
    return pts[-1][1]


# ---------------------------------------------------------------- clean post
def post_clean(img, t, dur, seed, fin=0.3, fout=0.3, bloom_k=0.75, flash=0.0, ca=1, expo=1.3):
    rng = np.random.default_rng(seed)
    img = bloom(img, bloom_k)
    if flash > 0:
        img = img + flash
    img = 1.0 - np.exp(-img * expo)
    if ca:
        img = np.stack([np.roll(img[..., 0], ca, 1), img[..., 1], np.roll(img[..., 2], -ca, 1)], -1)
    img = img * (_vig ** 0.55)
    img = img + rng.standard_normal((H, W, 1), dtype=np.float32) * 0.007
    f = min(sstep(t / fin) if fin > 0 else 1.0, sstep((dur - t) / fout) if fout > 0 else 1.0)
    return u8(np.clip(img, 0, 1) * f)


# ---------------------------------------------------------------- text helpers
def palette_grad(u):
    cols = [ORANGE * 1.15, np.array([1.0, 0.86, 0.76], np.float32), BLUE * 1.25, np.array([0.8, 0.6, 0.95], np.float32) * 0.9, ORANGE * 1.15]
    xs = [0, 0.25, 0.5, 0.75, 1.0]
    return np.stack([np.interp(u, xs, [c[k] for c in cols]) for k in range(3)], -1).astype(np.float32)


def glow_text(s, size, cy, t, reveal=1.0, cx=W / 2, weight="Bold", anchor="m", glow=1.0):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    f = font("disp", weight, size)
    w = f.getlength(s)
    x0 = cx - w / 2 if anchor == "m" else cx
    d.text((x0, cy - size * 0.62), s, font=f, fill=255)
    m = np.asarray(im, np.float32) / 255
    xs = np.arange(W, dtype=np.float32)[None, :]
    edge = x0 - 60 + reveal * (w + 160)
    m = m * np.clip((edge - xs) / 90, 0, 1)
    u = ((xs - x0) / max(w, 1) * 0.9 + t * 0.22) % 1.0
    grad = palette_grad(u[0])[None]                     # (1,W,3)
    col = m[..., None] * grad
    core = m[..., None] * (0.55 + 0.45 * grad) * 0.95
    g = Image.fromarray(u8(col))
    g1 = np.asarray(g.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
    g2 = np.asarray(g.filter(ImageFilter.GaussianBlur(22)), np.float32) / 255
    return core + (g1 * 1.5 + g2 * 1.9) * glow


def soft_text(s, size, cy, a, cx=W / 2, weight="Medium", color=CREAM, kind="disp", tracking=0.0, blur=True, anchor="m"):
    if a <= 0.003:
        return 0
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(kind, weight, size)
    text_tracked(d, cx, cy - size * 0.62, s, f, col255(color, a), tracking, anchor)
    if blur and a < 0.995:
        im = im.filter(ImageFilter.GaussianBlur((1 - a) * 7))
    return from_layer(im)


def words_fade(words, size, cy, t, t0, gap=0.5, dur=0.8, cx=W / 2, weight="Medium", color=CREAM, spacing=26):
    """words appear one after the other (Apple 'Personal. Private. Powerful.')"""
    f = font("disp", weight, size)
    tw = [f.getlength(w) for w in words]
    total = sum(tw) + spacing * (len(words) - 1)
    x = cx - total / 2
    out = np.zeros((H, W, 3), np.float32)
    for i, w in enumerate(words):
        a = eo3((t - t0 - i * gap) / dur)
        if a > 0.003:
            out += soft_text(w, size, cy, a, cx=x + tw[i] / 2, weight=weight, color=color)
        x += tw[i] + spacing
    return out


def caption(s, a, y=632, size=38):
    if a <= 0.003:
        return None, None
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    dark = 1 - 0.65 * a * np.clip((yy - 0.62) / 0.38, 0, 1)
    return soft_text(s, size, y, a, weight="Medium"), dark


# ---------------------------------------------------------------- 3D Claude spark (faceted metal)
def build_mesh():
    faces = []
    k = len(RAY_LEN)
    for i in range(k):
        a = i * 2 * math.pi / k + 0.18 * math.sin(i * 1.7)
        Lr = RAY_LEN[i]
        ca, sa = math.cos(a), math.sin(a)

        def G(u, v, z):
            return np.array([u * ca - v * sa, u * sa + v * ca, z], np.float32)
        wb = 0.085
        ws = 0.092 * (Lr ** 0.4)
        for zs in (-1, 1):
            BL, BR = G(0.05, -wb, 0), G(0.05, wb, 0)
            SL, SR = G(0.55 * Lr, -ws, 0), G(0.55 * Lr, ws, 0)
            T = G(Lr, 0, 0)
            RB = G(0.03, 0, 0.115 * zs)
            RM = G(0.55 * Lr, 0, 0.078 * zs)
            RT = G(0.86 * Lr, 0, 0.022 * zs)
            faces += [(np.array([BL, SL, RM, RB]), i), (np.array([BR, RB, RM, SR]), i),
                      (np.array([SL, RT, RM]), i), (np.array([SR, RM, RT]), i),
                      (np.array([SL, T, RT]), i), (np.array([SR, RT, T]), i)]
    for zs in (-1, 1):
        hub = np.array([[0.045 * math.cos(j * math.pi / 6), 0.045 * math.sin(j * math.pi / 6), 0.115 * zs] for j in range(12)], np.float32)
        faces.append((hub, 99))
    return faces


MESH = build_mesh()


def norm(v):
    return v / (np.linalg.norm(v) + 1e-9)


def render_logo(yaw, pitch, scale, cx, cy, key_phase, roll=0.0, ss=2, base=(217, 119, 87), shine=1.0):
    im = Image.new("RGB", (W * ss, H * ss), (0, 0, 0))
    d = ImageDraw.Draw(im)
    R = 175.0 * scale
    c0 = np.array(base, np.float32) / 255
    Lkey = norm(np.array([math.cos(key_phase) * 0.9, -0.55, -0.7], np.float32))
    Lfill = norm(np.array([-math.cos(key_phase * 0.7 + 1) * 0.8, 0.7, -0.5], np.float32))
    V = np.array([0, 0, -1], np.float32)
    items = []
    for verts, rid in MESH:
        v = rot_z(rot_x(rot_y(verts * R, yaw), pitch), roll)
        ctr = v.mean(0)
        n = np.cross(v[1] - v[0], v[2] - v[0])
        n = norm(n)
        # outward = away from the ray's local centre (approx by face-vs-object centre along z/xy)
        if np.dot(n, ctr - np.array([0, 0, 0], np.float32)) < 0 and rid == 99:
            n = -n
        items.append((ctr[2], v, n, ctr, rid))
    # outward fix per ray: use mesh-ray centre
    items.sort(key=lambda x: -x[0])
    for _, v, n, ctr, rid in items:
        view = np.array([0, 0, -1100.0 - 0], np.float32) - ctr
        # outward orientation: faces on the camera side of ray centre
        if rid != 99:
            pass
        if np.dot(n, view) < 0:
            n = -n
        # keep only faces facing camera after orientation test against local ray centre
        # (flip handled: we draw painter-sorted, so back faces are overdrawn anyway)
        px, py, s, z = project(v, cx, cy, f=1100, cam=1100)
        diff1 = max(0.0, float(np.dot(n, Lkey)))
        diff2 = max(0.0, float(np.dot(n, Lfill)))
        H1 = norm(Lkey + V)
        spec = max(0.0, float(np.dot(n, H1))) ** 38
        H2 = norm(Lfill + V)
        spec2 = max(0.0, float(np.dot(n, H2))) ** 30
        rim = (1 - abs(float(n[2]))) ** 2
        col = c0 * (0.04 + 0.92 * diff1 ** 1.15) * 0.95 + np.array([0.5, 0.65, 1.0], np.float32) * 0.07 * diff2 \
            + np.array([1.0, 0.82, 0.66], np.float32) * spec * 0.85 * shine + np.array([0.6, 0.75, 1.0], np.float32) * spec2 * 0.22 * shine \
            + np.array([1.0, 0.55, 0.35], np.float32) * rim * 0.06
        col = np.clip(col, 0, 1)
        pts = [(float(x) * ss, float(y) * ss) for x, y in zip(px, py)]
        edge = tuple(int(min(255, c * 255 * 1.35 + 14)) for c in col)
        d.polygon(pts, fill=tuple(int(c * 255) for c in col), outline=edge)
    im = im.resize((W, H), Image.LANCZOS)
    return from_layer(im)


# ---------------------------------------------------------------- UI building blocks
def wrap(text, fnt, width):
    out, cur = [], ""
    for w in text.split(" "):
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def layout(blocks, S, width):
    """-> items (kind,text,x,y,font,color,hasrect), total height  (logical units * S)"""
    sc = lambda v: int(round(v * S))
    fs = font("serif", "", sc(17))
    fh = font("inter", "SemiBold", sc(19))
    fm = font("mono", "Regular", sc(13.5))
    items, y = [], 0.0
    for kind, text in blocks:
        if kind == "h":
            y += 10
            items.append(("t", text, 0, y, fh, TXT))
            y += 34
        elif kind == "p":
            for ln in wrap(text, fs, sc(width)):
                items.append(("t", ln, 0, y, fs, TXT))
                y += 27
            y += 8
        elif kind == "b":
            first = True
            for ln in wrap(text, fs, sc(width - 22)):
                if first:
                    items.append(("t", "•", sc(2), y, fs, ORG))
                    first = False
                items.append(("t", ln, sc(22), y, fs, TXT))
                y += 27
            y += 4
        elif kind == "code":
            y += 4
            for ln in text:
                items.append(("c", ln, 0, y, fm, TXT))
                y += 22
            y += 12
    return items, y


def draw_stream(d, items, x, y, S, n):
    """draw first n characters of items at (x,y) px"""
    sc = lambda v: int(round(v * S))
    used = 0
    for kind, text, ox, oy, fnt, colr in items:
        if used >= n:
            break
        vis = text[:max(0, n - used)]
        used += len(text)
        yy = y + sc(oy)
        if kind == "c":
            wmax = max(fnt.getlength(t_) for t_ in [text]) + sc(24)
            d.rectangle([x - sc(8), yy - sc(3), x + sc(8) + 560 * S / 1.0 * 0 + int(fnt.getlength(text)) + sc(16), yy + sc(19)], fill=(24, 24, 23))
            xx = x + ox
            for s_, c_ in tokens(vis):
                d.text((xx, yy), s_, font=fnt, fill=col255(c_))
                xx += fnt.getlength("M") * len(s_)
        else:
            d.text((x + ox, yy), vis, font=fnt, fill=colr)


def spark_icon(d, cx, cy, r, col=ORG, rot=0.0):
    draw_spark(d, cx, cy, r, rot, None, col=col, core=col)


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def input_box(d, S, x, y, w, h, text, caret, send_on, placeholder="Reply to Claude…", chips=False):
    sc = lambda v: int(round(v * S))
    rrect(d, [x, y, x + w, y + h], sc(22), fill=PANEL, outline=BORD, width=max(1, sc(1)))
    f = font("inter", "Regular", sc(16))
    if text:
        lines = wrap(text, f, w - sc(48))
        for i, ln in enumerate(lines[-3:]):
            d.text((x + sc(22), y + sc(20) + i * sc(25)), ln, font=f, fill=TXT)
        if caret:
            last = lines[-1] if lines else ""
            cx_ = x + sc(22) + f.getlength(last) + sc(2)
            cy_ = y + sc(20) + (min(len(lines), 3) - 1) * sc(25)
            d.rectangle([cx_, cy_ + sc(1), cx_ + sc(2), cy_ + sc(21)], fill=ORG)
    else:
        d.text((x + sc(22), y + sc(20)), placeholder, font=f, fill=MUT)
        if caret:
            d.rectangle([x + sc(22), y + sc(21), x + sc(24), y + sc(41)], fill=ORG)
    by = y + h - sc(44)
    d.text((x + sc(20), by + sc(4)), "+", font=font("inter", "Light", sc(26)), fill=MUT)
    cx_ = x + w - sc(30)
    cy_ = y + h - sc(30)
    r_ = sc(17)
    d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], fill=ORG if send_on else (92, 61, 52))
    d.line([(cx_, cy_ + sc(7)), (cx_, cy_ - sc(7))], fill=INK if send_on else (140, 112, 100), width=sc(2))
    d.line([(cx_ - sc(6), cy_ - sc(1)), (cx_, cy_ - sc(7)), (cx_ + sc(6), cy_ - sc(1))], fill=INK if send_on else (140, 112, 100), width=sc(2))


WIN_W, WIN_H = 1100, 660


def chrome(d, S, dark=True):
    sc = lambda v: int(round(v * S))
    for k, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse([sc(18 + k * 20) - sc(6), sc(18) - sc(6), sc(18 + k * 20) + sc(6), sc(18) + sc(6)], fill=c)


def draw_chat(t, S, script, sidebar=True):
    sc = lambda v: int(round(v * S))
    im = Image.new("RGBA", (sc(WIN_W), sc(WIN_H)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, sc(WIN_W) - 1, sc(WIN_H) - 1], sc(16), fill=BG, outline=BORD, width=max(1, sc(1.5)))
    mx0 = sc(200) if sidebar else sc(40)
    mw = sc(WIN_W) - mx0 - sc(40)
    cxm = mx0 + mw // 2
    prompt = script["prompt"]
    t_type0, cps_t, t_send = script["t_type0"], script["cps_type"], script["t_send"]
    t_resp0, cps_r = script["t_resp0"], script["cps_resp"]
    mv = eio(seg(t, t_send, t_send + 0.6))
    # ----- messages
    if t >= t_send:
        fb = font("inter", "Regular", sc(16))
        ulines = wrap(prompt, fb, sc(430))
        bh = len(ulines) * sc(25) + sc(26)
        bw = max(fb.getlength(l_) for l_ in ulines) + sc(40)
        ap = eo3(seg(t, t_send + 0.25, t_send + 0.7))
        bx1 = mx0 + mw - sc(20)
        by0 = sc(70) + int((1 - ap) * sc(20))
        if ap > 0.02:
            rrect(d, [bx1 - bw, by0, bx1, by0 + bh], sc(18), fill=tuple(int(c * ap + BG[i] * (1 - ap)) for i, c in enumerate(PANEL)))
            for i, ln in enumerate(ulines):
                d.text((bx1 - bw + sc(20), by0 + sc(14) + i * sc(25)), ln, font=fb, fill=tuple(int(c * ap + BG[i] * (1 - ap)) for i, c in enumerate(TXT)))
        ry = by0 + bh + sc(40)
        rx = mx0 + sc(60)
        items, th = layout(script["blocks"], S, (mw - sc(80)) / S)
        n = int(max(0, t - t_resp0) * cps_r)
        # spark (thinking / done)
        spin = t * 2.2 if t < t_resp0 + 99 else 0
        if t > t_send + 0.5:
            pa = eo3(seg(t, t_send + 0.5, t_send + 0.9))
            spark_icon(d, mx0 + sc(30), ry + sc(13), sc(11) * pa, ORG, spin * (1 if n < sum(len(i_[1]) for i_ in items) else 0))
        total_h = sc(th)
        limit = sc(WIN_H) - sc(215)
        shown = 0
        if t >= t_resp0:
            # height of revealed content to drive scroll
            used = 0
            for kind, text, ox, oy, fnt, colr in items:
                if used >= n:
                    break
                shown = max(shown, oy + sc(30))
                used += len(text)
        off = max(0, ry + shown - limit)
        draw_stream(d, items, rx, ry - off, S, n)
    else:
        # empty state
        gy = sc(250)
        spark_icon(d, cxm - sc(190), gy + sc(22), sc(19), ORG, t * 0.4)
        f = font("serif", "", sc(38))
        s_ = "How can I help you today?"
        a = eo3(seg(t, 0.1, 0.8))
        d.text((cxm - sc(160), gy), s_, font=f, fill=tuple(int(c * a) for c in TXT))
    # ----- covers
    d.rectangle([sc(1), sc(1), sc(WIN_W) - sc(2), sc(46)], fill=BG)
    ib_h = int(lerp(sc(112), sc(92), mv))
    ib_w = sc(640) if t < t_send + 0.6 else int(lerp(sc(640), sc(640), 1))
    ib_x = cxm - ib_w // 2
    y_c = sc(300)
    y_b = sc(WIN_H) - sc(30) - ib_h
    ib_y = int(lerp(y_c, y_b, mv))
    # bottom cover gradient
    if mv > 0:
        for k in range(24):
            yy = y_b - sc(60) + k * sc(60) / 24 * 0 + 0
        d.rectangle([mx0 - sc(20), y_b - sc(26), sc(WIN_W) - sc(2), sc(WIN_H) - sc(2)], fill=BG)
    # typed text
    if t < t_send:
        k = int(clamp((t - t_type0) * cps_t, 0, len(prompt)))
        txt = prompt[:k] if t >= t_type0 else ""
        caret = int(t * 2.2) % 2 == 0
        input_box(d, S, ib_x, ib_y, ib_w, ib_h, txt, caret, k >= len(prompt))
        # suggestion chips under input in empty state
        if t < t_send:
            cf = font("inter", "Regular", sc(14))
            x = ib_x + sc(60)
            for lab in ("Write", "Learn", "Code", "Life stuff"):
                w_ = cf.getlength(lab) + sc(32)
                rrect(d, [x, ib_y + ib_h + sc(24), x + w_, ib_y + ib_h + sc(24) + sc(36)], sc(18), outline=BORD, width=max(1, sc(1)))
                d.text((x + sc(16), ib_y + ib_h + sc(33)), lab, font=cf, fill=MUT)
                x += w_ + sc(10)
    else:
        input_box(d, S, ib_x, ib_y, ib_w, ib_h, "", False, False)
    # sidebar
    if sidebar:
        d.rectangle([sc(1), sc(1), sc(200), sc(WIN_H) - sc(2)], fill=SIDE)
        d.line([(sc(200), sc(1)), (sc(200), sc(WIN_H) - sc(2))], fill=(52, 51, 48), width=max(1, sc(1)))
        d.text((sc(22), sc(56)), "Claude", font=font("serif", "", sc(25)), fill=TXT)
        rrect(d, [sc(16), sc(104), sc(184), sc(142)], sc(10), fill=(52, 40, 36))
        d.text((sc(34), sc(114)), "+  New chat", font=font("inter", "Medium", sc(14)), fill=ORG)
        yy = sc(168)
        for lab in ("Chats", "Projects", "Artifacts"):
            d.text((sc(28), yy), lab, font=font("inter", "Regular", sc(14)), fill=(190, 188, 180))
            yy += sc(30)
        d.text((sc(28), yy + sc(18)), "Recents", font=font("inter", "Medium", sc(12)), fill=MUT)
        yy += sc(48)
        for lab in ("Bakery launch plan", "Quarterly report summary", "Refactor checkout flow", "Birthday speech ideas", "Spanish vocabulary quiz"):
            d.text((sc(28), yy), lab, font=font("inter", "Regular", sc(13)), fill=MUT)
            yy += sc(28)
    chrome(d, S)
    return im


# ---- artifacts
def draw_artifacts(t, S):
    sc = lambda v: int(round(v * S))
    im = Image.new("RGBA", (sc(WIN_W), sc(WIN_H)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, sc(WIN_W) - 1, sc(WIN_H) - 1], sc(16), fill=BG, outline=BORD, width=max(1, sc(1.5)))
    # left chat column
    fb = font("inter", "Regular", sc(15))
    pr = "Build me a dashboard for my coffee shop's sales."
    ap = eo3(seg(t, 0.1, 0.6))
    ul = wrap(pr, fb, sc(250))
    bw = max(fb.getlength(x) for x in ul) + sc(36)
    bx1 = sc(380)
    by0 = sc(72)
    bh = len(ul) * sc(23) + sc(24)
    if ap > 0.02:
        rrect(d, [bx1 - bw, by0, bx1, by0 + bh], sc(16), fill=tuple(int(c * ap + BG[i] * (1 - ap)) for i, c in enumerate(PANEL)))
        for i, ln in enumerate(ul):
            d.text((bx1 - bw + sc(18), by0 + sc(12) + i * sc(23)), ln, font=fb, fill=tuple(int(c * ap) for c in TXT))
    items, th = layout([("p", "I've built an interactive dashboard with revenue, orders and your best sellers. Everything updates live.")], S, 320 / 1.0)
    n = int(max(0, t - 0.9) * 90)
    spark_icon(d, sc(28), by0 + bh + sc(38), sc(10) * eo3(seg(t, 0.7, 1.0)), ORG, t * 2 if n < 100 else 0)
    draw_stream(d, items, sc(52), by0 + bh + sc(26), S, n)
    # artifact card
    ca = eo3(seg(t, 2.0, 2.6))
    if ca > 0.02:
        y0 = sc(330) + int((1 - ca) * sc(16))
        rrect(d, [sc(26), y0, sc(380), y0 + sc(78)], sc(14), fill=tuple(int(c * ca + BG[i] * (1 - ca)) for i, c in enumerate(PANEL)), outline=tuple(int(c * ca + BG[i] * (1 - ca)) for i, c in enumerate(BORD)), width=max(1, sc(1)))
        rrect(d, [sc(40), y0 + sc(14), sc(90), y0 + sc(64)], sc(8), fill=(250, 249, 245))
        for k in range(4):
            d.rectangle([sc(48 + k * 10), y0 + sc(52) - sc(8 + k * 7), sc(54 + k * 10), y0 + sc(54)], fill=ORG)
        d.text((sc(104), y0 + sc(18)), "Coffee shop dashboard", font=font("inter", "SemiBold", sc(15)), fill=tuple(int(c * ca) for c in TXT))
        d.text((sc(104), y0 + sc(42)), "Interactive artifact · Click to open", font=font("inter", "Regular", sc(12.5)), fill=tuple(int(c * ca) for c in MUT))
    # right pane slides in
    p = eo5(seg(t, 1.1, 2.0))
    px0 = sc(420) + int((1 - p) * sc(420))
    LB = (250, 249, 245)
    DK = (31, 30, 29)
    GR = (130, 128, 120)
    rrect(d, [px0, sc(24), sc(WIN_W) - sc(24), sc(WIN_H) - sc(24)], sc(14), fill=LB, outline=(226, 224, 216), width=max(1, sc(1)))
    fx = px0 + sc(22)
    d.text((fx, sc(44)), "Coffee shop dashboard", font=font("inter", "SemiBold", sc(17)), fill=DK)
    for k, lab in enumerate(("Preview", "Code")):
        x = sc(WIN_W) - sc(24) - sc(160) + k * sc(80)
        d.text((x, sc(48)), lab, font=font("inter", "Medium", sc(13)), fill=ORG if k == 0 else GR)
    d.line([(sc(WIN_W) - sc(184), sc(70)), (sc(WIN_W) - sc(126), sc(70))], fill=ORG, width=sc(2))
    d.line([(px0 + sc(1), sc(74)), (sc(WIN_W) - sc(25), sc(74))], fill=(228, 226, 218), width=max(1, sc(1)))
    pw = sc(WIN_W) - sc(24) - px0 - sc(44)
    gw = (pw - sc(24)) // 3
    kp = [("Revenue", 12480, "${:,}"), ("Orders", 1284, "{:,}"), ("Avg. rating", 4.8, "{:.1f} ★")]
    for k, (lab, val, fmt) in enumerate(kp):
        a = eo3(seg(t, 2.1 + k * 0.18, 2.9 + k * 0.18))
        if a < 0.02:
            continue
        x0 = fx + k * (gw + sc(12))
        y0 = sc(96) + int((1 - a) * sc(14))
        rrect(d, [x0, y0, x0 + gw, y0 + sc(88)], sc(12), fill=(255, 255, 255), outline=(232, 230, 222), width=max(1, sc(1)))
        d.text((x0 + sc(16), y0 + sc(14)), lab, font=font("inter", "Regular", sc(12.5)), fill=GR)
        v = val * eio(seg(t, 2.3 + k * 0.18, 3.8 + k * 0.18))
        d.text((x0 + sc(16), y0 + sc(36)), fmt.format(int(v) if isinstance(val, int) else round(v, 1)), font=font("disp", "Bold", sc(27)), fill=DK)
    # line chart
    cx0, cy0, cx1, cy1 = fx, sc(214), fx + int(pw * 0.62), sc(WIN_H) - sc(56)
    rrect(d, [cx0, cy0, cx1, cy1], sc(12), fill=(255, 255, 255), outline=(232, 230, 222), width=max(1, sc(1)))
    d.text((cx0 + sc(16), cy0 + sc(12)), "Revenue this week", font=font("inter", "Medium", sc(13)), fill=DK)
    ys = [0.30, 0.42, 0.38, 0.55, 0.50, 0.72, 0.66, 0.9]
    pr_ = eio(seg(t, 2.6, 4.6))
    pts = []
    for i in range(80):
        u = i / 79
        if u > pr_:
            break
        fidx = u * (len(ys) - 1)
        a_, b_ = int(fidx), min(len(ys) - 1, int(fidx) + 1)
        v = ys[a_] + (ys[b_] - ys[a_]) * sstep(fidx - a_)
        pts.append((cx0 + sc(24) + u * (cx1 - cx0 - sc(48)), cy1 - sc(30) - v * (cy1 - cy0 - sc(90))))
    for k in range(4):
        yy = cy1 - sc(30) - k * (cy1 - cy0 - sc(90)) / 3
        d.line([(cx0 + sc(20), yy), (cx1 - sc(20), yy)], fill=(238, 236, 228), width=max(1, sc(1)))
    if len(pts) > 1:
        d.polygon(pts + [(pts[-1][0], cy1 - sc(30)), (pts[0][0], cy1 - sc(30))], fill=(251, 232, 222))
        d.line(pts, fill=ORG, width=sc(3), joint="curve")
        hx, hy = pts[-1]
        d.ellipse([hx - sc(6), hy - sc(6), hx + sc(6), hy + sc(6)], fill=ORG, outline=(255, 255, 255), width=sc(2))
    # bars
    bx0, bx1 = cx1 + sc(12), fx + pw
    rrect(d, [bx0, cy0, bx1, cy1], sc(12), fill=(255, 255, 255), outline=(232, 230, 222), width=max(1, sc(1)))
    d.text((bx0 + sc(14), cy0 + sc(12)), "Best sellers", font=font("inter", "Medium", sc(13)), fill=DK)
    for k, (lab, v) in enumerate((("Latte", .92), ("Cappuccino", .74), ("Cold brew", .6), ("Mocha", .38))):
        yy = cy0 + sc(52) + k * sc(52)
        d.text((bx0 + sc(14), yy), lab, font=font("inter", "Regular", sc(12)), fill=GR)
        wfull = bx1 - bx0 - sc(28)
        rrect(d, [bx0 + sc(14), yy + sc(20), bx0 + sc(14) + wfull, yy + sc(30)], sc(5), fill=(240, 238, 230))
        ww = int(wfull * v * eo5(seg(t, 3.0 + k * 0.2, 4.2 + k * 0.2)))
        if ww > sc(8):
            rrect(d, [bx0 + sc(14), yy + sc(20), bx0 + sc(14) + ww, yy + sc(30)], sc(5), fill=ORG)
    chrome(d, S)
    return im


# ---- claude code terminal
TERM = [
    (0.20, "", None, 0),
    (0.70, "> fix the failing checkout tests", TXT, 30),
    (2.00, "● I'll start by running the tests to see what's failing.", TXT, 70),
    (2.60, "● Bash(npm test)", (160, 200, 235), 60),
    (2.95, "  └ FAIL  checkout.test.ts  (3 failed)", (226, 110, 105), 80),
    (3.35, "● Read(src/checkout.ts)", (160, 200, 235), 60),
    (3.75, "● Update(src/checkout.ts)", (160, 200, 235), 60),
    (4.10, "    - const total = items.reduce((s, i) => s + i.price, 0)", (240, 150, 145), 120),
    (4.35, "    + const total = items.reduce((s, i) => s + i.price * i.qty, 0)", (150, 215, 160), 120),
    (4.85, "● Bash(npm test)", (160, 200, 235), 60),
    (5.15, "  └ ✓ 42 passed", (150, 215, 160), 60),
    (5.50, "● Fixed. The total ignored item quantity. All tests pass.", TXT, 80),
]


def draw_terminal(t, S):
    sc = lambda v: int(round(v * S))
    im = Image.new("RGBA", (sc(WIN_W), sc(WIN_H)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, sc(WIN_W) - 1, sc(WIN_H) - 1], sc(16), fill=(22, 22, 21), outline=(64, 63, 60), width=max(1, sc(1.5)))
    chrome(d, S)
    d.text((sc(WIN_W / 2) - sc(70), sc(10)), "claude — ~/coffee-shop", font=font("mono", "Regular", sc(12)), fill=MUT)
    f = font("mono", "Regular", sc(15.5))
    lh = sc(27)
    x0, y0 = sc(44), sc(70)
    # banner
    ba = eo3(seg(t, 0.15, 0.6))
    if ba > 0.02:
        col = tuple(int(c * ba) for c in ORG)
        rrect(d, [x0, y0, x0 + sc(470), y0 + sc(86)], sc(10), outline=col, width=max(1, sc(1.5)))
        spark_icon(d, x0 + sc(34), y0 + sc(30), sc(13), col, t * 0.5)
        d.text((x0 + sc(62), y0 + sc(14)), "Welcome to Claude Code", font=font("mono", "Bold", sc(16)), fill=tuple(int(c * ba) for c in TXT))
        d.text((x0 + sc(24), y0 + sc(52)), "Ask, build, and fix — right in your terminal.", font=font("mono", "Regular", sc(12.5)), fill=tuple(int(c * ba) for c in MUT))
    y = y0 + sc(116)
    max_y = sc(WIN_H) - sc(60)
    rows = []
    for (ts, text, colr, cps) in TERM[1:]:
        if t < ts:
            break
        n = int((t - ts) * cps)
        rows.append((text[:n], text, colr))
    # scroll if needed
    total = len(rows) * lh + (sc(14) if len(rows) else 0)
    off = max(0, y + total - max_y)
    yy = y - off
    for vis, full, colr in rows:
        if yy > sc(54):
            tint = None
            if full.strip().startswith("- ") or full.strip().startswith("+ "):
                tint = (62, 28, 28) if full.strip().startswith("-") else (26, 56, 34)
                d.rectangle([x0 - sc(10), yy - sc(3), sc(WIN_W) - sc(44), yy + lh - sc(5)], fill=tint)
            if full.startswith(">"):
                d.text((x0, yy), ">", font=f, fill=ORG)
                d.text((x0 + f.getlength("> "), yy), vis[2:], font=f, fill=colr)
            elif full.startswith("●"):
                d.text((x0, yy), "●", font=f, fill=ORG if "Bash" not in full and "Read" not in full and "Update" not in full else (110, 160, 210))
                d.text((x0 + f.getlength("● "), yy), vis[2:], font=f, fill=colr)
            else:
                d.text((x0, yy), vis, font=f, fill=colr)
        yy += lh
    # cursor
    if int(t * 2.4) % 2 == 0 and rows:
        lastv = rows[-1][0]
        d.rectangle([x0 + f.getlength(lastv) + sc(4), yy - lh + sc(2), x0 + f.getlength(lastv) + sc(14), yy - sc(6)], fill=ORG)
    return im


# ---- phone
PH_W, PH_H = 390, 800


def draw_phone(t, S):
    sc = lambda v: int(round(v * S))
    pad = 14
    im = Image.new("RGBA", (sc(PH_W + 2 * pad), sc(PH_H + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, sc(PH_W + 2 * pad) - 1, sc(PH_H + 2 * pad) - 1], sc(64), fill=(18, 17, 16), outline=(176, 128, 104), width=max(2, sc(3)))
    ox, oy = sc(pad), sc(pad)
    rrect(d, [ox, oy, ox + sc(PH_W), oy + sc(PH_H)], sc(50), fill=BG)
    d.rounded_rectangle([ox + sc(PH_W / 2 - 52), oy + sc(14), ox + sc(PH_W / 2 + 52), oy + sc(44)], sc(15), fill=(0, 0, 0))
    d.text((ox + sc(34), oy + sc(18)), "9:41", font=font("inter", "SemiBold", sc(15)), fill=TXT)
    d.text((ox + sc(PH_W - 84), oy + sc(18)), "●●● ▮", font=font("inter", "Medium", sc(11)), fill=TXT)
    # header
    d.text((ox + sc(24), oy + sc(66)), "≡", font=font("inter", "Regular", sc(24)), fill=TXT)
    d.text((ox + sc(PH_W / 2 - 38), oy + sc(66)), "Claude", font=font("serif", "", sc(22)), fill=TXT)
    # chat
    fb = font("inter", "Regular", sc(15))
    pr = "Help me write a toast for my sister's wedding."
    ap = eo3(seg(t, 0.3, 0.9))
    ul = wrap(pr, fb, sc(230))
    bw = max(fb.getlength(x) for x in ul) + sc(32)
    bh = len(ul) * sc(23) + sc(22)
    bx1 = ox + sc(PH_W - 24)
    by0 = oy + sc(130) + int((1 - ap) * sc(16))
    if ap > 0.02:
        rrect(d, [bx1 - bw, by0, bx1, by0 + bh], sc(18), fill=tuple(int(c * ap + BG[i] * (1 - ap)) for i, c in enumerate(PANEL)))
        for i, ln in enumerate(ul):
            d.text((bx1 - bw + sc(16), by0 + sc(11) + i * sc(23)), ln, font=fb, fill=tuple(int(c * ap) for c in TXT))
    blocks = [("p", "Of course. Here's a toast with warmth and a little humor:"),
              ("p", "“To my sister, who taught me to laugh at the worst moments and to stay for the best ones. Today I get to watch her find someone who does both."),
              ("p", "To Maya and Daniel — may every year be louder, kinder and funnier than the last. Cheers!”")]
    items, th = layout(blocks, S, 320)
    n = int(max(0, t - 1.3) * 80)
    spark_icon(d, ox + sc(34), by0 + bh + sc(38), sc(10) * eo3(seg(t, 1.0, 1.3)), ORG, t * 2 if n < 40 else 0)
    draw_stream(d, items, ox + sc(24), by0 + bh + sc(62), S, n)
    # input
    iy = oy + sc(PH_H - 120)
    rrect(d, [ox + sc(16), iy, ox + sc(PH_W - 16), iy + sc(88)], sc(26), fill=PANEL, outline=BORD, width=max(1, sc(1)))
    d.text((ox + sc(38), iy + sc(18)), "Reply to Claude…", font=font("inter", "Regular", sc(15)), fill=MUT)
    d.ellipse([ox + sc(PH_W - 62), iy + sc(40), ox + sc(PH_W - 28), iy + sc(74)], fill=(92, 61, 52))
    return im


# ---------------------------------------------------------------- screen placement
def place(img, focus, zoom, yaw=0.0, pitch=0.0, roll=0.0, center=(W / 2, H / 2), S=2.0, f=1500.0, cam=1500.0, z=0.0):
    sw, sh = img.size
    k = zoom / S
    src = [(0, 0), (sw, 0), (sw, sh), (0, sh)]
    pts = np.array([[(x - focus[0] * S) * k, (y - focus[1] * S) * k, z] for x, y in src], np.float32)
    pts = rot_z(rot_x(rot_y(pts, yaw), pitch), roll)
    px, py, _, _ = project(pts, center[0], center[1], f, cam)
    co = persp_coeffs(list(zip(px.tolist(), py.tolist())), src)
    out = img.transform((W, H), Image.PERSPECTIVE, tuple(co), Image.BICUBIC)
    return np.asarray(out, np.float32) / 255.0


def over(base, rgba):
    a = rgba[..., 3:4]
    return base * (1 - a) + rgba[..., :3] * a


def float_shadow(base, rgba, off=(0, 28), blur=34, k=0.55):
    a = (rgba[..., 3] * 255).astype(np.uint8)
    im = Image.fromarray(a).filter(ImageFilter.GaussianBlur(blur))
    m = np.asarray(im, np.float32) / 255
    m = np.roll(np.roll(m, off[1], 0), off[0], 1)
    return base * (1 - k * m[..., None])


def screen_light(base, t):
    """soft warm glow behind products on black"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((x - W / 2) / 520) ** 2 + ((y - H / 2) / 300) ** 2))
    return base + g[..., None] * (ORANGE * 0.025 + BLUE * 0.012)


def ring_particles(rng, n=9000):
    band = rng.integers(0, 3, n)
    r = 300 + band * 70 + rng.normal(0, 14 + band * 10, n) + (rng.random(n) ** 4) * 120
    a = rng.random(n) * 2 * math.pi
    return r.astype(np.float32), a.astype(np.float32), rng.random(n).astype(np.float32)
