"""The seven scenes. Each: make(n_frames) -> object with .frame(i) -> (hdr_img, post_kwargs)"""
import math
import re
import numpy as np
from PIL import Image, ImageDraw
from engine import *

SKILLS = 152


def bgrad(t=0.0, warm=0.0):
    """faint cinematic background"""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2)
    g = np.clip(0.05 - r * 0.07, 0, 1)
    img = np.zeros((H, W, 3), np.float32)
    img += g[..., None] * (BLUE * 0.5 + 0.25)
    img += (g * warm)[..., None] * ORANGE
    img += 0.006
    return img


def flowfield(x, y, t):
    th = 6.2832 * (np.sin(x * 0.0042 + t * 0.5) + np.cos(y * 0.0051 - t * 0.35)
                   + 0.6 * np.sin((x + y) * 0.0031 + t * 0.2))
    return np.cos(th), np.sin(th)


# ===================== 1. GENESIS =====================
class Genesis:
    n = int(4.8 * FPS)
    title = "GENESIS"

    def __init__(self):
        r = np.random.default_rng(1)
        self.N = 9000
        self.p = np.stack([r.random(self.N) * W, r.random(self.N) * H], -1).astype(np.float32)
        self.tgt = spark_targets(self.N, 215, r)
        self.col = np.where(r.random((self.N, 1)) < 0.55, ORANGE, np.where(r.random((self.N, 1)) < 0.5, BLUE, CREAM)).astype(np.float32)
        self.delay = r.random(self.N).astype(np.float32)
        self.acc = blank()
        self.rs = r

    def frame(self, i):
        t = i / FPS
        acc = self.acc
        acc *= 0.86
        N = self.N
        act = int(N * sstep(t / 1.4))
        p = self.p
        # flow
        fx, fy = flowfield(p[:act, 0], p[:act, 1], t)
        s = sstep((t - 1.4 - self.delay[:act] * 0.9) / 2.0)
        cx, cy = W / 2, H / 2 - 4
        ang = 0.25 * t + (0.5 * (1 - eo3((t - 3.6) / 1.2)) if t > 3.6 else 0)
        c, sn = math.cos(ang), math.sin(ang)
        pulse_k = 1.0 + 0.04 * pulse(t, BEAT, 5) * (t > 3.6)
        scale = 1.0
        tx = (self.tgt[:act, 0] * c - self.tgt[:act, 1] * sn) * pulse_k * scale + cx
        ty = (self.tgt[:act, 0] * sn + self.tgt[:act, 1] * c) * pulse_k * scale + cy
        speed = 3.2
        p[:act, 0] += fx * speed * (1 - s) + (tx - p[:act, 0]) * (0.02 + 0.2 * s ** 2) * (s > 0)
        p[:act, 1] += fy * speed * (1 - s) + (ty - p[:act, 1]) * (0.02 + 0.2 * s ** 2) * (s > 0)
        # swirl while converging
        d = np.stack([p[:act, 0] - cx, p[:act, 1] - cy], -1)
        sw = 0.05 * s * (1 - s) * 4
        p[:act, 0] += -d[:, 1] * sw * 0.2
        p[:act, 1] += d[:, 0] * sw * 0.2
        wrap = (p[:, 0] < -20) | (p[:, 0] > W + 20) | (p[:, 1] < -20) | (p[:, 1] > H + 20)
        if t < 1.8:
            p[wrap, 0] = self.rs.random(wrap.sum()) * W
            p[wrap, 1] = self.rs.random(wrap.sum()) * H
        amp = 0.55 + 0.8 * s
        splat(acc, p[:act, 0], p[:act, 1], self.col[:act], amp * 0.24)
        img = bgrad(t, 0.4 * s.mean() if act else 0) + acc
        # central glow ramps up as shape forms
        gl, gd = new_layer()
        k = sstep((t - 2.4) / 1.2)
        for r_, a in ((190, 0.03), (130, 0.05), (70, 0.08)):
            gd.ellipse([cx - r_, cy - r_, cx + r_, cy + r_], fill=col255(ORANGE, a * k * (1 + 0.5 * pulse(t, BEAT, 5))))
        img += from_layer(gl)
        # impact @3.6s: shock ring + anamorphic streak
        fl = 0.0
        if t >= 3.6:
            q = t - 3.6
            fl = 0.9 * math.exp(-q * 7)
            layer, dr = new_layer()
            for k2 in range(3):
                rr = (q * (700 - k2 * 160)) + 20
                a = max(0, 1 - q / 1.1) * (0.9 - 0.25 * k2)
                dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col255(ORANGE if k2 else CREAM, a), width=3 - (k2 > 1))
            img += from_layer(layer)
            sl, sd = new_layer()
            ln = 560 * eo3(q / 0.5) * max(0, 1 - q / 1.4)
            for dy, a in ((-1, .25), (0, 1), (1, .25)):
                sd.line([(cx - ln, cy + dy), (cx + ln, cy + dy)], fill=col255(CREAM, a * 0.8), width=2)
            img += from_layer(sl)
        # opening text
        tl, td = new_layer()
        a = sstep((t - 0.5) / 0.6) * (1 - sstep((t - 2.7) / 0.5))
        if a > 0:
            f1 = font("disp", "Light", 34)
            td.text((W / 2 - f1.getlength("What if one mind") / 2, 320), "What if one mind", font=f1, fill=col255(CREAM, a * 0.95))
            f2 = font("disp", "Bold", 54)
            td.text((W / 2 - f2.getlength("could do anything?") / 2, 362), "could do anything?", font=f2, fill=col255(ORANGE, a))
        img += from_layer(tl)
        return img, dict(flash=fl * 0.5, shake=6 * pulse(t - 3.6, 1, 8) * (t > 3.6), ca=2 + 3 * (t > 3.6) * pulse(t - 3.6, 1, 5),
                         glitch=0.5 * (i < 5), hud_right="01 / GENESIS", hud_left="WHAT IF ONE MIND COULD DO EVERYTHING")


