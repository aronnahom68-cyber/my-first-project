import math
import numpy as np
from PIL import Image, ImageDraw
from engine import *
from apple import *
import apple


def blk():
    return np.zeros((H, W, 3), np.float32)


def sdyn(z, lo=1.0, hi=2.2, m=1.15):
    return float(clamp(z * m, lo, hi))


def ring_layer(rng_state, cx, cy, t, strength=1.0, tilt=1.15, spin=0.35, scale=1.0, behind=None):
    r, a, ph = rng_state
    ang = a + t * spin * (0.6 + ph * 0.8)
    p = np.stack([r * scale * np.cos(ang), np.zeros_like(r), r * scale * np.sin(ang) * 0.6], -1)
    p = rot_z(rot_x(p, tilt), 0.28)
    x, y, s, z = project(p, cx, cy, f=1100, cam=900)
    depth = np.clip(1.0 - (p[:, 2] + 300) / 700, 0.15, 1.0)
    tw = 0.5 + 0.5 * np.sin(t * 3 + ph * 40)
    col = np.where((ph < 0.55)[:, None], np.array([1.0, 0.78, 0.62], np.float32), np.where((ph < 0.8)[:, None], BLUE * 1.1, np.array([1.0, 1.0, 0.96], np.float32))).astype(np.float32)
    acc = blk()
    if behind is None:
        m = np.ones(len(r), bool)
    elif behind:
        m = p[:, 2] > 0
    else:
        m = p[:, 2] <= 0
    splat(acc, x[m], y[m], col[m], (0.7 + 1.1 * tw[m]) * depth[m] * strength)
    return acc


def vsmooth_xy(t, pts_x, pts_y):
    return kf(t, pts_x), kf(t, pts_y)


# ------------------------------------------------------------------ A: Hello
class A_Hello:
    dur = 3.8

    def __init__(self):
        pass

    def frame(self, i):
        t = i / FPS
        img = blk()
        img += glow_text("Hello, Claude.", 108, H / 2 - 8, t, reveal=eo3(seg(t, 0.25, 1.9)))
        img += soft_text("Claude, by Anthropic.", 17, 640, eo3(seg(t, 2.0, 2.8)) * 0.55, color=GRAY, weight="Regular")
        return img, dict(fin=0.5, fout=0.5)


# ------------------------------------------------------------------ B: Tagline
class B_Tag:
    dur = 3.4

    def frame(self, i):
        t = i / FPS
        img = words_fade(["Thoughtful.", "Honest.", "Helpful."], 66, H / 2 - 6, t, 0.35, gap=0.7, dur=0.9, spacing=30)
        return img, dict(fin=0.4, fout=0.45)


# ------------------------------------------------------------------ C: 3D logo hero
class C_Logo:
    dur = 6.4

    def __init__(self):
        self.ring = ring_particles(np.random.default_rng(21))

    def frame(self, i):
        t = i / FPS
        scale = kf(t, [(0, 0.55), (2.6, 1.0), (4.3, 1.0), (5.3, 0.62)])
        m = kf(t, [(2.9, 1.0), (3.7, 2.7), (4.3, 2.7), (5.0, 1.0)])
        cy = kf(t, [(0, H / 2), (4.9, H / 2), (5.7, 240)])
        cx = W / 2 - (m - 1.0) * 50
        cyy = cy - (m - 1.0) * 30
        yaw = 1.7 * (1 - eo3(t / 2.8)) + 0.55 * math.sin(t * 0.85)
        pitch = 0.22 * math.sin(t * 0.7) + 0.1
        img = blk()
        # anamorphic opening streak
        sa = math.exp(-((t - 0.8) / 0.5) ** 2) * 0.9
        if sa > 0.02:
            yy = np.arange(H, dtype=np.float32)[:, None]
            xs = np.arange(W, dtype=np.float32)[None, :]
            band = np.exp(-((yy - H / 2) / 2.2) ** 2) * np.exp(-((xs - W / 2) / (60 + 520 * eo3(t / 1.0))) ** 2)
            img += band[..., None] * np.array([1, 0.8, 0.65], np.float32) * sa
        # glow behind
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        gl = np.exp(-(((x - cx) / (300 * scale * min(m, 1.6))) ** 2 + ((y - cyy) / (260 * scale * min(m, 1.6))) ** 2))
        img += gl[..., None] * ORANGE * 0.07 * sstep(t / 1.5) * (1 + 0.25 * math.sin(t * 2))
        ra = sstep((t - 1.2) / 1.2) * (1 - sstep((m - 1.0) / 0.8)) * 1.0
        if ra > 0.01:
            img += ring_layer(self.ring, cx, cyy, t, ra * 0.9, behind=True, scale=1.0 * scale + 0.2)
        logo = render_logo(yaw, pitch, scale * m, cx, cyy, 0.4 + t * 1.15, shine=1.0 + 0.4 * (m > 1.5))
        img += logo * sstep(t / 0.6)
        if ra > 0.01:
            img += ring_layer(self.ring, cx, cyy, t, ra * 0.9, behind=False, scale=1.0 * scale + 0.2)
        img += soft_text("Claude", 96, 452, eo3(seg(t, 5.1, 6.0)), kind="serif", tracking=3)
        return img, dict(fin=0.4, fout=0.5, flash=0.0)


