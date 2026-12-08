import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from f3core import *
from f3ui import *
import apple

SC = [7.0, 7.0, 9.0, 11.0, 10.0, 8.0, 8.0]       # scene durations (30 fps), 60 s total
ST = [sum(SC[:i]) for i in range(len(SC))]
TOTAL = sum(SC)
CX, CY = W / 2, H / 2


def pcol(n, seed=0):
    r = np.random.default_rng(seed)
    u = r.random(n)
    return np.where((u < 0.62)[:, None], ORANGE * 1.15, np.where((u < 0.9)[:, None], CREAM, BLUE * 1.1)).astype(np.float32)


# =========================================================== 1  HOOK
class S1:
    dur = SC[0]

    def __init__(s):
        s.M = 6500
        s.i = np.arange(s.M, dtype=np.float32)
        s.col = pcol(s.M, 1)
        s.acc = blk()
        s.rng = np.random.default_rng(2)
        s.tp = None

    def tunnel(s, t, acc):
        M = s.M
        n = 1 + int((M - 1) * sstep(seg(t, 0.8, 3.1)) ** 2.2)
        idx = s.i[:n]
        msym = 1 + int(5 * sstep(seg(t, 1.3, 2.7)))
        c = np.arange(n) % msym
        j = idx // msym
        T = t * 1.5
        sv = T - j * 0.0125
        a = 0.7 * T
        x = np.cos(sv) + 0.5 * np.cos(7 * sv + a)
        y = np.sin(sv) - 0.5 * np.sin(7 * sv + a)
        rad = 0.03 + 0.97 * eo3(seg(t, 0.35, 2.4))
        c3 = sstep(seg(t, 2.7, 3.5))
        fz = idx / M
        taper = 1 - 0.93 * (fz ** 1.4) * c3
        ang = c * (2 * math.pi / msym) + 0.2 * T
        ca, sa = np.cos(ang), np.sin(ang)
        Rw = 430.0
        X = Rw * rad * taper * (x * ca - y * sa)
        Y = Rw * rad * taper * (x * sa + y * ca)
        Z = 1800.0 * fz * c3
        cam = -1400 + 3170 * ei3(seg(t, 3.0, 3.99))
        Zr = Z - cam
        ok = Zr > 25
        f = 900 * K
        sx = CX + f * X[ok] / Zr[ok]
        sy = CY + f * Y[ok] / Zr[ok]
        amp = 3.0 * np.clip(520 / Zr[ok], 0.25, 3.0)
        if n < 60:
            amp = amp * 6
        splat(acc, sx, sy, s.col[:n][ok], amp)

    def frame(s, i):
        t = i / FPS
        acc = s.acc
        acc *= 0.80
        img = blk()
        fl = None
        if t < 4.0:
            if t > 0.35:
                s.tunnel(t, acc)
            img += acc
            img += glow(CX, CY, 70 * K, 70 * K, ORANGE * 1.3, 0.35 * sstep(seg(t, 0.35, 0.9)) * (1 - sstep(seg(t, 1.2, 2.2))))
            if t > 3.0:
                img += glow(CX, CY, 260 * K, 260 * K, ORANGE, 0.25 * ei3(seg(t, 3.0, 3.98)))
        else:
            acc *= 0.6
            img += acc * 0.6
        shake = 0.0
        # impact + text
        words = [(4.0, "WHAT IF", 190), (4.5, "YOU COULD", 190)]
        if t >= 4.0:
            q = t - 4.0
            img += glow(CX, CY, 700 * K, 420 * K, ORANGE, 0.10 + 0.05 * math.sin(t * 5))
            fl = np.array([1.0, 0.88, 0.75], np.float32) * (0.9 * math.exp(-q * 9))
            shake = 14 * math.exp(-q * 6)
            for t0 in (4.0, 4.5, 5.0, 5.4):
                sh = shock(t, t0, CX, CY, speed=2600 if t0 == 4.0 else 1700, life=0.8)
                if sh is not None:
                    img += sh * 0.8
                stk = streak(t, t0, CY, length=1.0, thick=3.0)
                if stk is not None:
                    img += stk
                if t0 > 4.0 and 0 <= t - t0 < 0.25:
                    shake = max(shake, 8 * (1 - (t - t0) / 0.25))
        tl = blk()
        if 4.0 <= t < 4.5:
            tl = slam("WHAT IF", "black", 200, CX, CY, t, 4.0, stagger=0.03)
        elif 4.5 <= t < 5.0:
            tl = slam("YOU COULD", "black", 190, CX, CY, t, 4.5, stagger=0.03)
        elif t >= 5.0:
            wd = run_width("DO", "black", px(250))
            wm_ = run_width("MORE?", "serif_bi", px(270))
            gap = px(50)
            x0_ = CX - (wd + gap + wm_) / 2
            tl = slam("DO", "black", 250, x0_, CY, t, 5.0, stagger=0.05, anchor="l")
            tl += slam("MORE?", "serif_bi", 270, x0_ + wd + gap, CY + 10 * K, t, 5.4, color=ORANGE * 1.1, stagger=0.06, dur=0.4, s0=3.0, anchor="l")
        if t >= 6.2:
            q = seg(t, 6.2, 7.0)
            tl = hwarp(tl, 70 * K * q ** 1.3, 0.011, t * 12) * (1 - sstep(seg(t, 6.45, 7.0)))
            if s.tp is None:
                lum = tl.max(-1)
                ys, xs = np.nonzero(lum > 0.25)
                if len(xs) > 10:
                    k = s.rng.integers(0, len(xs), 8000)
                    s.tp = (xs[k].astype(np.float32), ys[k].astype(np.float32), s.rng.random(8000).astype(np.float32), s.rng.random((8000, 1)) < 0.6)
            if s.tp is not None:
                x0, y0, dl, cm = s.tp
                u = eio(np.clip((t - 6.15 - dl * 0.4) / 0.85, 0, 1))
                ang = u * 2.2 * (dl - 0.5)
                dx, dy = x0 - CX, y0 - CY
                px_ = CX + (dx * np.cos(ang) - dy * np.sin(ang)) * (1 - u)
                py_ = CY + (dx * np.sin(ang) + dy * np.cos(ang)) * (1 - u)
                col = np.where(cm, ORANGE * 1.2, CREAM).astype(np.float32)
                lay = blk()
                splat(lay, px_, py_, col, 1.3 * (1 - 0.5 * u))
                img += lay
            img += glow(CX, CY, 80 * K, 80 * K, np.array([1, .85, .7], np.float32), 2.0 * sstep(seg(t, 6.6, 7.0)))
        img += tl
        return img, dict(shake=shake, flash=fl, fin=0.0, fout=0.0, glitch=0.5 * math.exp(-(t - 4.0) * 9) if t >= 4.0 else 0.0, bk=0.9)