# ===================== 2. ASK ANYTHING (word sphere) =====================
WORDS = ["Write", "Code", "Reason", "Analyze", "Research", "Translate", "Summarize", "Design", "Plan", "Debug",
         "Explain", "Compose", "Teach", "Create", "Edit", "Review", "Build", "Predict", "Brainstorm", "Draft",
         "Refactor", "Visualize", "Solve", "Organize", "Automate", "Argue", "Ship", "Simulate", "Reflect", "Tutor",
         "Forecast", "Optimize", "Storyboard", "Prove", "Query", "Critique", "Narrate", "Model", "Test", "Decide",
         "Learn", "Imagine", "Compare", "Extract", "Classify", "Outline", "Present", "Calculate", "Negotiate", "Invent",
         "Document", "Deploy", "Sketch", "Verify", "Explore", "Connect", "Guide", "Score", "Rewrite", "Diagnose",
         "Chart", "Animate", "Compile", "Focus", "Think", "Listen", "Remember", "Help", "Discover", "Craft",
         "Map", "Launch"]
PROMPT = "Help me launch my startup, end to end."


class Ask:
    n = int(7.2 * FPS)
    title = "ASK"

    def __init__(self):
        M = len(WORDS)
        i = np.arange(M) + 0.5
        phi = np.arccos(1 - 2 * i / M)
        th = math.pi * (1 + 5 ** 0.5) * i
        self.P = np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], -1).astype(np.float32)
        D = np.linalg.norm(self.P[:, None] - self.P[None], axis=-1)
        self.edges = set()
        for a in range(M):
            for b in np.argsort(D[a])[1:4]:
                self.edges.add((min(a, int(b)), max(a, int(b))))
        r = np.random.default_rng(2)
        self.dust = np.stack([r.random(500) * W, r.random(500) * H, r.random(500)], -1).astype(np.float32)
        self.hue = r.random(M)

    def frame(self, i):
        t = i / FPS
        img = bgrad(t, 0.15)
        grow = eo5(t / 1.4)
        zoom = 1 + 6 * ei3((t - 6.1) / 1.1)           # fly through at end
        R = 255 * grow * zoom
        scx, scy = 845, 372
        yaw = 0.55 * t + 2.2 * (1 - grow) ** 2 + 0.2 * ei3((t - 6.0) / 1.2)
        P = rot_x(rot_y(self.P * R, yaw), 0.28 + 0.1 * math.sin(t * 0.6))
        x, y, s, z = project(P, scx, scy, f=1000, cam=1000 / 1.0 + 0)
        depth = np.clip((P[:, 2] + R) / (2 * R + 1e-6), 0, 1)       # 0 near? z+ is away -> flip
        near = 1 - depth
        # core glow
        k = 0.5 + 0.5 * pulse(t, BEAT, 4)
        gl, gd = new_layer()
        for r_, a in ((260, .018), (190, .03), (120, .05), (60, .09)):
            r_ = r_ * grow * zoom
            gd.ellipse([scx - r_, scy - r_, scx + r_, scy + r_], fill=col255(ORANGE, a * (0.7 + 0.6 * k)))
        img += from_layer(gl)
        # dust
        dl = blank()
        for j in range(500):
            pass
        dd = self.dust
        dxs = (dd[:, 0] + t * (8 + 30 * dd[:, 2])) % W
        dys = (dd[:, 1] + t * 5 * dd[:, 2]) % H
        splat(dl, dxs, dys, CREAM, 0.12 + 0.35 * dd[:, 2] * (0.6 + 0.4 * np.sin(t * 2 + dd[:, 0])))
        img += dl
        # edges
        el, ed = new_layer()
        send = 2.9
        wave = (t - send) * 2.2                       # activation wave radius in sphere-normalised y
        for a, b in self.edges:
            al = 0.10 + 0.5 * (near[a] + near[b]) / 2
            act = (t > send) and abs((self.P[a, 1] + self.P[b, 1]) / 2 - (1 - wave)) < 0.35
            c = ORANGE if act else BLUE
            ed.line([(x[a], y[a]), (x[b], y[b])], fill=col255(c, al * (1.0 if act else 0.55) * 0.8), width=1)
        img += from_layer(el)
        # words
        wl, wd = new_layer()
        order = np.argsort(-z)
        for j in order:
            sc = s[j] * 1.05
            size = int(clamp(sc * 17, 9, 40))
            f = font("disp", "Medium" if near[j] > 0.6 else "Regular", size)
            al = (0.18 + 0.82 * near[j] ** 1.5) * min(1, grow * 1.4) * (1 - sstep((t - 6.4) / 0.7))
            act = (t > send) and (near[j] > 0.35) and (abs(self.P[j, 1] - (1 - wave)) < 0.3)
            c = ORANGE * 1.1 if act else (CREAM if near[j] > 0.55 else BLUE)
            if act:
                al = min(1, al * 1.8)
            w = f.getlength(WORDS[j])
            wd.text((x[j] - w / 2, y[j] - size / 2), WORDS[j], font=f, fill=col255(c, al))
        img += from_layer(wl)
        # left column: title + prompt bar
        tl, td = new_layer()
        kinetic(td, 74, 168, "01 — REASON", font("mono", "Medium", 15), col255(ORANGE), t, 0.2, 0.5, 0.03, tracking=3)
        f = font("disp", "Bold", 86)
        kinetic(td, 70, 200, "Ask", f, col255(CREAM), t, 0.45, 0.8, 0.07)
        kinetic(td, 70, 285, "anything.", f, col255(CREAM), t, 0.7, 0.8, 0.05)
        # prompt bar
        bx0, by0, bx1, by1 = 74, 440, 560, 508
        a = sstep((t - 1.0) / 0.5)
        if a > 0:
            td.rounded_rectangle([bx0, by0, bx1, by1], 18, outline=col255(ORANGE if t < send else CREAM, a * 0.9), width=2, fill=(int(22 * a), int(22 * a), int(21 * a)))
            nchar = int(clamp((t - 1.3) / 1.4) * len(PROMPT))
            txt = PROMPT[:nchar]
            fm = font("mono", "Regular", 17)
            td.text((bx0 + 22, by0 + 22), txt, font=fm, fill=col255(CREAM, a))
            cw = fm.getlength(txt)
            if int(t * 3) % 2 == 0 and t < send + 0.2:
                td.rectangle([bx0 + 24 + cw, by0 + 21, bx0 + 31 + cw, by0 + 43], fill=col255(ORANGE))
            if t > send:
                q = t - send
                td.ellipse([bx1 - 52, by0 + 14, bx1 - 14, by0 + 52], fill=col255(ORANGE, 0.95))
                td.polygon([(bx1 - 40, by0 + 38), (bx1 - 33, by0 + 22), (bx1 - 26, by0 + 38)], fill=col255(DARK))
                # response lines streaming
                for li, (txt2, st) in enumerate((("✓ market research  —  done", 3.1), ("✓ product roadmap  —  drafted", 3.5),
                                                   ("✓ landing page  —  built", 3.9), ("✓ launch plan  —  ready", 4.3))):
                    p = eo3((t - st) / 0.35)
                    if p > 0:
                        fi = font("inter", "Medium", 18)
                        yy = by1 + 28 + li * 30 + (1 - p) * 14
                        td.text((bx0 + 6, yy), txt2, font=fi, fill=col255(GREEN * 1.5 + 0.15, p))
        img += from_layer(tl)
        send_flash = 0.5 * math.exp(-(t - send) * 8) if t >= send else 0
        return img, dict(flash=send_flash * 0.25, glitch=0.9 * (i < 6) + 0.5 * (t > 6.2) * pulse(t, 0.3, 3),
                         shake=4 * pulse(t - send, 1, 9) * (t > send), hud_right="02 / ASK", hud_left="ASK ANYTHING")