# ------------------------------------------------------------------ D: chat window hero
KYOTO = dict(
    prompt="Plan a three-day trip to Kyoto for two people who love food and quiet temples.",
    blocks=[("h", "Your Kyoto itinerary"),
            ("p", "Three slow days built around markets, tea houses and temples that stay quiet until the crowds arrive."),
            ("b", "Day 1 — Gion & Nishiki Market. Morning walk through Gion, lunch from the Nishiki stalls, kaiseki at dusk."),
            ("b", "Day 2 — Arashiyama. Reach Tenryu-ji at opening, then bamboo paths and a riverside tofu lunch."),
            ("b", "Day 3 — Higashiyama. Matcha at Kodai-ji, then Kiyomizu-dera before sunset.")],
    t_type0=1.2, cps_type=36, t_send=3.8, t_resp0=4.7, cps_resp=88)


class D_Chat:
    dur = 9.4

    def frame(self, i):
        t = i / FPS
        zoom = kf(t, [(0, 0.72), (1.2, 0.8), (2.5, 1.45), (3.6, 1.5), (4.8, 0.98), (6.6, 1.2), (9.4, 1.42)])
        fx = kf(t, [(0, 560), (2.2, 650), (3.6, 650), (5.0, 650), (9.4, 640)])
        fy = kf(t, [(0, 330), (2.2, 335), (3.6, 335), (5.0, 330), (9.4, 380)])
        yaw = 0.15 * math.sin(t * 0.5) - 0.05 + 0.2 * (1 - eo3(t / 2.0))
        pitch = 0.05 * math.sin(t * 0.4) - 0.02
        S = sdyn(zoom)
        ui = draw_chat(t, S, KYOTO)
        win = place(ui, (fx, fy), zoom, yaw, pitch, S=S, center=(W / 2, H / 2 + 6))
        img = screen_light(blk(), t)
        img = float_shadow(img, win)
        img = over(img, win)
        a1 = eo3(seg(t, 0.4, 1.0)) * (1 - sstep((t - 1.9) / 0.5))
        a2 = eo3(seg(t, 6.2, 6.9)) * (1 - sstep((t - 8.6) / 0.6))
        for s_, a in (("Ask in plain language.", a1), ("Get thoughtful, detailed answers.", a2)):
            tl, dk = caption(s_, a)
            if tl is not None:
                img = img * dk + tl
        return img, dict(fin=0.5, fout=0.4)


# ------------------------------------------------------------------ E: Write / Code / Analyze montage
MONT = [
    ("Write.", dict(prompt="Write a warm thank-you note to my team.",
                    blocks=[("p", "Team,"), ("p", "Thank you for the late nights, the quick saves and the quiet generosity you show each other every day. This launch is yours."), ("p", "With gratitude, Sam")],
                    t_type0=0.15, cps_type=70, t_send=0.95, t_resp0=1.3, cps_resp=105)),
    ("Code.", dict(prompt="Why does this function return undefined?",
                   blocks=[("p", "The arrow function uses braces but never returns a value. Add a return:"),
                           ("code", ["const total = (items) => {", "  return items.reduce((s, i) => s + i.price, 0);", "};"])],
                   t_type0=0.15, cps_type=70, t_send=0.9, t_resp0=1.3, cps_resp=95)),
    ("Analyze.", dict(prompt="Summarize the key risks in this contract.",
                      blocks=[("h", "Three risks to review"),
                              ("b", "Auto-renewal: it renews yearly unless cancelled 90 days ahead."),
                              ("b", "Liability cap: limited to fees paid in the last 3 months."),
                              ("b", "Termination: only the vendor may end it early.")],
                      t_type0=0.15, cps_type=70, t_send=0.9, t_resp0=1.25, cps_resp=110)),
]