# =========================================================== 2  REVEAL
class S2:
    dur = SC[1]

    def __init__(s):
        L = logo()
        r = np.random.default_rng(5)
        s.N = 9000
        pick = r.integers(0, len(L.pts2d), s.N)
        s.tg = L.pts2d[pick]
        s.dir = r.normal(0, 1, (s.N, 2)).astype(np.float32)
        s.dir /= np.linalg.norm(s.dir, axis=1, keepdims=True) + 1e-6
        s.spd = (500 + r.random(s.N) * 1500).astype(np.float32)
        s.dl = r.random(s.N).astype(np.float32)
        s.col = pcol(s.N, 7)
        s.acc = blk()
        s.dust = np.stack([r.random(360) * W, r.random(360) * H, r.random(360)], -1).astype(np.float32)

    def frame(s, i):
        t = i / FPS
        L = logo()
        acc = s.acc
        acc *= 0.78
        # logo placement
        pl = eio(seg(t, 3.2, 4.2))
        size = lerp(330, 235, pl) * K
        cy = lerp(0.50, 0.37, pl) * H
        # particles: burst, then converge to logo shape
        tau = t
        burst = s.dir * (s.spd * (1 - np.exp(-4 * tau)) / 4)[:, None] * K
        conv = np.clip((t - 0.45 - s.dl * 0.9) / 1.25, 0, 1)
        e = eio(conv)[:, None]
        tgt = s.tg * size + np.array([CX, cy], np.float32)
        ang = (1 - e[:, 0]) * e[:, 0] * 4 * (s.dl - 0.5) * 2
        bx = CX + burst[:, 0]
        by = CY + burst[:, 1]
        px_ = bx * (1 - e[:, 0]) + tgt[:, 0] * e[:, 0] + np.sin(ang) * 80 * K
        py_ = by * (1 - e[:, 0]) + tgt[:, 1] * e[:, 0] + np.cos(ang) * 80 * K
        pa = (1 - sstep(seg(t, 1.5, 2.3))) * 1.4
        if pa > 0.01:
            splat(acc, px_, py_, s.col, pa)
        img = acc.copy()
        img += glow(CX, cy, 520 * K, 420 * K, ORANGE, 0.05 + 0.05 * sstep(seg(t, 1.2, 2.8)))
        # dust parallax
        dl = blk()
        d_ = s.dust
        splat(dl, (d_[:, 0] + t * 14 * d_[:, 2]) % W, (d_[:, 1] - t * 20 * d_[:, 2]) % H, CREAM, 0.10 + 0.4 * d_[:, 2] * (0.5 + 0.5 * np.sin(t * 2 + d_[:, 0])))
        img += dl
        # 3D logo
        grow = [back(seg(t, 1.0 + k * 0.06, 1.9 + k * 0.06), 1.4) for k in range(12)]
        yaw = 2.3 * math.pi * (1 - eo5(seg(t, 0.9, 3.8))) + 0.25 * math.sin(t * 0.8) * sstep(seg(t, 3.5, 4.5))
        pitch = 0.12 + 0.08 * math.sin(t * 0.6)
        la = sstep(seg(t, 1.15, 1.9))
        exitk = ei3(seg(t, 6.15, 7.0))
        if la > 0.01:
            full = seg(t, 2.9, 3.0) >= 1
            g = None if t > 3.3 else grow
            img += L.render(yaw, pitch, 0, size * (1 + 9 * exitk), CX + 0 * exitk, cy + (CY - cy) * exitk, phase=t * 0.9, grow=g, alpha=la * (1 - 0.0 * exitk), shine=1.0 + 0.3 * pulse(t - 3.0, 1.0, 5) * (t > 3))
        shake = 0.0
        # settle impact @ 2.8 (global 9.8)
        sh = shock(t, 2.8, CX, cy, speed=1500, life=1.1)
        if sh is not None:
            img += sh * 0.9
        if t > 2.8:
            shake = 10 * math.exp(-(t - 2.8) * 7)
        stk = streak(t, 2.8, cy, length=1.0, thick=3.0)
        if stk is not None:
            img += stk
        # wordmark with light sweep
        wm = seg(t, 3.5, 5.4)
        if wm > 0:
            word = "CLAUDE"
            size_w = 150
            trk = lerp(70, 16, eo5(wm))
            tw = run_width(word, "serif_b", px(size_w), px(trk))
            sweep = lerp(-0.1, 1.15, eo3(seg(t, 3.5, 4.9))) * W
            x = CX - tw / 2
            lay = Image.new("RGB", (W, H), (0, 0, 0))
            dd = ImageDraw.Draw(lay)
            f = F("serif_b", px(size_w))
            for ch in word:
                adv = f.getlength(ch)
                cxl = x + adv / 2
                a = clamp((sweep - cxl) / (160 * K))
                if a > 0:
                    dd.text((x, 0.79 * H - px(size_w) * 0.72 + (1 - eo3(a)) * 28 * K), ch, font=f, fill=col255(CREAM, a))
                x += adv + px(trk)
            img += from_layer(lay.filter(ImageFilter.GaussianBlur(max(0, (1 - wm) * 5) * K))) if wm < 0.4 else from_layer(lay)
            band = np.exp(-((np.arange(W, dtype=np.float32)[None, :] - sweep) / (22 * K)) ** 2) * np.exp(-((np.arange(H, dtype=np.float32)[:, None] - 0.77 * H) / (70 * K)) ** 2)
            img += band[..., None] * np.array([1.0, 0.8, 0.62], np.float32) * 1.4 * (sweep < W * 1.1) * (sweep > 0)
        img += static_text("BY ANTHROPIC", "med", 22, CX, 0.905 * H, ORANGE * 1.1, tracking=11, alpha=eo3(seg(t, 5.2, 6.0)) * (1 - exitk))
        # punch into next scene
        fl = np.array([1.0, 0.5, 0.25], np.float32) * (1.6 * sstep(seg(t, 6.6, 7.0)))
        wmfade = 1 - sstep(seg(t, 6.0, 6.4))
        if wm > 0:
            img = img  # wordmark fades by exit overlay below
        return img * (1.0), dict(shake=shake, flash=fl if t > 6.6 else None, bk=0.9)