# ===================== 3. BUILD (code panels in 3D) =====================
KW = {"def", "return", "for", "in", "if", "else", "import", "from", "const", "await", "async", "class", "let", "function", "export", "try", "except"}
CODE_A = """def launch(startup):
    market = research(startup.idea)
    plan = strategy(market, budget=2e5)
    for task in plan.tasks:
        agent.run(task)  # parallel
    site = build_site(plan.brand)
    deploy(site, region="global")
    return metrics(startup)
""".splitlines()
CODE_B = """export async function POST(req) {
  const { prompt } = await req.json();
  const draft = await claude.write(prompt);
  const checks = await Promise.all([
    review(draft), factCheck(draft),
  ]);
  return Response.json({ draft, checks });
}
""".splitlines()
CODE_C = """$ claude build --ship
> reading repository ........ 2,418 files
> planning changes .......... 14 steps
> writing code .............. done
> running tests ............. 128 passed
> opening pull request ...... #4096
> deployed in 41s
""".splitlines()
CODE_D = """class Pipeline:
    def __init__(self, data):
        self.data = clean(data)

    def insights(self):
        trends = detect(self.data)
        return explain(trends)

    def report(self):
        return render(self.insights())
""".splitlines()
CODE_E = """SELECT region, SUM(revenue) AS rev
FROM sales
WHERE quarter = 'Q4'
GROUP BY region
ORDER BY rev DESC;
""".splitlines()


def tokens(line):
    out = []
    for m in re.finditer(r"(#.*|//.*)|(\"[^\"]*\"|'[^']*')|(\b\d[\d.e]*\b)|([A-Za-z_]\w*)|(\s+)|(.)", line):
        s = m.group(0)
        if m.group(1):
            c = GRAY * 0.7
        elif m.group(2):
            c = GREEN * 1.35 + 0.1
        elif m.group(3):
            c = BLUE
        elif m.group(4):
            if s in KW or s.upper() in ("SELECT", "FROM", "WHERE", "GROUP", "BY", "ORDER", "AS", "SUM", "DESC"):
                c = ORANGE * 1.1
            elif line[m.end():m.end() + 1] == "(":
                c = CREAM
            else:
                c = CREAM * 0.78
        else:
            c = GRAY
        out.append((s, c))
    return out


class Panel:
    PW, PH = 560, 330

    def __init__(self, code, name, accent, pos, yaw, pitch, start, speed=34, alpha=1.0, fs=17):
        self.code, self.name, self.accent = code, name, accent
        self.pos, self.yaw, self.pitch = np.array(pos, np.float32), yaw, pitch
        self.start, self.speed, self.alpha, self.fs = start, speed, alpha, fs

    def render(self, t, extra=None):
        im = Image.new("RGBA", (self.PW, self.PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, self.PW - 1, self.PH - 1], 14, fill=(19, 19, 18, 238), outline=col255(self.accent, 0.85) + (255,), width=2)
        d.rectangle([2, 2, self.PW - 3, 36], fill=(34, 33, 31, 255))
        for k, c in enumerate((ORANGE, (0.9, 0.75, 0.3), GREEN * 1.3)):
            d.ellipse([16 + k * 22, 13, 28 + k * 22, 25], fill=col255(np.array(c)) + (255,))
        d.text((92, 11), self.name, font=font("mono", "Regular", 13), fill=(176, 174, 165, 255))
        fm = font("mono", "Regular", self.fs)
        adv = fm.getlength("M")
        nch = max(0, int((t - self.start) * self.speed))
        used = 0
        for li, line in enumerate(self.code):
            if used >= nch:
                break
            vis = line[:nch - used]
            used += len(line) + 1
            x = 22
            y = 52 + li * (self.fs + 8)
            for s, c in tokens(vis):
                d.text((x, y), s, font=fm, fill=col255(c) + (255,))
                x += adv * len(s)
            if used > nch:
                d.rectangle([x, y + 1, x + 9, y + self.fs + 3], fill=col255(ORANGE) + (255,))
        if extra:
            extra(d)
        return im