class E_Montage:
    dur = 6.6

    def frame(self, i):
        t = i / FPS
        k = min(2, int(t / 2.2))
        lt = t - k * 2.2
        verb, script = MONT[k]
        zoom = kf(lt, [(0, 1.18), (2.2, 1.42)])
        S = sdyn(zoom)
        ui = draw_chat(lt, S, script)
        side = -1 if k % 2 == 0 else 1
        yaw = -0.30 + 0.06 * lt if side < 0 else -0.22 - 0.05 * lt
        win = place(ui, (660 + 30 * k, 310 + 40 * k), zoom, yaw, 0.04 * side, S=S, center=(860, H / 2))
        img = screen_light(blk(), t)
        img = float_shadow(img, win)
        img = over(img, win)
        xs = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
        img = img * (1 - 0.99 * np.clip(1 - xs / 0.60, 0, 1) ** 0.7)
        img += glow_text(verb, 132, H / 2 + 4, t * 1.2 + k, reveal=eo3(seg(lt, 0.0, 0.55)), cx=72, anchor="l", glow=0.9)
        f = min(sstep(lt / 0.14), sstep((2.2 - lt) / 0.14)) if True else 1
        img = img * f
        return img, dict(fin=0.3, fout=0.4)


# ------------------------------------------------------------------ F: Artifacts
class F_Artifacts:
    dur = 6.4

    def frame(self, i):
        t = i / FPS
        zoom = kf(t, [(0, 0.78), (2.0, 0.92), (6.4, 1.22)])
        fx = kf(t, [(0, 550), (2.2, 690), (6.4, 740)])
        fy = kf(t, [(0, 330), (6.4, 340)])
        S = sdyn(zoom)
        ui = draw_artifacts(t, S)
        win = place(ui, (fx, fy), zoom, 0.12 * math.sin(t * 0.5) + 0.1 * (1 - eo3(t / 1.8)), 0.04 * math.sin(t * 0.7), S=S, center=(W / 2, H / 2 + 4))
        img = screen_light(blk(), t)
        img = float_shadow(img, win)
        img = over(img, win)
        a1 = eo3(seg(t, 3.3, 4.0)) * (1 - sstep((t - 5.7) / 0.5))
        tl, dk = caption("Ideas become things you can use.", a1)
        if tl is not None:
            img = img * dk + tl
        return img, dict(fin=0.4, fout=0.4, expo=0.78, bloom_k=0.15)


# ------------------------------------------------------------------ G: Claude Code
class G_Code:
    dur = 6.6

    def frame(self, i):
        t = i / FPS
        zoom = kf(t, [(0, 0.84), (2.4, 1.0), (6.6, 1.38)])
        fx = kf(t, [(0, 550), (6.6, 560)])
        fy = kf(t, [(0, 330), (3.0, 350), (6.6, 430)])
        S = sdyn(zoom)
        ui = draw_terminal(t, S)
        win = place(ui, (fx, fy), zoom, -0.14 * math.sin(t * 0.45) - 0.08 + 0.2 * (1 - eo3(t / 1.8)), 0.05 * math.sin(t * 0.6), S=S, center=(W / 2, H / 2 + 4))
        img = screen_light(blk(), t)
        img = float_shadow(img, win)
        img = over(img, win)
        a1 = eo3(seg(t, 0.3, 0.9)) * (1 - sstep((t - 2.0) / 0.5))
        a2 = eo3(seg(t, 4.6, 5.3)) * (1 - sstep((t - 6.0) / 0.5))
        for s_, a in (("Build with Claude Code.", a1), ("Describe it. Claude ships it.", a2)):
            tl, dk = caption(s_, a)
            if tl is not None:
                img = img * dk + tl
        return img, dict(fin=0.4, fout=0.4)