# =========================================================== 3  THINKING
Q_TEXT = "Group this week's customer feedback into themes and tell me what to prioritize."
HUBS = ["Pricing", "Onboarding", "Performance", "Integrations"]
STEPS = ["Read 128 messages in #feedback", "Read 46 support threads and survey replies", "Write the digest, what-to-watch first"]


class S3:
    dur = SC[2]

    def __init__(s):
        r = np.random.default_rng(9)
        hubs = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], np.float32) * 330
        pts = [np.zeros(3, np.float32)]
        s.hub_idx = []
        s.node_hub = [-1]
        for h in range(4):
            s.hub_idx.append(len(pts))
            pts.append(hubs[h])
            s.node_hub.append(h)
        for h in range(4):
            for _ in range(13):
                v = r.normal(0, 1, 3)
                v = v / np.linalg.norm(v) * (110 + r.random() * 120)
                pts.append(hubs[h] + v.astype(np.float32))
                s.node_hub.append(h)
        s.P = np.array(pts, np.float32)
        s.node_hub = np.array(s.node_hub)
        E = []
        for k, hi in enumerate(s.hub_idx):
            E.append((0, hi))
            for n in np.nonzero(s.node_hub == k)[0]:
                if n != hi:
                    E.append((hi, n))
        for a in range(4):
            for b in range(a + 1, 4):
                E.append((s.hub_idx[a], s.hub_idx[b]))
        for _ in range(26):
            h = r.integers(0, 4)
            ns = np.nonzero(s.node_hub == h)[0]
            a, b = r.choice(ns, 2, replace=False)
            E.append((int(a), int(b)))
        s.E = E
        s.ph = r.random(len(E))
        s.hc = [ORANGE * 1.15, CREAM, BLUE * 1.2, np.array([0.62, 0.8, 0.45], np.float32)]
        s.dust = np.stack([r.normal(0, 700, 300), r.normal(0, 450, 300), r.normal(0, 700, 300)], -1).astype(np.float32)

    def frame(s, i):
        t = i / FPS
        img = blk()
        # reveal from orange flash (previous punch)
        fl = np.array([1.0, 0.5, 0.25], np.float32) * (1.4 * math.exp(-t * 7))
        # grid floor
        gl, gd = new_layer()
        for k in range(-14, 15):
            z0, z1 = 300, 4200
            for (a, b) in (((k * 260, 380, z0), (k * 260, 380, z1)),):
                pass
        yaw = 0.35 * t - 0.5 + 0.0
        pitch = 0.22 + 0.06 * math.sin(t * 0.5)
        dist = kf(t, [(0, 2600), (2.4, 2300), (5.0, 1700), (9.0, 1250)])
        g = back(seg(t, 2.7, 4.5), 1.1)
        gx0, gy0 = CX + 80 * K * (1 - sstep(seg(t, 0, 3))), CY
        P = s.P * g
        Pr = rot_x(rot_y(P, yaw), pitch)
        Z = Pr[:, 2] + dist
        f = 1150 * K
        sx = gx0 + f * Pr[:, 0] / Z
        sy = gy0 + f * Pr[:, 1] / Z
        sc_ = f / Z
        # dust
        dr = rot_x(rot_y(s.dust, yaw * 0.6), pitch)
        dz = dr[:, 2] + dist + 600
        dl = blk()
        okd = dz > 60
        splat(dl, (CX + f * dr[okd, 0] / dz[okd]), (CY + f * dr[okd, 1] / dz[okd]), CREAM, np.clip(300 / dz[okd], 0.05, 0.9) * 0.6)
        img += dl
        # edges
        el, ed = new_layer()
        vis_e = seg(t, 3.2, 5.0)
        for k, (a, b) in enumerate(s.E):
            if Z[a] < 80 or Z[b] < 80:
                continue
            al = 0.18 + 0.4 * clamp(1 - (Z[a] + Z[b]) / 2 / (dist * 2.0))
            hc = s.hc[max(0, s.node_hub[b])] if s.node_hub[b] >= 0 else ORANGE
            ed.line([(sx[a], sy[a]), (sx[b], sy[b])], fill=col255(hc, al * vis_e), width=max(1, int(1.6 * K)))
        img += from_layer(el)
        # flowing info particles
        fp = blk()
        for k, (a, b) in enumerate(s.E):
            if Z[a] < 80 or Z[b] < 80:
                continue
            for q in range(2):
                u = (t * 0.55 + s.ph[k] + q * 0.5) % 1.0
                xx = sx[a] + (sx[b] - sx[a]) * u
                yy = sy[a] + (sy[b] - sy[a]) * u
                hc = s.hc[max(0, s.node_hub[b])] if s.node_hub[b] >= 0 else ORANGE
                splat(fp, np.array([xx]), np.array([yy]), hc, 1.4 * vis_e)
        img += fp
        # nodes
        nl, nd = new_layer()
        for n in np.argsort(-Z):
            if Z[n] < 80:
                continue
            h = s.node_hub[n]
            hc = s.hc[h] if h >= 0 else ORANGE
            r_ = (7 if n in s.hub_idx else (11 if n == 0 else 4.2)) * sc_[n] * 0.9 * K * 1.15
            r_ = max(1.5 * K, r_)
            nd.ellipse([sx[n] - r_, sy[n] - r_, sx[n] + r_, sy[n] + r_], fill=col255(hc, 0.95))
            if n in s.hub_idx or n == 0:
                nd.ellipse([sx[n] - r_ * 2, sy[n] - r_ * 2, sx[n] + r_ * 2, sy[n] + r_ * 2], outline=col255(hc, 0.55), width=max(1, int(2 * K)))
        img += from_layer(nl)
        # labels on hubs
        ll, ld = new_layer()
        la = sstep(seg(t, 4.4, 5.4))
        for h, hi in enumerate(s.hub_idx):
            if Z[hi] < 80 or la < 0.02:
                continue
            ld.text((sx[hi] + 16 * K, sy[hi] - 38 * K), HUBS[h].upper(), font=F("mono", px(15)), fill=col255(CREAM, la * 0.9))
        img += from_layer(ll)
        # prompt box phase
        if t < 3.0:
            ub, ud = new_layer()
            S_ = K * 1.35
            bw, bh = px(860), px(126)
            ap = eo3(seg(t, 0.15, 0.7))
            collapse = ei3(seg(t, 2.35, 2.9))
            sc_box = (1 - collapse) * (0.92 + 0.08 * ap)
            if sc_box > 0.02:
                tmp = Image.new("RGB", (bw + 20, bh + 20), (0, 0, 0))
                td = ImageDraw.Draw(tmp)
                n = int(clamp((t - 0.7) * 52, 0, len(Q_TEXT)))
                input_box(td, S_, 10, 10, bw, bh, Q_TEXT[:n] if t >= 0.7 else "", int(t * 2.4) % 2 == 0 and t < 2.3, n >= len(Q_TEXT))
                tmp = tmp.resize((max(2, int(tmp.width * sc_box)), max(2, int(tmp.height * sc_box))), Image.LANCZOS)
                ub.paste(tmp, (int(CX - tmp.width / 2), int(CY - tmp.height / 2)))
                img += from_layer(ub) * ap
            if t >= 2.3:
                img += glow(CX, CY, 120 * K, 120 * K, np.array([1, 0.8, 0.6], np.float32), 1.8 * sstep(seg(t, 2.6, 2.95)) * (1 - sstep(seg(t, 2.95, 3.4))))
        # steps
        sl, sd = new_layer()
        for k, st in enumerate(STEPS):
            a = eo3(seg(t, 3.6 + k * 0.7, 4.2 + k * 0.7))
            if a > 0.02:
                y = px(86) + k * px(46)
                done = t > 4.8 + k * 0.7
                sd.ellipse([px(52), y + px(2), px(52) + px(22), y + px(24)], outline=col255(ORANGE if not done else GREEN * 1.5, a), width=max(1, int(2 * K)),
                           fill=col255(GREEN * 1.2, a * 0.5) if done else None)
                sd.text((px(88), y), st, font=F("mono", px(17)), fill=col255(CREAM, a * 0.92))
        img += from_layer(sl)
        # digest card (organized result)
        dgp = eo5(seg(t, 6.2, 7.2))
        if dgp > 0.01:
            dl_, dd_ = new_layer()
            x0 = int(W - px(470) + (1 - dgp) * px(500))
            y0 = px(150)
            dd_.rounded_rectangle([x0, y0, x0 + px(420), y0 + px(520)], px(18), fill=(34, 33, 31), outline=col255(ORANGE, 0.8), width=max(1, int(2 * K)))
            dd_.text((x0 + px(28), y0 + px(24)), "Feedback digest", font=F("bold", px(26)), fill=col255(CREAM))
            dd_.text((x0 + px(28), y0 + px(62)), "What to watch first", font=F("reg", px(15)), fill=col255(GRAY))
            for h in range(4):
                a = eo3(seg(t, 6.6 + h * 0.35, 7.2 + h * 0.35))
                yy = y0 + px(112) + h * px(96)
                dd_.text((x0 + px(28), yy), HUBS[h], font=F("bold", px(20)), fill=col255(CREAM, a))
                rr = px(364)
                dd_.rounded_rectangle([x0 + px(28), yy + px(38), x0 + px(28) + rr, yy + px(50)], px(6), fill=col255(CREAM, 0.1 * a))
                dd_.rounded_rectangle([x0 + px(28), yy + px(38), x0 + px(28) + int(rr * [0.86, 0.64, 0.5, 0.32][h] * eo5(seg(t, 6.8 + h * 0.35, 7.6 + h * 0.35))), yy + px(50)], px(6), fill=col255(s.hc[h], a))
            img += from_layer(dl_) * 1.0
            for h in range(4):
                a = eo3(seg(t, 7.0 + h * 0.2, 7.8 + h * 0.2)) * 0.5
                if a > 0.02 and Z[s.hub_idx[h]] > 80:
                    ll2, l2 = new_layer()
                    l2.line([(sx[s.hub_idx[h]], sy[s.hub_idx[h]]), (x0, y0 + px(112) + h * px(96) + px(30))], fill=col255(s.hc[h], a), width=max(1, int(1.6 * K)))
                    img += from_layer(ll2)
        # headline
        dk = 1 - 0.55 * np.clip((np.linspace(0, 1, H, dtype=np.float32)[:, None, None] - 0.62) / 0.38, 0, 1) * sstep(seg(t, 3.0, 3.5))
        img = img * dk
        img += slam("THINK BEYOND", "black", 104, px(56), 0.80 * H, t, 3.0, stagger=0.035, anchor="l", dur=0.3) * 1.0
        img += slam("THE QUESTION.", "serif_bi", 118, px(56), 0.905 * H, t, 3.55, color=ORANGE * 1.15, stagger=0.04, anchor="l", dur=0.35)
        for t0 in (3.0, 3.55):
            sh = shock(t, t0, px(300), 0.85 * H, speed=1200, life=0.6, rings=2)
            if sh is not None:
                img += sh * 0.5
        return img, dict(flash=fl if t < 0.6 else None, shake=6 * math.exp(-(t - 3.0) * 8) if t > 3.0 else 0, bk=0.85)