class Build:
    n = int(7.2 * FPS)
    title = "BUILD"

    def __init__(self):
        self.panels = [
            Panel(CODE_A, "launch.py", ORANGE, (-190, -85, 40), 0.42, -0.04, 0.6, 38),
            Panel(CODE_B, "route.ts", BLUE, (380, -160, 120), -0.45, 0.06, 1.0, 40),
            Panel(CODE_C, "terminal — claude", GREEN * 1.3, (210, 190, -60), -0.1, -0.12, 1.5, 34),
            Panel(CODE_D, "pipeline.py", BLUE, (520, 80, 300), -0.62, 0.0, 1.9, 36, 0.8),
            Panel(CODE_E, "report.sql", ORANGE, (-470, 90, 330), 0.7, 0.05, 2.2, 30, 0.6),
        ]
        r = np.random.default_rng(3)
        self.cols = [(r.random() * W, r.random() * 40, 60 + r.random() * 160, r.random()) for _ in range(46)]
        self.chars = "01{}[]<>=/+*#$%&ABCDEF"

    def frame(self, i):
        t = i / FPS
        img = bgrad(t, 0.1)
        # code rain background
        rl, rd = new_layer()
        fm = font("mono", "Regular", 14)
        for (x0, y0, sp, ph) in self.cols:
            head = (t * sp + ph * 900) % (H + 400) - 100
            for k in range(14):
                yy = head - k * 17
                if 0 < yy < H:
                    ch = self.chars[int((k * 7 + int(t * 8) * 3 + x0) % len(self.chars))]
                    a = (1 - k / 14) * 0.2
                    rd.text((x0, yy), ch, font=fm, fill=col255(GREEN * 1.3 if k else CREAM, a))
        img += from_layer(rl)
        # camera orbit
        cam = 0.28 * math.sin(t * 0.55) - 0.1
        dolly = 160 * (1 - eo3(t / 2.2)) - 110 * ei3((t - 6.2) / 1.0)
        fo = 880.0
        comp = blank()
        order = sorted(range(len(self.panels)), key=lambda k: -self.panels[k].pos[2])
        for k in order:
            pn = self.panels[k]
            appear = eo3((t - 0.1 * k) / 0.7)
            if appear <= 0.01:
                continue
            extra = None
            if pn.name.startswith("report"):
                extra = None
            tests_t = t

            def ex(d, pn=pn):
                if pn.name.startswith("pipeline"):
                    n = int(128 * eio((t - 3.2) / 1.6))
                    d.rounded_rectangle([320, 232, 540, 312], 10, outline=col255(GREEN * 1.4) + (255,), width=2, fill=(22, 30, 20, 255))
                    d.text((336, 242), "✓  %d tests" % n, font=font("mono", "Bold", 22), fill=col255(GREEN * 1.5 + .1) + (255,))
                    d.text((336, 276), "all passing", font=font("mono", "Regular", 14), fill=col255(GRAY) + (255,))
            im = pn.render(t, ex)
            c = np.array([pn.pos[0], pn.pos[1], pn.pos[2]], np.float32)
            hw, hh = pn.PW / 2 * 0.92, pn.PH / 2 * 0.92
            corners = np.array([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]], np.float32)
            # panel's own orientation, float animation
            fl = 10 * math.sin(t * 1.3 + k * 1.7)
            q = rot_y(rot_x(corners, pn.pitch), pn.yaw + 0.15 * (1 - appear))
            q = q + c + np.array([0, fl, 0], np.float32)
            q = rot_y(q, cam)
            q[..., 2] += dolly
            px, py, _, _ = project(q, W / 2, H / 2 + 8, f=fo, cam=760)
            dst = list(zip(px.tolist(), py.tolist()))
            src = [(0, 0), (pn.PW, 0), (pn.PW, pn.PH), (0, pn.PH)]
            try:
                co = persp_coeffs(dst, src)
            except Exception:
                continue
            warped = im.transform((W, H), Image.PERSPECTIVE, tuple(co), Image.BILINEAR)
            arr = np.asarray(warped, np.float32) / 255.0
            a = arr[..., 3:4] * pn.alpha * appear
            comp = comp * (1 - a) + arr[..., :3] * a * (1.15)
            # glow behind
            comp += a * np.array(pn.accent, np.float32) * 0.03
        img = img * (1 - 0.0) + comp
        # titles
        tl, td = new_layer()
        kinetic(td, 74, 62, "02 — BUILD", font("mono", "Medium", 15), col255(ORANGE), t, 0.2, 0.5, 0.03, tracking=3)
        f = font("disp", "Bold", 86)
        kinetic(td, 70, 455, "Build", f, col255(CREAM), t, 0.4, 0.8, 0.05)
        kinetic(td, 70, 535, "anything.", f, col255(CREAM), t, 0.6, 0.8, 0.045)
        # sparkline of "lines of code"
        img += from_layer(tl) * (1 - 0.0)
        return img, dict(glitch=0.9 * (i < 6) + 0.35 * pulse(t, BEAT * 2, 14) * (t > 1.0) * (math.sin(t * 9) > 0.6),
                         shake=3 * pulse(t, BEAT, 10), hud_right="03 / BUILD", hud_left="WRITE · REVIEW · TEST · SHIP")


