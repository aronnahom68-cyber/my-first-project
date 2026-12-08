"""UI mock builders used inside the commercial. Product examples/copy are taken from the public claude.com product pages
(Claude Code: 'Fix the double-charge bug in checkout'; Cowork: feedback digest, 'Build seven slides, one per channel', etc.).
They are re-created in code (not screenshots)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from f3core import *
import apple
from apple import (draw_chat, draw_artifacts, input_box, layout, draw_stream, wrap, spark_icon, rrect, BG, SIDE, PANEL, BORD,
                   TXT, MUT, ORG, INK, WIN_W, WIN_H)
from scenes import tokens

LB = (250, 249, 245)
DK = (31, 30, 29)
GR = (130, 128, 120)


def _new(S):
    sc = lambda v: int(round(v * S))
    im = Image.new("RGBA", (sc(WIN_W), sc(WIN_H)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), sc


def win(d, sc, fill=BG, outline=BORD):
    d.rounded_rectangle([0, 0, sc(WIN_W) - 1, sc(WIN_H) - 1], sc(16), fill=fill, outline=outline, width=max(1, sc(1.5)))
    for k, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse([sc(18 + k * 20) - sc(6), sc(18) - sc(6), sc(18 + k * 20) + sc(6), sc(18) + sc(6)], fill=c)


# ------------------------------------------------------------ document
def ui_doc(t, S):
    im, d, sc = _new(S)
    win(d, sc, fill=(232, 229, 222), outline=(205, 202, 194))
    d.rectangle([sc(1), sc(40), sc(WIN_W) - sc(2), sc(80)], fill=(244, 242, 236))
    d.text((sc(110), sc(14)), "Launch brief", font=font("inter", "Medium", sc(13)), fill=GR)
    for k, lab in enumerate(("Normal text", "Serif", "B", "I", "•")):
        d.text((sc(30 + k * 120), sc(52)), lab, font=font("inter", "Regular", sc(12)), fill=GR)
    pg = [sc(250), sc(96), sc(850), sc(WIN_H) - sc(20)]
    d.rectangle(pg, fill=(255, 255, 253))
    x0 = pg[0] + sc(54)
    y = pg[1] + sc(48)
    n = int(max(0, t - 0.2) * 95)
    blocks = [("h", "Launch brief"), ("m", "Product · Draft v1"), ("h2", "Goal"),
              ("p", "Ship the redesigned onboarding flow so new teams reach their first result in minutes, not days."),
              ("h2", "Plan"),
              ("b", "Week 1 — finalize the flow and copy with design."), ("b", "Week 2 — build, test and review with support."), ("b", "Week 3 — staged rollout and measure activation."),
              ("h2", "Risks"), ("p", "Migration timing and support readiness. Mitigated with a phased rollout.")]
    used = 0
    for kind, text in blocks:
        if used >= n:
            break
        if kind == "h":
            f = font("serif", "", sc(34))
            d.text((x0, y), text[:n - used], font=f, fill=DK)
            y += sc(60)
        elif kind == "m":
            d.text((x0, y), text[:n - used], font=font("inter", "Regular", sc(13)), fill=GR)
            y += sc(36)
        elif kind == "h2":
            y += sc(8)
            d.text((x0, y), text[:n - used], font=font("inter", "SemiBold", sc(18)), fill=ORG)
            y += sc(34)
        else:
            f = font("serif", "", sc(16))
            lines = wrap(text, f, sc(450))
            rem = max(0, n - used)
            cons = 0
            for ln in lines:
                if cons >= rem:
                    break
                if kind == "b":
                    d.text((x0, y), "•", font=f, fill=ORG)
                d.text((x0 + (sc(20) if kind == "b" else 0), y), ln[:rem - cons], font=f, fill=(48, 47, 44))
                cons += len(ln)
                y += sc(26)
            y += sc(8)
        used += len(text)
    # sidebar outline
    d.text((sc(46), sc(130)), "Outline", font=font("inter", "SemiBold", sc(13)), fill=GR)
    for k, lab in enumerate(("Goal", "Plan", "Risks")):
        a = eo3(seg(t, 1.0 + k * 0.5, 1.5 + k * 0.5))
        if a > 0:
            d.text((sc(46), sc(165 + k * 30)), lab, font=font("inter", "Regular", sc(14)), fill=tuple(int(c * a + 232 * (1 - a)) for c in (60, 59, 56)))
    return im


# ------------------------------------------------------------ deck
CH = ["Web", "Paid", "Email", "Social", "Search", "Partners", "Events"]


def ui_deck(t, S):
    im, d, sc = _new(S)
    win(d, sc, fill=(38, 38, 36))
    d.rectangle([sc(1), sc(40), sc(200), sc(WIN_H) - sc(2)], fill=(31, 30, 28))
    for k in range(7):
        a = eo3(seg(t, 0.3 + k * 0.18, 0.7 + k * 0.18))
        if a <= 0:
            continue
        y = sc(60 + k * 82) + int((1 - a) * sc(14))
        sel = k == min(6, int(max(0, t - 1.0) * 1.8))
        rrect(d, [sc(18), y, sc(180), y + sc(64)], sc(6), fill=(250, 249, 245), outline=ORG if sel else None, width=sc(2))
        d.rectangle([sc(26), y + sc(10), sc(60), y + sc(14)], fill=ORG)
        d.text((sc(26), y + sc(24)), CH[k], font=font("inter", "SemiBold", sc(11)), fill=DK)
        for j in range(3):
            d.rectangle([sc(26), y + sc(42) + j * sc(6), sc(26) + sc(110 - j * 25), y + sc(44) + j * sc(6)], fill=(205, 203, 196))
    sx0, sy0, sx1, sy1 = sc(250), sc(70), sc(1060), sc(520)
    d.rounded_rectangle([sx0, sy0, sx1, sy1], sc(10), fill=(250, 249, 245))
    a = eo3(seg(t, 0.8, 1.4))
    d.text((sx0 + sc(44), sy0 + sc(36)), "Weekly readout", font=font("serif", "", sc(40)), fill=tuple(int(c * a + 250 * (1 - a)) for c in DK))
    d.text((sx0 + sc(46), sy0 + sc(92)), "Web · sign-ups vs. prior week", font=font("inter", "Regular", sc(16)), fill=GR)
    vals = [0.35, 0.48, 0.42, 0.66, 0.58, 0.82, 0.9]
    for k, v in enumerate(vals):
        g = eo5(seg(t, 1.3 + k * 0.12, 2.2 + k * 0.12))
        bx = sx0 + sc(60) + k * sc(92)
        bh = int((sy1 - sy0 - sc(210)) * v * g)
        rrect(d, [bx, sy1 - sc(50) - bh, bx + sc(58), sy1 - sc(50)], sc(5), fill=ORG if k == 6 else (240, 196, 176))
        d.text((bx + sc(8), sy1 - sc(34)), ["M", "T", "W", "T", "F", "S", "S"][k], font=font("inter", "Regular", sc(12)), fill=GR)
    kv = eo3(seg(t, 2.4, 3.0))
    if kv > 0:
        d.text((sx1 - sc(190), sy0 + sc(36)), "+%d%%" % int(18 * eio(seg(t, 2.4, 3.6))), font=font("disp", "Bold", sc(44)), fill=ORG)
        d.text((sx1 - sc(188), sy0 + sc(92)), "flagged: moved > 10%", font=font("inter", "Regular", sc(13)), fill=GR)
    d.text((sx0, sy1 + sc(24)), "Slide 7 of 7", font=font("inter", "Regular", sc(12)), fill=MUT)
    return im


# ------------------------------------------------------------ website prototype
def ui_site(t, S):
    im, d, sc = _new(S)
    win(d, sc, fill=(246, 244, 238), outline=(205, 202, 194))
    rrect(d, [sc(110), sc(8), sc(760), sc(32)], sc(12), fill=(232, 229, 222))
    d.text((sc(128), sc(13)), "localhost:5173", font=font("inter", "Regular", sc(13)), fill=GR)
    pop = lambda a, b: eo5(seg(t, a, b))
    # nav
    p = pop(0.2, 0.7)
    d.text((sc(60), sc(66) + int((1 - p) * sc(10))), "Ember", font=font("serif", "", sc(28)), fill=tuple(int(c * p + 246 * (1 - p)) for c in DK))
    for k, lab in enumerate(("Shop", "Subscribe", "Stories")):
        d.text((sc(640 + k * 110), sc(72)), lab, font=font("inter", "Medium", sc(15)), fill=tuple(int(c * p + 246 * (1 - p)) for c in GR))
    p = pop(0.5, 1.3)
    d.text((sc(60), sc(150) + int((1 - p) * sc(24))), "Fresh coffee,", font=font("serif", "", sc(78)), fill=tuple(int(c * p + 246 * (1 - p)) for c in DK))
    p = pop(0.8, 1.6)
    d.text((sc(60), sc(238) + int((1 - p) * sc(24))), "delivered.", font=font("serif_i", "", sc(78)) if False else font("serif", "", sc(78)), fill=tuple(int(c * p + 246 * (1 - p)) for c in ORG))
    p = pop(1.3, 1.9)
    d.text((sc(62), sc(352)), "Small-batch roasts, at your door every week.", font=font("inter", "Regular", sc(19)), fill=tuple(int(c * p + 246 * (1 - p)) for c in GR))
    p = pop(1.6, 2.2)
    rrect(d, [sc(60), sc(400), sc(250), sc(450)], sc(25), fill=tuple(int(c * p + 246 * (1 - p)) for c in ORG))
    d.text((sc(92), sc(414)), "Start a box", font=font("inter", "SemiBold", sc(17)), fill=(255, 255, 255) if p > 0.5 else ORG)
    for k in range(3):
        p = pop(2.0 + k * 0.25, 2.8 + k * 0.25)
        x = sc(420 + k * 220)
        y = sc(430) + int((1 - p) * sc(60))
        rrect(d, [x, y, x + sc(190), y + sc(190)], sc(14), fill=(255, 255, 253), outline=(228, 225, 216), width=max(1, sc(1)))
        d.ellipse([x + sc(55), y + sc(24), x + sc(135), y + sc(104)], fill=[(224, 168, 140), (190, 150, 120), (150, 112, 90)][k])
        d.text((x + sc(18), y + sc(124)), ["House blend", "Dark roast", "Single origin"][k], font=font("inter", "SemiBold", sc(14)), fill=DK)
        d.text((x + sc(18), y + sc(148)), "$16", font=font("inter", "Regular", sc(13)), fill=GR)
    # hero visual
    p = pop(0.9, 2.0)
    cx, cy = sc(900), sc(260)
    for r_, c in ((150, (240, 214, 198)), (112, (230, 178, 150)), (70, ORG)):
        rr = int(sc(r_) * p)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)
    return im


# ------------------------------------------------------------ Claude Code (real example copy from claude.com/product/claude-code)
CC = [
    (0.3, "user", "Fix the double-charge bug in checkout", 55),
    (1.2, "dim", "We're seeing duplicate charges when customers double-click the pay button. Can you find and fix it?", 120),
    (2.4, "ai", "I can reproduce it: the checkout form fires two POST /charges requests when the button is clicked twice before the first response lands.", 130),
    (4.0, "tool", "Read 3 files, searched the checkout flow", 80),
    (4.6, "ai", "createCharge() generates a new idempotency key per call instead of per checkout session, so the gateway treats the second click as a fresh charge. Fixing that and disabling the button while a charge is in flight.", 150),
    (6.6, "diff-", "- const key = crypto.randomUUID()   // per call", 120),
    (6.9, "diff+", "+ const key = session.idempotencyKey   // per checkout", 120),
    (7.4, "ok", "✓ tests passing", 80),
]


def ui_cc(t, S):
    im, d, sc = _new(S)
    win(d, sc, fill=(22, 22, 21), outline=(64, 63, 60))
    d.text((sc(WIN_W / 2) - sc(90), sc(10)), "acme-dashboard — claude", font=font("mono", "Regular", sc(12)), fill=MUT)
    f = font("mono", "Regular", sc(15))
    lh = sc(25)
    x0 = sc(46)
    y = sc(70)
    ba = eo3(seg(t, 0.0, 0.5))
    if ba > 0.02:
        col = tuple(int(c * ba) for c in ORG)
        rrect(d, [x0, y, x0 + sc(430), y + sc(70)], sc(10), outline=col, width=max(1, sc(1.5)))
        spark_icon(d, x0 + sc(32), y + sc(35), sc(13), col, t * 0.5)
        d.text((x0 + sc(60), y + sc(14)), "Claude Code", font=font("mono", "Bold", sc(16)), fill=tuple(int(c * ba) for c in TXT))
        d.text((x0 + sc(60), y + sc(40)), "~/acme-dashboard", font=font("mono", "Regular", sc(12)), fill=tuple(int(c * ba) for c in MUT))
    y += sc(96)
    rows = []
    maxw = sc(WIN_W) - 2 * x0 - sc(30)
    for (ts, kind, text, cps) in CC:
        if t < ts:
            break
        n = int((t - ts) * cps)
        pref = {"user": "> ", "ai": "● ", "tool": "● ", "ok": "", "dim": "  ", "diff-": "    ", "diff+": "    "}[kind]
        lines = wrap(pref + text, f, maxw)
        used = 0
        for li, ln in enumerate(lines):
            vis = ln[:max(0, n + len(pref) - used)] if li else ln[:max(0, n + len(pref))]
            used += len(ln) + 1
            rows.append((kind, vis, li))
    total = len(rows) * lh
    off = max(0, y + total - (sc(WIN_H) - sc(50)))
    yy = y - off
    for kind, vis, li in rows:
        if yy > sc(56) and vis:
            colr = {"user": TXT, "ai": TXT, "tool": (160, 200, 235), "ok": (150, 215, 160), "dim": MUT, "diff-": (240, 150, 145), "diff+": (150, 215, 160)}[kind]
            if kind.startswith("diff"):
                d.rectangle([x0 - sc(10), yy - sc(3), sc(WIN_W) - x0, yy + lh - sc(5)], fill=(62, 28, 28) if kind == "diff-" else (26, 56, 34))
            if li == 0 and kind in ("user",):
                d.text((x0, yy), ">", font=f, fill=ORG)
                d.text((x0 + f.getlength("> "), yy), vis[2:], font=f, fill=colr)
            elif li == 0 and kind in ("ai", "tool"):
                d.text((x0, yy), "●", font=f, fill=ORG if kind == "ai" else (110, 160, 210))
                d.text((x0 + f.getlength("● "), yy), vis[2:], font=f, fill=colr)
            else:
                d.text((x0 + (f.getlength("  ") if li else 0), yy), vis.lstrip() if li else vis, font=f, fill=colr)
        yy += lh
    return im


# ------------------------------------------------------------ static code/terminal textures for the tunnel
CODE_SNIPS = [
    ("checkout.ts", ["export async function createCharge(order) {", "  const key = session.idempotencyKey;", "  const res = await gateway.charge({", "    amount: order.total,", "    idempotencyKey: key,", "  });", "  if (!res.ok) throw new ChargeError(res);", "  return res.id;", "}"]),
    ("ThemeProvider.tsx", ["const ThemeContext = createContext('system');", "export function ThemeProvider({ children }) {", "  const [mode, setMode] = useState(load());", "  useEffect(() => persist(mode), [mode]);", "  return <Ctx.Provider value={mode}>", "    {children}", "  </Ctx.Provider>;", "}"]),
    ("terminal", ["$ npm test", "", " PASS  src/checkout.test.ts", " PASS  src/payments.test.ts", " PASS  src/theme.test.ts", "", "Tests:  42 passed, 42 total", "Time:   3.1 s"]),
    ("diff", ["- const key = crypto.randomUUID();", "+ const key = session.idempotencyKey;", "", "- <button onClick={pay}>", "+ <button onClick={pay} disabled={busy}>"]),
    ("report.sql", ["SELECT channel, SUM(signups) AS n", "FROM weekly_metrics", "WHERE week = '2026-W34'", "GROUP BY channel", "ORDER BY n DESC;"]),
    ("pipeline.py", ["def digest(feedback):", "    themes = group(feedback)", "    ranked = prioritize(themes)", "    return render(ranked)"]),
]


def code_panel(idx, S, accent=ORANGE):
    name, lines = CODE_SNIPS[idx % len(CODE_SNIPS)]
    im, d, sc = _new(S)
    win(d, sc, fill=(22, 22, 21), outline=tuple(int(c * 255 * 0.8) for c in accent))
    d.text((sc(110), sc(10)), name, font=font("mono", "Regular", sc(12)), fill=MUT)
    f = font("mono", "Regular", sc(17))
    adv = f.getlength("M")
    for li, line in enumerate(lines):
        x = sc(34)
        y = sc(64) + li * sc(30)
        d.text((x - sc(0), y), "", font=f)
        if idx % 6 == 3:
            if line.startswith("-"):
                d.rectangle([sc(10), y - sc(3), sc(WIN_W) - sc(10), y + sc(26)], fill=(62, 28, 28))
            if line.startswith("+"):
                d.rectangle([sc(10), y - sc(3), sc(WIN_W) - sc(10), y + sc(26)], fill=(26, 56, 34))
        for s_, c_ in tokens(line):
            d.text((x, y), s_, font=f, fill=col255(c_))
            x += adv * len(s_)
    return im