# =========================================================== 4  CREATE
class S4:
    dur = SC[3]

    def __init__(s):
        s.stops = [  # center, yaw
            ((0, 0, 0), 0.0), ((1700, -140, 1250), -0.38), ((380, 260, 2550), 0.42), ((-1500, -120, 3550), 0.30)]
        s.fn = [ui_doc, ui_deck, apple.draw_artifacts, ui_site]
        s.lab = ["WRITE.", "PRESENT.", "ANALYZE.", "BUILD."]
        r = np.random.default_rng(12)
        s.dust = np.stack([r.uniform(-2500, 2500, 700), r.uniform(-1200, 1200, 700), r.uniform(-500, 4500, 700)], -1).astype(np.float32)
        s.prev = None
        s.arrive = [0.0, 4.0, 6.9, 9.5]
        s.hold_end = [3.4, 6.0, 8.6, 99]

    def stop_cam(s, k):
        c, yaw = s.stops[k]
        n = np.array([-math.sin(yaw), 0, -math.cos(yaw)], np.float32)
        return np.array(c, np.float32) + n * 1500, yaw

    def cam(s, t):
        # keyframed through the stops, with fast moves between
        mv = [(3.4, 4.2), (6.0, 6.8), (8.6, 9.4)]
        k = 0
        for j, (a, b) in enumerate(mv):
            if t >= a:
                k = j + 1
        if t < 0.0:
            k = 0
        if k >= 1 and t < mv[k - 1][1]:
            a, b = mv[k - 1]
            u = eio(seg(t, a, b))
            p0, y0 = s.stop_cam(k - 1)
            p1, y1 = s.stop_cam(k)
            pos = p0 + (p1 - p0) * u
            # arc out during move for parallax
            pos = pos + np.array([0, -220 * math.sin(u * math.pi), -300 * math.sin(u * math.pi)], np.float32)
            return pos, y0 + (y1 - y0) * u, 0.05 * math.sin(u * math.pi)
        p, y = s.stop_cam(k)
        return p, y, 0.0

    def frame(s, i):
        t = i / FPS
        img = blk()
        # intro push-in: start tight on doc
        pos, cyaw, cpitch = s.cam(t)
        push = 1 - eo5(seg(t, 0.0, 1.6))
        pos = pos + (pos - np.array(s.stops[0][0], np.float32)) * 0.0 + np.array([0, 0, 1]) * 0
        pos = pos + np.array([math.sin(cyaw) * 1, 0, math.cos(cyaw) * 1], np.float32) * 0
        # camera drift
        pos = pos + np.array([60 * math.sin(t * 0.7), 36 * math.cos(t * 0.5), 0], np.float32)
        if push > 0:
            pos = pos + np.array([0, 0, -1]) * 0 + (pos - np.array(s.stops[0][0], np.float32)) * (0.9 * push) * 0 + np.array([-math.sin(cyaw), 0, -math.cos(cyaw)], np.float32) * 1900 * push * 0.0
            pos = pos + np.array([0, 0, -1100], np.float32) * push
        spd = 0.0 if s.prev is None else float(np.linalg.norm(pos - s.prev[0])) + abs(cyaw - s.prev[1]) * 900
        s.prev = (pos.copy(), cyaw)
        img += glow(CX, CY, 900 * K, 520 * K, ORANGE, 0.035)
        # dust sparks in 3D
        Q = world_to_cam(s.dust, pos, cyaw, cpitch)
        ok = Q[:, 2] > 80
        dl = blk()
        f = 1500 * K
        splat(dl, CX + f * Q[ok, 0] / Q[ok, 2], CY + f * Q[ok, 1] / Q[ok, 2], ORANGE * 1.2, np.clip(500 / Q[ok, 2], 0.03, 0.8) * 0.8)
        img += dl
        # panels (back to front)
        order = []
        for k, (c, yaw) in enumerate(s.stops):
            Q = world_to_cam(np.array([c], np.float32), pos, cyaw, cpitch)
            order.append((-Q[0, 2], k))
        order.sort()
        blur_r = min(14 * K, spd * 0.045 * K)
        layer = blk()
        for _, k in order:
            c, yaw = s.stops[k]
            tk = t - (s.arrive[k] - 0.6)
            if tk < 0 and k > 0:
                tk = 0.0
            Q = world_to_cam(np.array([c], np.float32), pos, cyaw, cpitch)
            zc = float(Q[0, 2])
            if zc < 60:
                continue
            S_ = ui_scale(1100, zc)
            ui = s.fn[k](max(0, tk), S_)
            appear = eo5(seg(t, 0.0 + 0.0 * k, 0.5 + 0.0 * k)) if k == 0 else eo5(seg(t, s.arrive[k] - 2.2, s.arrive[k] - 1.2))
            arr, _ = quad3(ui, c, 1100, yaw, 0.0, 0.0, (pos, cyaw, cpitch), f=1500)
            if arr is None:
                continue
            if blur_r > 1.5:
                arr = blur_rgba(arr, blur_r)
            a = arr[..., 3:4] * appear
            # soft drop glow
            layer = layer * (1 - a) + arr[..., :3] * a
        img = img + layer * 0.78
        # headline: big slam intro, then label per panel
        if t < 3.3:
            fade = 1 - sstep(seg(t, 2.4, 3.2))
            dk = 1 - 0.6 * fade * np.clip((np.linspace(0, 1, H, dtype=np.float32)[:, None, None] - 0.0) / 1.0, 0, 1) * 0
            img += (slam("TURN IDEAS", "black", 120, px(60), 0.20 * H, t, 0.25, anchor="l", stagger=0.035) + slam("INTO REALITY.", "serif_bi", 140, px(60), 0.20 * H + px(130), t, 0.8, color=ORANGE * 1.15, anchor="l", stagger=0.04)) * fade
        for k in range(4):
            a0 = s.arrive[k] + 0.2
            if t >= a0 and t < s.hold_end[k] + 0.3:
                q = (1 - sstep(seg(t, s.hold_end[k] - 0.1, s.hold_end[k] + 0.3)))
                if k == 0 and t < 1.2:
                    continue
                lay = slam(s.lab[k], "black", 70, px(60), H - px(70), t, max(a0, 1.0 if k == 0 else a0), anchor="l", stagger=0.04, color=CREAM)
                img += lay * q
                sh = shock(t, max(a0, 1.0 if k == 0 else a0), px(140), H - px(95), speed=900, life=0.5, rings=2)
                if sh is not None:
                    img += sh * 0.5
        # impact on arrivals
        sk = 0.0
        for a in s.arrive[1:]:
            if 0 <= t - a < 0.4:
                sk = max(sk, 9 * (1 - (t - a) / 0.4))
        return img, dict(shake=sk, bk=0.25, fin=0.0, expo=1.05, glitch=0.35 * (spd > 200) * min(1, spd / 800))