# ===================== 4. UNDERSTAND (3D data city) =====================
class Data:
    n = int(7.2 * FPS)
    title = "DATA"

    def __init__(self):
        self.G = 15
        self.sp = 46

    def frame(self, i):
        t = i / FPS
        img = bgrad(t, 0.2)
        G, sp = self.G, self.sp
        yaw = -0.62 + 0.18 * t
        pitch = 0.95 - 0.12 * eo3(t / 3)
        zoom = 1.0 + 0.5 * ei3((t - 6.0) / 1.2)
        scan = ((t * 0.55) % 1.2) * (G * sp * 1.3) - G * sp * 0.65
        boxes = []
        for gx in range(G):
            for gz in range(G):
                x = (gx - (G - 1) / 2) * sp
                z = (gz - (G - 1) / 2) * sp
                r = math.hypot(gx - 7, gz - 7)
                wv = 0.5 + 0.5 * math.sin(r * 0.9 - t * 3.1)
                hill = math.exp(-((gx - 7 - 3 * math.sin(t * .7)) ** 2 + (gz - 7 + 3 * math.cos(t * .6)) ** 2) / 14)
                base = 30 + 140 * hill + 85 * wv * (0.4 + 0.6 * math.sin(gx * .7 + gz * .4 + t) ** 2)
                grow = eo3((t - 0.15 - r * 0.045) / 0.9)
                hgt = base * grow
                near = math.exp(-((x - scan) / 70) ** 2)
                boxes.append((x, z, hgt, near, base))
        # sort by depth
        def depth(b):
            p = rot_x(rot_y(np.array([b[0], 0, b[1]], np.float32), yaw), pitch)
            return -p[2]
        boxes.sort(key=depth)
        L, d = new_layer()
        half = sp * 0.38
        # ground grid
        for k in range(-9, 10):
            for (a, b) in (((k * sp * 0.85, -G * sp * 0.6, 0), (k * sp * 0.85, G * sp * 0.6, 0)),
                           ((-G * sp * 0.6, 0, k * sp * 0.85), (G * sp * 0.6, 0, k * sp * 0.85))):
                pass
        pts = []
        for b in boxes:
            x, z, hgt, near, base = b
            if hgt < 1:
                continue
            cs = np.array([[-half, 0, -half], [half, 0, -half], [half, 0, half], [-half, 0, half],
                           [-half, -hgt, -half], [half, -hgt, -half], [half, -hgt, half], [-half, -hgt, half]], np.float32)
            cs[:, 0] += x
            cs[:, 2] += z
            q = rot_x(rot_y(cs, yaw), pitch)
            q[:, 2] += 0
            px, py, _, _ = project(q * zoom, W / 2 + 270, H / 2 + 70, f=880, cam=1150)
            P = list(zip(px.tolist(), py.tolist()))
            hv = clamp(base / 160)
            col = BLUE * (1 - hv) + ORANGE * hv
            col = col * (1 + 0.8 * near) + CREAM * 0.5 * near
            faces = [((4, 5, 6, 7), 1.0, 0.0), ((0, 1, 5, 4), 0.42, 0), ((1, 2, 6, 5), 0.25, 0), ((2, 3, 7, 6), 0.42, 0), ((3, 0, 4, 7), 0.25, 0)]
            for (f_, br, _) in faces:
                poly = [P[j] for j in f_]
                # backface cull via 2D signed area
                ar = sum(poly[k][0] * poly[(k + 1) % 4][1] - poly[(k + 1) % 4][0] * poly[k][1] for k in range(4))
                if ar < 0:
                    continue
                d.polygon(poly, fill=col255(col, br * 0.5 + 0.03 + 0.35 * near * br), outline=col255(col, min(1, br * 0.75 + 0.15 + 0.4 * near)))
        img += from_layer(L) * 1.0
        # right-side HUD: sparkline + counters
        hl, hd = new_layer()
        kinetic(hd, 74, 62, "03 — ANALYZE", font("mono", "Medium", 15), col255(ORANGE), t, 0.2, 0.5, 0.03, tracking=3)
        f = font("disp", "Bold", 86)
        kinetic(hd, 70, 190, "Understand", f, col255(CREAM), t, 0.4, 0.8, 0.04)
        kinetic(hd, 70, 275, "anything.", f, col255(CREAM), t, 0.7, 0.8, 0.05)
        # counters
        n_rows = int(2_400_000 * eio((t - 0.6) / 3.0))
        hd.text((76, 420), "{:,}".format(n_rows), font=font("mono", "Bold", 44), fill=col255(ORANGE))
        hd.text((78, 476), "ROWS ANALYSED", font=font("mono", "Regular", 14), fill=col255(GRAY))
        ins = int(37 * eio((t - 1.5) / 3.0))
        hd.text((76, 520), "%d" % ins, font=font("mono", "Bold", 44), fill=col255(BLUE))
        hd.text((78, 576), "INSIGHTS SURFACED", font=font("mono", "Regular", 14), fill=col255(GRAY))
        # growth curve drawing itself
        prog = eio((t - 1.0) / 3.5)
        pts = []
        bx0, bx1, by0, by1 = 760, 1210, 160, 280
        hd.rectangle([bx0 - 10, by0 - 14, bx1 + 10, by1 + 14], outline=col255(GRAY, 0.25), width=1)
        for k in range(0, 101):
            u = k / 100
            if u > prog:
                break
            yv = 0.12 + 0.75 * u ** 1.8 + 0.06 * math.sin(u * 18) * (1 - u)
            pts.append((bx0 + u * (bx1 - bx0), by1 - yv * (by1 - by0)))
        if len(pts) > 1:
            hd.line(pts, fill=col255(ORANGE), width=3)
            hx, hy = pts[-1]
            hd.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=col255(CREAM))
            for r_ in (14, 24):
                hd.ellipse([hx - r_, hy - r_, hx + r_, hy + r_], outline=col255(ORANGE, 0.4 * (1 - r_ / 30)), width=2)
        # circular gauge
        gcx, gcy, gr = 1170, 600, 54
        a1 = -90 + 360 * eio((t - 1.2) / 3.2) * 0.87
        hd.arc([gcx - gr, gcy - gr, gcx + gr, gcy + gr], -90, 270, fill=col255(GRAY, 0.18), width=6)
        hd.arc([gcx - gr, gcy - gr, gcx + gr, gcy + gr], -90, a1, fill=col255(BLUE * 1.1), width=6)
        hd.text((gcx - 29, gcy - 15), "%d%%" % int(87 * eio((t - 1.2) / 3.2)), font=font("mono", "Bold", 26), fill=col255(CREAM))
        img += from_layer(hl)
        return img, dict(glitch=0.9 * (i < 6), shake=3 * pulse(t, BEAT, 10), hud_right="04 / ANALYZE", hud_left="ANALYSE · FORECAST · EXPLAIN")