# ------------------------------------------------------------------ H: Phone with particle ring
class H_Phone:
    dur = 6.4

    def __init__(self):
        self.ring = ring_particles(np.random.default_rng(33))
        self.sil = {}

    def silhouette(self, S):
        key = round(S, 2)
        if key not in self.sil:
            sc = lambda v: int(round(v * S))
            im = Image.new("RGBA", (sc(PH_W + 28), sc(PH_H + 28)), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle([0, 0, sc(PH_W + 28) - 1, sc(PH_H + 28) - 1], sc(64), fill=(128, 88, 70, 255))
            self.sil[key] = im
        return self.sil[key]

    def frame(self, i):
        t = i / FPS
        zoom = kf(t, [(0, 0.6), (1.6, 0.76), (6.4, 0.86)])
        yaw = kf(t, [(0, -1.0), (2.2, -0.45), (4.4, 0.35), (6.4, 0.2)])
        pitch = 0.1 * math.sin(t * 0.6)
        S = sdyn(zoom, 1.0, 1.8, 1.25)
        ui = draw_phone(t, S)
        sil = self.silhouette(S)
        cen = (W / 2, H / 2 + 8)
        foc = ((PH_W + 28) / 2, (PH_H + 28) / 2)
        ra = sstep(t / 1.2)
        img = screen_light(blk(), t)
        img += ring_layer(self.ring, cen[0], cen[1], t, 0.8 * ra, behind=True, tilt=1.2 - 0.12 * math.sin(t * 0.4), spin=0.3)
        for zz in (22, 17, 12, 7, 3):
            side = place(sil, foc, zoom, yaw, pitch, S=S, center=cen, z=zz)
            side[..., :3] *= (0.55 + 0.45 * (1 - zz / 22))
            img = over(img, side)
        front = place(ui, foc, zoom, yaw, pitch, S=S, center=cen, z=-1)
        img = over(img, front)
        img += ring_layer(self.ring, cen[0], cen[1], t, 0.8 * ra, behind=False, tilt=1.2 - 0.12 * math.sin(t * 0.4), spin=0.3)
        a1 = eo3(seg(t, 3.0, 3.7)) * (1 - sstep((t - 5.6) / 0.5))
        img += soft_text("Take it", 54, 318, a1, cx=250, weight="Bold") + soft_text("everywhere.", 54, 384, a1 * eo3(seg(t, 3.2, 3.9)) if a1 > 0 else 0, cx=250, weight="Bold")
        return img, dict(fin=0.4, fout=0.4)


# ------------------------------------------------------------------ I: finale
class I_Finale:
    dur = 6.6

    def __init__(self):
        self.ring = ring_particles(np.random.default_rng(55))

    def frame(self, i):
        t = i / FPS
        scale = kf(t, [(0, 1.5), (1.6, 0.8)])
        cy = kf(t, [(0, H / 2), (1.6, 235)])
        yaw = 0.3 * math.sin(t * 0.7) + 0.35 * (1 - eo3(t / 1.8))
        pitch = 0.12 * math.sin(t * 0.55)
        img = blk()
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        img += np.exp(-(((x - W / 2) / 340) ** 2 + ((y - cy) / 250) ** 2))[..., None] * ORANGE * 0.06
        img += ring_layer(self.ring, W / 2, cy, t, 0.55 * sstep(t / 1.5), behind=True, scale=0.55)
        img += render_logo(yaw, pitch, scale, W / 2, cy, 1.0 + t * 0.9)
        img += ring_layer(self.ring, W / 2, cy, t, 0.55 * sstep(t / 1.5), behind=False, scale=0.55)
        img += soft_text("Claude", 104, 448, eo3(seg(t, 0.9, 1.9)), kind="serif", tracking=3)
        img += soft_text("Everything you need. Just ask.", 36, 530, eo3(seg(t, 2.1, 3.0)), weight="Medium")
        img += soft_text("claude.ai", 22, 592, eo3(seg(t, 3.4, 4.2)) * 0.8, color=ORANGE * 1.1, weight="Medium")
        return img, dict(fin=0.3, fout=0.9)


SCENES = [A_Hello, B_Tag, C_Logo, D_Chat, E_Montage, F_Artifacts, G_Code, H_Phone, I_Finale]