# =========================================================== 5  BUILD
class S5:
    dur = SC[4]

    def __init__(s):
        r = np.random.default_rng(15)
        s.n = 16
        s.pan = []
        for k in range(s.n):
            ang = k * 0.95
            s.pan.append(dict(z=500 + k * 560, x=math.cos(ang) * 620, y=math.sin(ang) * 380, yaw=-math.cos(ang) * 0.5, pitch=math.sin(ang) * 0.2, roll=0.1 * math.sin(k), idx=k % 6))
        s.tex = {}
        s.cols = [(r.random() * W, 60 + r.random() * 340, r.random()) for _ in range(60)]
        s.chars = "01{}[]<>=/+*#$%&;:()"
        s.dust = np.stack([r.normal(0, 900, 800), r.normal(0, 600, 800), r.uniform(0, 9500, 800)], -1).astype(np.float32)

    def tex_for(s, idx):
        if idx not in s.tex:
            s.tex[idx] = code_panel(idx, 1.5, [ORANGE, BLUE, GREEN * 1.3][idx % 3])
        return s.tex[idx]

    def frame(s, i):
        t = i / FPS
        img = blk()
        # camera along z, accelerating then decelerating into the hero panel
        zend = 4300
        camz = -700 + (zend + 700) * (eio(seg(t, 0.0, 6.4)) ** 1.0)
        camz = -700 + (zend + 700) * eio(seg(t, 0.0, 6.6)) ** 1.0 if False else camz
        roll = 0.12 * math.sin(t * 0.9) * (1 - sstep(seg(t, 5.0, 6.6)))
        cpos = np.array([120 * math.sin(t * 1.2) * (1 - sstep(seg(t, 5.0, 6.6))), 40 * math.cos(t * 1.1), camz], np.float32)
        spd = abs((-700 + (zend + 700) * eio(seg(t + 1 / 30, 0.0, 6.6))) - camz) * 30
        # code rain bg
        rl, rd = new_layer()
        fm = F("mono", px(15))
        for (x0, sp, ph) in s.cols:
            head = (t * sp * 1.8 + ph * 1400) % (H + 500) - 120
            for k in range(16):
                yy = head - k * px(19)
                if 0 < yy < H:
                    ch = s.chars[int((k * 7 + int(t * 9) * 3 + x0) % len(s.chars))]
                    rd.text((x0, yy), ch, font=fm, fill=col255(GREEN * 1.3 if k else CREAM, (1 - k / 16) * 0.22))
        img += from_layer(rl)
        # speed streak particles
        Q = s.dust - np.array([0, 0, camz], np.float32)
        Q[:, 2] = (Q[:, 2] % 9500) + 1
        ok = (Q[:, 2] > 60) & (Q[:, 2] < 6000)
        fx = 1500 * K
        pl = blk()
        spl = np.clip(spd / 4000, 0, 1)
        for kk in range(3):
            splat(pl, CX + fx * (Q[ok, 0]) / (Q[ok, 2] + kk * spd * 0.01), CY + fx * (Q[ok, 1]) / (Q[ok, 2] + kk * spd * 0.01), ORANGE * 1.2, np.clip(450 / Q[ok, 2], 0.03, 0.9) * (0.6 - 0.15 * kk))
        img += pl
        # panels
        order = sorted(range(s.n), key=lambda k: -(s.pan[k]["z"] - camz))
        layer = blk()
        dof_focus = camz + 1500
        for k in order:
            p = s.pan[k]
            zc = p["z"] - camz
            if zc < 120 or zc > 5200:
                continue
            S_ = ui_scale(760, zc, lo=0.8, hi=1.6)
            ui = s.tex_for(p["idx"])
            c = (p["x"], p["y"], p["z"])
            arr, _ = quad3(ui, c, 760, p["yaw"], p["pitch"], p["roll"] + roll, (cpos, 0.0, 0.0), f=1500, dof=(1500, 0.0032 * K))
            if arr is None:
                continue
            fade = clamp((5200 - zc) / 1800) * clamp((zc - 120) / 300)
            a = arr[..., 3:4] * fade
            layer = layer * (1 - a) + arr[..., :3] * a
        img += layer * 1.5
        # hero Claude Code panel arrives
        hp = seg(t, 5.4, 6.8)
        if t > 5.0:
            tl = max(0.0, t - 6.2) * 1.7
            S_ = 1.1
            ui = ui_cc(tl, S_)
            sc_ = lerp(0.30, 1.0, eo5(hp)) * 1.0
            wpx = px(1500) * sc_ * (1 + 0.04 * seg(t, 7, 10))
            ui2 = ui.resize((int(wpx), int(wpx * ui.height / ui.width)), Image.LANCZOS)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            lay.alpha_composite(ui2, (int(CX - ui2.width / 2), int(CY - ui2.height / 2 + 10 * K)))
            arr = np.asarray(lay, np.float32) / 255
            a = arr[..., 3:4] * sstep(seg(t, 5.2, 5.9))
            img = img * (1 - a) + arr[..., :3] * a
        # headline snaps
        tl = blk()
        if 0.4 <= t < 4.8:
            fo = 1 - sstep(seg(t, 4.2, 4.8))
            dk = 1 - 0.5 * np.clip((np.linspace(0, 1, H, dtype=np.float32)[:, None, None] - 0.55) / 0.45, 0, 1) * fo
            img = img * dk
            tl += slam("FROM IDEA", "black", 150, CX, 0.60 * H, t, 0.4, stagger=0.03, s0=1.5, rise=-90 * K, dur=0.22) * fo
            tl += slam("TO EXECUTION.", "serif_bi", 150, CX, 0.60 * H + px(170), t, 1.5, color=ORANGE * 1.15, stagger=0.03, s0=1.5, rise=90 * K, dur=0.22) * fo * (t >= 1.5)
            img = img  # keep
        img += tl
        for t0 in (0.4, 1.5):
            sh = shock(t, t0, CX, 0.8 * H, speed=1800, life=0.5, rings=2)
            if sh is not None:
                img += sh * 0.7
        sk = 0
        for t0 in (0.4, 1.5, 6.2):
            if 0 <= t - t0 < 0.35:
                sk = max(sk, 10 * (1 - (t - t0) / 0.35))
        # tests passed pulse
        fl = None
        if 8.4 <= t < 8.8:
            fl = np.array([0.35, 0.8, 0.45], np.float32) * 0.0 * (1 - (t - 8.4) / 0.4)
        img += static_text("✓ SHIPPED", "mono", 30, CX, H - px(64), GREEN * 1.6, tracking=6, alpha=sstep(seg(t, 8.9, 9.3))) if False else 0
        return img, dict(shake=sk, bk=0.75, flash=fl, glitch=0.5 * math.exp(-t * 10) + 0.25 * (spd > 3500))