# ===================== 5. CREATE (particle morph) =====================
class Create:
    n = int(7.2 * FPS)
    title = "CREATE"

    def __init__(self):
        r = np.random.default_rng(5)
        N = 21 ** 3
        self.N = N
        u = r.random(N) * 2 * math.pi
        # shape A: trefoil-ish torus knot with tube
        p, q = 2, 3
        rr = 1 + 0.45 * np.cos(q * u)
        A = np.stack([rr * np.cos(p * u), rr * np.sin(p * u), 0.55 * np.sin(q * u)], -1)
        tube = r.normal(0, 0.028, (N, 3))
        A = A + tube
        # shape B: sphere shell with ripples
        idx = np.arange(N) + 0.5
        ph = np.arccos(1 - 2 * idx / N)
        ph = np.round(ph * 14 / math.pi) * math.pi / 14
        th = r.random(N) * 2 * math.pi
        rad = 1.15 + 0.0 * ph
        B = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], -1) * rad[:, None]
        # shape C: lattice cube 21^3
        g = np.linspace(-1, 1, 21)
        gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
        C = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], -1) * 0.68
        # shape D: spiral galaxy
        arm = r.integers(0, 3, N)
        rad2 = r.random(N) ** 0.6 * 1.7
        ang = rad2 * 3.2 + arm * (2 * math.pi / 3) + r.normal(0, 0.18, N)
        D = np.stack([rad2 * np.cos(ang), r.normal(0, 0.06, N) * (1.4 - rad2 * 0.5), rad2 * np.sin(ang)], -1)
        # shape E: helix tower (DNA)
        h = r.random(N) * 2 - 1
        s2 = r.integers(0, 2, N)
        E = np.stack([0.7 * np.cos(h * 9 + s2 * math.pi), h * 1.5, 0.7 * np.sin(h * 9 + s2 * math.pi)], -1) + r.normal(0, 0.035, (N, 3))
        self.shapes = [A.astype(np.float32), B.astype(np.float32), C.astype(np.float32), D.astype(np.float32), E.astype(np.float32)]
        self.names = ["KNOT", "SPHERE", "LATTICE", "GALAXY", "HELIX"]
        self.delay = r.random(N).astype(np.float32)
        self.hue = r.random(N).astype(np.float32)
        self.chaos = r.normal(0, 2.4, (N, 3)).astype(np.float32)
        self.acc = blank()

    def frame(self, i):
        t = i / FPS
        # which shape pair
        seg_len = 1.8  # 3 beats
        stage = t / seg_len
        k = int(clamp(stage, 0, 3.999))
        local = stage - k
        a_s = self.shapes[k]
        b_s = self.shapes[min(k + 1, 4)]
        m = np.clip((local - 0.6 + self.delay * 0.22) / 0.2, 0, 1)
        m = (m * m * (3 - 2 * m))[:, None]
        pos = a_s * (1 - m) + b_s * m
        # arrive from chaos at start
        arr = eo5((t - self.delay * 0.3) / 0.8)
        pos = pos * arr[:, None] + self.chaos * (1 - arr[:, None])
        # morph turbulence
        turb = math.sin(clamp((local - 0.58) / 0.3) * math.pi) * 0.9
        pos = pos + np.stack([np.sin(self.delay * 40 + t * 3), np.cos(self.delay * 33 + t * 2.4), np.sin(self.delay * 27 - t * 2)], -1) * turb * 0.4
        scl = 210 * (1 + 0.05 * pulse(t, BEAT, 6)) * (1 + 0.9 * ei3((t - 6.3) / 0.9))
        yaw = 0.55 * t + 0.9
        P = rot_x(rot_y(pos * scl, yaw), 0.4 + 0.15 * math.sin(t * 0.8))
        x, y, s, z = project(P, W / 2 + 260, H / 2 + 8, f=950, cam=900)
        near = np.clip(1.25 - (z - 640) / 520, 0.12, 1.4)
        acc = self.acc
        acc *= 0.83
        hue = (self.hue + 0.15 * t + (P[:, 1] / 900)) % 1.0
        col = np.where((hue < 0.5)[:, None], ORANGE * 1.1 * (1 - hue[:, None] * 0.7) + CREAM * (hue[:, None] * 0.6), BLUE * 1.2 * (hue[:, None] - 0.4) + ORANGE * (1.0 - hue[:, None]) * 0.9)
        col = col.astype(np.float32)
        splat(acc, x, y, col, 2.6 * near ** 2 * min(1, t / 0.4))
        img = bgrad(t, 0.12) + acc
        # orbit rings
        rl, rd = new_layer()
        cx, cy = W / 2 + 260, H / 2 + 8
        for j, (rx, ry, ph_) in enumerate(((340, 90, 0.4), (410, 130, -0.8), (290, 60, 1.6))):
            ang = ph_ + t * (0.6 + 0.2 * j)
            pts = []
            for q in range(0, 91):
                u = q / 90 * 2 * math.pi
                X = rx * math.cos(u)
                Y = ry * math.sin(u)
                c_, s_ = math.cos(ang), math.sin(ang)
                pts.append((cx + X * c_ - Y * s_, cy + X * s_ + Y * c_))
            rd.line(pts, fill=col255(CREAM, 0.12), width=1)
            hd = t * (1.1 + .3 * j) + j * 2
            X = rx * math.cos(hd); Y = ry * math.sin(hd)
            c_, s_ = math.cos(ang), math.sin(ang)
            hx, hy = cx + X * c_ - Y * s_, cy + X * s_ + Y * c_
            rd.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=col255(ORANGE if j != 1 else BLUE, 0.95))
        img += from_layer(rl)
        # text
        tl, td = new_layer()
        kinetic(td, 74, 62, "04 — CREATE", font("mono", "Medium", 15), col255(ORANGE), t, 0.2, 0.5, 0.03, tracking=3)
        f = font("disp", "Bold", 86)
        kinetic(td, 70, 482, "Create", f, col255(CREAM), t, 0.4, 0.8, 0.05)
        kinetic(td, 70, 566, "anything.", f, col255(CREAM), t, 0.6, 0.8, 0.05)
        # shape name ticker
        nm = self.names[min(k + (1 if local > 0.7 else 0), 4)]
        td.text((76, 140), "FORM", font=font("mono", "Regular", 13), fill=col255(GRAY))
        td.text((76, 160), nm, font=font("mono", "Bold", 40), fill=col255(ORANGE))
        img += from_layer(tl)
        return img, dict(glitch=0.9 * (i < 6) + 0.25 * (local < 0.06 and k > 0), shake=3 * pulse(t, BEAT, 10), hud_right="05 / CREATE",
                         hud_left="GENERATIVE · 9,261 PARTICLES · LIVE", ca=2.5 + 3 * math.sin(local * math.pi))