# =========================================================== 6  PAYOFF
class S6:
    dur = SC[5]

    def __init__(s):
        r = np.random.default_rng(21)
        s.names = ["chat", "doc", "deck", "dash", "site", "cc", "code0", "code2"]
        s.fns = [lambda t, S: draw_chat(t, S, dict(prompt="Plan a launch for my new coffee brand.", blocks=[("h", "Launch plan"), ("p", "Three phases, built around your first 1,000 customers.")], t_type0=0.0, cps_type=60, t_send=1.0, t_resp0=1.4, cps_resp=90)),
                 ui_doc, ui_deck, apple.draw_artifacts, ui_site, ui_cc, lambda t, S: code_panel(0, S), lambda t, S: code_panel(2, S, BLUE)]
        s.cache = {}
        s.ring = np.stack([r.random(9000) * 6.283, r.random(9000), r.random(9000)], -1).astype(np.float32)
        s.acc = blk()

    def tex(s, k, t):
        key = (k, int(t * 4))
        if key not in s.cache:
            if len(s.cache) > 64:
                s.cache.clear()
            s.cache[key] = s.fns[k](min(t, 4.0) + 1.2, 1.15)
        return s.cache[key]

    def frame(s, i):
        t = i / FPS
        L = logo()
        img = blk()
        s.acc *= 0.8
        # climax timeline: 0..4.6 build, 4.6 collapse, 5.2 flash
        coll = ei3(seg(t, 4.0, 5.2))
        spin = 0.5 * t + 1.6 * t ** 1.5 * 0.08
        R = (760 - 560 * coll)
        cam_d = kf(t, [(0, 2500), (4.0, 1900), (6.0, 1900)])
        camyaw = 0.2 * math.sin(t * 0.5)
        beat = pulse(t, BEAT * 2, 5)
        img += glow(CX, CY, 800 * K, 500 * K, ORANGE, 0.08 + 0.10 * beat + 0.4 * coll)
        # orbiting panels
        items = []
        for k in range(8):
            ang = spin + k * (2 * math.pi / 8)
            c = np.array([math.sin(ang) * R, math.sin(k * 1.7) * 160 * (1 - coll), math.cos(ang) * R * 0.9 + cam_d], np.float32)
            items.append((c[2], k, c, ang))
        items.sort(reverse=True)
        layer = blk()
        logo_done = False
        for z, k, c, ang in items:
            if z < cam_d and not logo_done:
                # logo in the centre between back and front panels
                size = (265 + 60 * beat) * K * (1 + 0.8 * coll) * (1 - 0.0)
                lg = L.render(0.4 * math.sin(t * 0.9), 0.15, 0.0, size, CX, CY, phase=t * 1.8, shine=1.2)
                layer += lg
                logo_done = True
            S_ = 1.15
            ui = s.tex(k, t)
            cen = (c[0], c[1], c[2])
            arr, _ = quad3(ui, cen, 560 * (1 - 0.8 * coll), -0.55 * math.sin(ang), 0.0, 0.0, (np.array([0, 0, 0], np.float32), camyaw, 0.0), f=1500)
            if arr is None:
                continue
            a = arr[..., 3:4] * 0.95 * (1 - sstep(seg(t, 4.9, 5.2)))
            arr = arr * 0.8
            layer = layer * (1 - a) + arr[..., :3] * a
        if not logo_done:
            size = (265 + 60 * beat) * K * (1 + 0.8 * coll)
            layer += L.render(0.4 * math.sin(t * 0.9), 0.15, 0.0, size, CX, CY, phase=t * 1.8, shine=1.2)
        img += layer
        # particles ring
        ra = s.ring
        a_ = ra[:, 0] + t * (0.8 + ra[:, 1] * 1.2) * (1 + 2 * coll)
        rr = (360 + 520 * ra[:, 1]) * K * (1 - 0.92 * coll)
        pr = np.stack([np.cos(a_) * rr, np.sin(a_) * rr * 0.32, np.sin(a_) * rr * 0.6], -1)
        pr = rot_z(pr, 0.25 + 0.05 * math.sin(t))
        xs_ = CX + pr[:, 0]
        ys_ = CY + pr[:, 1]
        splat(s.acc, xs_, ys_, pcol(9000, 3), 0.55 + 0.6 * ra[:, 2] * beat + 0.5 * coll)
        img += s.acc
        # beat streaks
        for b in range(0, 9):
            stk = streak(t, 0.5 + b * 1.0, CY + (b % 3 - 1) * 120 * K, ORANGE * 1.2, length=0.9, life=0.5, thick=2.0)
            if stk is not None and t < 4.4:
                img += stk * 0.8
        # words
        dkb = blk()
        words = [(0.3, "YOUR NEXT", "black", 150, CREAM), (1.7, "BIG IDEA", "black", 190, CREAM), (3.1, "STARTS HERE.", "serif_bi", 210, ORANGE * 1.2)]
        cur = None
        for w in words:
            if t >= w[0]:
                cur = w
        if cur is not None and t < 5.2:
            t0, txt, kind, size, col = cur
            lay = slam(txt, kind, size, CX, CY, t, t0, color=col, stagger=0.04, dur=0.3, s0=2.2)
            fadeo = 1 - sstep(seg(t, 4.5, 5.0))
            # dark halo behind text for legibility
            m = lay.max(-1)
            halo = np.asarray(Image.fromarray(u8(m)).filter(ImageFilter.GaussianBlur(40 * K)), np.float32) / 255
            img = img * (1 - 0.85 * np.clip(halo * 2.2, 0, 1) * fadeo)[..., None]
            img += lay * fadeo
            for t0_ in [w[0] for w in words]:
                sh = shock(t, t0_, CX, CY, speed=2200, life=0.7)
                if sh is not None:
                    img += sh * 0.7
        fl = None
        if t > 4.9:
            q = seg(t, 4.9, 5.35)
            fl = np.array([1.0, 0.82, 0.64], np.float32) * (3.2 * q ** 2) * (1 - sstep(seg(t, 7.2, 8.0)) * 0)
            if t > 5.6:
                fl = np.array([1.0, 0.95, 0.9], np.float32) * (3.0 + 6 * sstep(seg(t, 5.6, 7.9)))
        sk = 0
        for w in words:
            if 0 <= t - w[0] < 0.3:
                sk = max(sk, 12 * (1 - (t - w[0]) / 0.3))
        if 4.9 < t < 5.7:
            sk = 18 * math.exp(-(t - 4.9) * 4)
        if t > 5.35:
            img = img * 0.0 + img * (1 - sstep(seg(t, 5.35, 5.6)))
        sh = shock(t, 5.2, CX, CY, speed=3000, life=1.2, rings=4)
        if sh is not None:
            img += sh
        return img, dict(shake=sk, bk=1.0, flash=fl, glitch=0.2 * pulse(t, BEAT * 2, 9))


# =========================================================== 7  FINAL BRAND REVEAL (clean cream)
class S7:
    dur = SC[6]

    def frame(s, i):
        t = i / FPS
        L = logo()
        cream = np.array([250, 249, 245], np.float32) / 255
        img = np.ones((H, W, 3), np.float32) * cream
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        img *= (1 - 0.06 * (((xx - CX) / W) ** 2 + ((yy - CY) / H) ** 2) * 2)[..., None]
        # soft orange bloom behind the mark
        gl = np.exp(-(((xx - CX) / (330 * K)) ** 2 + ((yy - 0.38 * H) / (300 * K)) ** 2))
        img = img * (1 - gl[..., None] * 0.0) + gl[..., None] * ORANGE * 0.10 * sstep(seg(t, 0.4, 1.8))
        # flat logo with ray-by-ray growth
        grow = [back(seg(t, 0.5 + k * 0.07, 1.4 + k * 0.07), 1.5) for k in range(12)]
        size = px(380)
        m = L.flat(size, grow)
        r = 0.88
        ox, oy = int(CX - size / 2), int(0.38 * H - size / 2)
        A = np.zeros((H, W), np.float32)
        A[oy:oy + size, ox:ox + size] = m
        shd = np.asarray(Image.fromarray((np.roll(A, int(22 * K), 0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26 * K)), np.float32) / 255
        img *= (1 - 0.22 * shd[..., None])
        img = img * (1 - A[..., None]) + ORANGE[None, None] * A[..., None]
        # wordmark + tagline
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        word = "Claude"
        f = F("serif_b", px(170))
        tw = sum(f.getlength(c) for c in word) + px(4) * 5
        x = CX - tw / 2
        for k, ch in enumerate(word):
            a_ = eo3(seg(t, 2.0 + k * 0.08, 2.9 + k * 0.08))
            if a_ > 0.01:
                d.text((x, 0.735 * H - px(170) * 0.72 + (1 - eo5(a_)) * px(44)), ch, font=f, fill=(38, 38, 36, int(255 * a_)))
            x += f.getlength(ch) + px(4)
        ftag = F("med", px(40))
        tag = ["Think fast.", "Build bigger."]
        tw2 = ftag.getlength(" ".join(tag))
        x = CX - tw2 / 2
        for k, w_ in enumerate(tag):
            a_ = eo3(seg(t, 3.7 + k * 0.5, 4.5 + k * 0.5))
            if a_ > 0.01:
                d.text((x, 0.855 * H - px(40) * 0.72 + (1 - a_) * px(16)), w_, font=ftag, fill=(80, 79, 74, int(255 * a_)) if k == 0 else (217, 119, 87, int(255 * a_)))
            x += ftag.getlength(w_ + " ")
        fu = F("mono", px(24))
        a_ = eo3(seg(t, 5.2, 6.0))
        text = "claude.com"
        d.text((CX - fu.getlength(text) / 2, 0.93 * H - px(24) * 0.72), text, font=fu, fill=(130, 128, 120, int(255 * a_)))
        arr = np.asarray(lay, np.float32) / 255
        img = img * (1 - arr[..., 3:4]) + arr[..., :3] * arr[..., 3:4]
        fl = None
        if t < 0.6:
            fl = np.ones(3, np.float32) * 1.0 * (1 - sstep(seg(t, 0.0, 0.6)))
        return img, dict(cream=True, bk=0.0, grain=0.006, ca=0.0, fout=0.8, fin=0.0, flash=fl)


SCENES = [S1, S2, S3, S4, S5, S6, S7]