# ===================== 6. EVERYTHING (skills grid) =====================
class Everything:
    n = int(4.8 * FPS)
    title = "EVERYTHING"

    def __init__(self):
        self.cols, self.rows = 19, 8
        r = np.random.default_rng(6)
        self.jit = r.random((self.rows, self.cols)).astype(np.float32)
        self.kind = r.integers(0, 9, (self.rows, self.cols))
        self.cc = r.integers(0, 3, (self.rows, self.cols))

    def icon(self, d, kind, cx, cy, r, c):
        w = 2
        if kind == 0:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=w)
            d.ellipse([cx - r / 3, cy - r / 3, cx + r / 3, cy + r / 3], fill=c)
        elif kind == 1:
            for k in range(3):
                h = (k + 1) * r * 0.55
                d.rectangle([cx - r + k * r * .8, cy + r - h, cx - r + k * r * .8 + r * .5, cy + r], fill=c)
        elif kind == 2:
            d.polygon([(cx, cy - r), (cx + r, cy + r), (cx - r, cy + r)], outline=c, width=w)
        elif kind == 3:
            d.line([(cx - r, cy), (cx - r / 2, cy - r), (cx, cy + r), (cx + r / 2, cy - r), (cx + r, cy)], fill=c, width=w)
        elif kind == 4:
            for a in range(0, 360, 45):
                d.line([(cx, cy), (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))], fill=c, width=w)
        elif kind == 5:
            d.rectangle([cx - r, cy - r, cx + r, cy + r], outline=c, width=w)
            d.line([(cx - r, cy), (cx + r, cy)], fill=c, width=w)
        elif kind == 6:
            d.text((cx - r * .9, cy - r * 1.2), "</>", font=font("mono", "Bold", int(r * 1.3)), fill=c)
        elif kind == 7:
            d.arc([cx - r, cy - r, cx + r, cy + r], 30, 300, fill=c, width=w)
            d.line([(cx + r * .1, cy), (cx + r, cy - r * .4)], fill=c, width=w)
        else:
            d.line([(cx - r, cy + r), (cx - r / 3, cy), (cx + r / 3, cy + r / 2), (cx + r, cy - r)], fill=c, width=w)

    def frame(self, i):
        t = i / FPS
        img = bgrad(t, 0.1)
        cols, rows = self.cols, self.rows
        pitch = 62
        ox = W / 2 - (cols - 1) * pitch / 2
        oy = H / 2 - (rows - 1) * pitch / 2
        collapse = ei3((t - 3.0) / 1.75)
        zoomin = 1 + 0.25 * eio((t - 1.8) / 1.2)
        k = zoomin * (1 - 0.985 * collapse)
        rot = 3.5 * collapse ** 1.5
        count_n = int(SKILLS * eo3((t - 0.15) / 2.1))
        layer, d = new_layer()
        lit = 0
        for rr in range(rows):
            for cc in range(cols):
                x = ox + cc * pitch - W / 2
                y = oy + rr * pitch - H / 2
                dist = math.hypot(x, y)
                tact = 0.1 + dist / 640 * 1.5 + self.jit[rr, cc] * 0.2
                p = back((t - tact) / 0.35, 2.5)
                if p <= 0.01:
                    continue
                flash = math.exp(-max(0, t - tact) * 5)
                x2 = (x * math.cos(rot) - y * math.sin(rot)) * k + W / 2
                y2 = (x * math.sin(rot) + y * math.cos(rot)) * k + H / 2
                sz = 27 * p * k
                accent = (ORANGE, BLUE, GREEN * 1.3)[self.cc[rr, cc]]
                base = 0.35 + 0.65 * flash
                c = col255(accent * (0.7 + 0.5 * flash) + CREAM * flash * 0.5, base)
                d.rounded_rectangle([x2 - sz, y2 - sz, x2 + sz, y2 + sz], max(2, int(7 * k)), outline=c, width=2,
                                    fill=col255(accent, 0.05 + 0.22 * flash))
                if sz > 8:
                    self.icon(d, self.kind[rr, cc], x2, y2, sz * 0.46, c)
                lit += 1
        arr = from_layer(layer)
        # dim area behind counter
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        mask = 1 - 0.85 * np.exp(-(((xx - W / 2) / 330) ** 2 + ((yy - H / 2 + 6) / 150) ** 2) ** 1.4) * (1 - collapse)
        img += arr * mask[..., None]
        # counter text
        tl, td = new_layer()
        fa = (1 - sstep((t - 3.0) / 0.6))
        big = font("disp", "Bold", 220)
        s = "%d" % count_n
        wd = big.getlength(s)
        td.text((W / 2 - wd / 2, H / 2 - 150), s, font=big, fill=col255(CREAM, fa))
        f2 = font("disp", "Medium", 34)
        lab = "skills.   one Claude."
        td.text((W / 2 - f2.getlength(lab) / 2, H / 2 + 100), lab, font=f2, fill=col255(ORANGE, fa * sstep((t - 1.6) / 0.5)))
        kinetic(td, 74, 62, "05 — EVERYTHING", font("mono", "Medium", 15), col255(ORANGE), t, 0.2, 0.5, 0.03, tracking=3)
        img += from_layer(tl)
        fl = 0
        if t > 4.45:
            fl = sstep((t - 4.55) / 0.2) * 1.6
        return img, dict(flash=fl, glitch=0.9 * (i < 6) + 0.6 * (t > 3.0) * collapse, shake=3 * pulse(t, BEAT, 10) + 6 * collapse,
                         hud_right="06 / EVERYTHING", hud_left="%d SKILLS · ONE ASSISTANT" % SKILLS, ca=2 + 6 * collapse)


# ===================== 7. LOGO / END =====================
class Finale:
    n = int(7.2 * FPS)
    title = "FINALE"

    def __init__(self):
        r = np.random.default_rng(7)
        self.N = 2600
        self.ang = r.random(self.N) * 2 * math.pi
        self.rad = r.random(self.N) ** 0.5 * 20
        self.spd = 80 + r.random(self.N) * 420
        self.col = np.where(r.random((self.N, 1)) < 0.6, ORANGE, np.where(r.random((self.N, 1)) < 0.5, CREAM, BLUE)).astype(np.float32)
        self.ph = r.random(self.N)
        self.acc = blank()

    def frame(self, i):
        t = i / FPS
        cx, cy = W / 2, 292
        img = bgrad(t, 0.35)
        acc = self.acc
        acc *= 0.84
        life = ((t * self.spd / 380 + self.ph) % 1.0)
        rr = self.rad + life * self.spd * 1.3
        a = self.ang + 0.12 * t
        x = cx + np.cos(a) * rr
        y = cy + np.sin(a) * rr * 0.75
        splat(acc, x, y, self.col, (1 - life) * 0.8 * sstep(t / 0.4))
        img += acc
        # god rays
        gl, gd = new_layer()
        for k in range(14):
            ang = t * 0.12 + k * (2 * math.pi / 14)
            L = 900
            w = 0.045 + 0.02 * math.sin(t * 0.7 + k)
            gd.polygon([(cx, cy), (cx + math.cos(ang - w) * L, cy + math.sin(ang - w) * L), (cx + math.cos(ang + w) * L, cy + math.sin(ang + w) * L)],
                       fill=col255(ORANGE, 0.045 * sstep(t / 0.8)))
        img += from_layer(gl)
        # shock rings on beats
        rl, rd = new_layer()
        for b in range(0, 12):
            tb = b * BEAT * 2
            q = t - tb
            if 0 < q < 1.8 and tb < 6.0:
                R_ = q * 650
                rd.ellipse([cx - R_, cy - R_, cx + R_, cy + R_], outline=col255(ORANGE, max(0, 1 - q / 1.8) * 0.5), width=2)
        img += from_layer(rl)
        # spark logo
        sl, sd = new_layer()
        grow = [back((t - 0.15 - j * 0.045) / 0.7, 2.2) for j in range(12)]
        R = 112 * (1 + 0.035 * pulse(t, BEAT, 6))
        rot = 0.9 * (1 - eo5(t / 2.4)) + 0.05 * t
        draw_spark(sd, cx, cy, R, rot, grow, col=col255(ORANGE), core=col255(CREAM))
        img += from_layer(sl) * 1.15
        # wordmark
        tl, td = new_layer()
        word = "Claude"
        fw = font("serif", "", 108)
        n = len(word)
        al = [eo3((t - 1.3 - j * 0.09) / 0.7) for j in range(n)]
        dy = [(1 - eo5((t - 1.3 - j * 0.09) / 0.8)) * 60 for j in range(n)]
        text_tracked(td, W / 2, 400, word, fw, col255(CREAM), tracking=6 + 22 * (1 - eo5((t - 1.3) / 2.2)), alphas=al, dys=dy)
        f3 = font("disp", "Medium", 32)
        tag = "Everything you need. Just ask."
        p = eo3((t - 2.9) / 0.9)
        text_tracked(td, W / 2, 540, tag, f3, col255(CREAM, 0.95), tracking=1 + 8 * (1 - p), alphas=[p] * len(tag))
        f4 = font("mono", "Medium", 18)
        p2 = eo3((t - 4.0) / 0.8)
        text_tracked(td, W / 2, 598, "claude.ai", f4, col255(ORANGE), tracking=4, alphas=[p2] * 9)
        img += from_layer(tl)
        fd = 1 - sstep((t - 6.5) / 0.7)
        return img, dict(flash=0.9 * math.exp(-t * 9), glitch=0.0, shake=5 * pulse(t, 1, 8) * (t < 0.6), fade=fd, hud_right="07 / CLAUDE",
                         hud_left="EVERYTHING YOU NEED", ca=2 + 4 * math.exp(-t * 4))


SCENES = [Genesis, Ask, Build, Data, Create, Everything, Finale]
