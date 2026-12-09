"""Episode 02 scenes: introduction, title, chapter cards, chapters I-III."""
from ep_kit import *


# ====================================================================== shared objects
def banknote_sprite(w=760, color=GOLD, paper_c=(52, 46, 36), denom="100", words="O N E   H U N D R E D"):
    """Generic engraved banknote (no real currency), RGBA."""
    h = int(w * 0.46)
    ss = 2
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    S = ss
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=10 * S, fill=paper_c + (255,))
    d.rounded_rectangle([14 * S, 14 * S, (w - 14) * S, (h - 14) * S], radius=6 * S, outline=color + (255,), width=3 * S)
    d.rounded_rectangle([24 * S, 24 * S, (w - 24) * S, (h - 24) * S], radius=4 * S, outline=color + (160,), width=1 * S)
    # guilloche rosettes
    for cx in (0.2, 0.8):
        for k in range(14):
            a = k * math.pi / 7
            r = h * 0.3 * S
            x0, y0 = cx * w * S, h * 0.5 * S
            d.ellipse([x0 - r * 0.55 + math.cos(a) * r * 0.4, y0 - r * 0.55 + math.sin(a) * r * 0.4, x0 + r * 0.55 + math.cos(a) * r * 0.4,
                       y0 + r * 0.55 + math.sin(a) * r * 0.4], outline=color + (120,), width=S)
    f = fnt("disp", int(h * 0.34) * S)
    d.text((w * 0.5 * S, h * 0.47 * S), denom, font=f, fill=color + (255,), anchor="mm")
    f2 = fnt("sans_m", int(h * 0.075) * S)
    d.text((w * 0.5 * S, h * 0.78 * S), words, font=f2, fill=color + (220,), anchor="mm")
    d.text((w * 0.5 * S, h * 0.2 * S), "N A T I O N A L   R E S E R V E", font=f2, fill=color + (200,), anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


_note = {}


def note(w=760, color=GOLD, denom="100", words="O N E   H U N D R E D"):
    k = (w, color, denom)
    if k not in _note:
        _note[k] = banknote_sprite(w, color, denom=denom, words=words)
    return _note[k]


def bond_sprite(w=1160):
    """Government bond certificate (generic, illustrative), cream paper with ink engraving. Values drawn separately."""
    h = int(w * 0.58)
    ss = 2
    S = ss
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    base = paper_plate(w, h, seed=7).convert("RGBA").resize((w * S, h * S))
    m = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=8 * S, fill=255)
    im.paste(base, (0, 0), m)
    d = ImageDraw.Draw(im)
    c = INK + (255,)
    d.rectangle([18 * S, 18 * S, (w - 18) * S, (h - 18) * S], outline=c, width=3 * S)
    d.rectangle([28 * S, 28 * S, (w - 28) * S, (h - 28) * S], outline=INK + (150,), width=1 * S)
    for cx, cy in ((60, 60), (w - 60, 60), (60, h - 60), (w - 60, h - 60)):
        for r in (22, 15, 8):
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], outline=INK + (200,), width=S)
    d.text((w / 2 * S, 92 * S), "GOVERNMENT BOND", font=fnt("disp", 58 * S), fill=c, anchor="mm")
    d.line([(w / 2 - 230) * S, 138 * S, (w / 2 + 230) * S, 138 * S], fill=GOLD_D + (255,), width=2 * S)
    d.text((w / 2 * S, 180 * S), "A promise to pay", font=fnt("corm_i", 46 * S), fill=INK + (230,), anchor="mm")
    for k, lab in enumerate(("AMOUNT OWED", "INTEREST", "REPAID IN")):
        y = (262 + k * 72) * S
        d.text((150 * S, y), lab, font=fnt("sans_m", 24 * S), fill=INK + (200,), anchor="lm")
        d.line([(150 * S, y + 26 * S), ((w - 150) * S, y + 26 * S)], fill=INK + (90,), width=S)
    # coupons
    n = 10
    cw = (w - 120) / n
    for k in range(n):
        x0 = 60 + k * cw
        d.rectangle([(x0 + 6) * S, (h - 112) * S, (x0 + cw - 6) * S, (h - 52) * S], outline=INK + (150,), width=S)
        d.text(((x0 + cw / 2) * S, (h - 82) * S), str(k + 1), font=fnt("sans", 18 * S), fill=INK + (150,), anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


_bond = {}


def bond(w=1160):
    if w not in _bond:
        _bond[w] = bond_sprite(w)
    return _bond[w]


def draw_bond(img, cx, cy, t, t_in, values, edits=(), coupons=None, alpha=1.0, w=1160, tear=0.0):
    """values: [(amount, interest, term)] strings; edits: list of (row, new_text, t_edit). coupons: (t0, step) to light coupons."""
    spr = bond(w)
    u = eo(seg(t, t_in, t_in + 1.0))
    a = u * alpha
    if a <= 0.01:
        return
    sc = w / 1160
    x0 = cx - spr.width / 2
    y0 = cy - spr.height / 2 + 30 * (1 - u)
    put(img, spr, cx, cy + 30 * (1 - u), a, "mm")
    d = ImageDraw.Draw(img)
    for k, v in enumerate(values):
        y = y0 + (262 + k * 72) * sc
        ta = a * eo(seg(t, t_in + 0.6 + 0.25 * k, t_in + 1.2 + 0.25 * k))
        ed = [e for e in edits if e[0] == k]
        if ed and t >= ed[0][2]:
            # strike old value, write new value after it
            text(img, v, "serif_b", int(38 * sc), x0 + spr.width - 150 * sc - 300 * sc, y, INK, ta * 0.55, "rm")
            tw = text_w(v, "serif_b", int(38 * sc))
            su = eo(seg(t, ed[0][2], ed[0][2] + 0.5))
            xr = x0 + spr.width - 450 * sc
            d.line([(xr - tw - 6, y + 3), (xr - tw - 6 + (tw + 12) * su, y + 3)], fill=mix(CHAR, RED_L, ta), width=max(2, int(4 * sc)))
            na = ta * eo(seg(t, ed[0][2] + 0.35, ed[0][2] + 0.9))
            text(img, ed[0][1], "serif_b", int(42 * sc), x0 + spr.width - 150 * sc, y, RED, na, "rm")
        else:
            text(img, v, "serif_b", int(38 * sc), x0 + spr.width - 150 * sc, y, INK, ta, "rm")
    if coupons:
        c0, step = coupons
        n = 10
        cw = (spr.width - 120 * sc) / n
        for k in range(n):
            ga = a * sm(seg(t, c0 + k * step, c0 + k * step + 0.4))
            if ga > 0:
                xx = x0 + 60 * sc + k * cw + cw / 2
                yy = y0 + spr.height - 82 * sc
                add_glow(img, xx, yy, 46 * sc, (120, 90, 40), ga * 0.9)
    if tear > 0:
        # jagged tear across the certificate
        r = np.random.default_rng(4)
        xs = np.linspace(x0 + 20, x0 + spr.width - 20, 40)
        ys = cy + 40 + r.standard_normal(40).cumsum() * 6
        top = [(x, y - 10 * tear) for x, y in zip(xs, ys)]
        bot = [(x, y + 10 * tear) for x, y in zip(xs, ys)][::-1]
        n = int(len(xs) * min(1, tear * 1.5))
        if n >= 2:
            d.polygon(top[:n] + bot[len(bot) - n:], fill=(14, 13, 12))
            d.line(top[:n], fill=mix(CHAR, RED_L, a), width=2)


# ====================================================================== intro
class Wake(Base):
    """Dawn through blinds; a banknote under the lamp loses its gold; bills stack; a currency ticker slides."""

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(50, 3, (500, 250, 1400, 800))

    def frame(s, t):
        img = dark_plate(0.2).copy()
        # dawn light through blinds (diagonal soft bands)
        la = sm(seg(t, 0.2, 4.0))
        if la > 0:
            yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
            band = (np.sin((xx * 0.9 + yy * 1.6) / 9.0) > 0.25).astype(np.float32)
            fall = np.clip(1 - np.abs((xx * 4 - 1250) / 900.0) - yy * 4 / 1500.0, 0, 1)
            l = Image.fromarray((band * fall * 255 * 0.22 * la).astype(np.uint8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
            img.paste(Image.new("RGB", (W, H), (150, 110, 60)), (0, 0), l)
        stamp(img, "6:04 AM", 120, 110, t, 0.6, GOLD, 24)
        # the note under the lamp
        add_glow(img, W / 2, 560, 520, (90, 66, 34), 0.9 * sm(seg(t, 0.3, 2.0)))
        lose = sm(seg(t, s.P("And the currency") + 1.2, s.end() + 0.8))
        nt = note(760, mix(GOLD, (110, 104, 94), lose))
        put(img, nt, W / 2, 580 + 20 * (1 - eo(seg(t, 0.4, 2.0))), sm(seg(t, 0.4, 2.0)), "mm")
        s.dust.draw(img, t, 0.6)
        # bills stack on the left
        tb = s.P("can no longer afford")
        for k in range(4):
            ta = tb + k * 0.35
            u = eo(seg(t, ta, ta + 0.6))
            if u > 0:
                put(img, icon("envelope", 150, CREAM, 3), 270 + k * 14, 760 - k * 40 - 60 * (1 - u), u * 0.9, "mm")
        if t > tb + 0.5:
            stamp(img, "UNPAID", 270, 520, t, tb + 1.4, RED_L, 22, "mm", track=300)
        # what it owes: counter
        to = s.P("The money it owes")
        if t > to:
            v = 1e9 * (1 + 0.6 * eo(seg(t, to, to + 4)))
            stamp(img, "WHAT IT OWES", 1650, 380, t, to, MUTE, 20, "rm")
            text(img, money(v), "disp", 46, 1650, 430, CREAM, sm(seg(t, to, to + 0.8)), "rm")
        # currency ticker
        ti = s.P("Investors are losing")
        if t > ti:
            ua = sm(seg(t, ti, ti + 0.8))
            v = 1.0 - 0.38 * eo(seg(t, ti + 0.5, s.end()))
            stamp(img, "THE CURRENCY", 1650, 560, t, ti, MUTE, 20, "rm")
            text(img, "%.2f" % v, "disp", 64, 1590, 625, RED_L if v < 0.97 else CREAM, ua, "rm")
            d = ImageDraw.Draw(img)
            if v < 0.97:
                d.polygon([(1612, 612), (1640, 612), (1626, 636)], fill=RED_L)
        return img, dict(fade=s.fades(t, 1.2, 0.4), grain=6)


class FarAway(Base):
    def frame(s, t):
        img = dark_plate(0.15).copy()
        z = lerp(1.0, 0.8, eio(seg(t, 0, s.dur)))
        add_glow(img, W / 2, 430, 300 * z, (60, 48, 30), 0.8)
        put(img, icon("globe", int(260 * z), GOLD_D, 2), W / 2, 430, sm(seg(t, 0.2, 1.4)), "mm")
        stamp(img, "SOMEWHERE FAR AWAY", W / 2, 640, t, s.P("somewhere far away"), MUTE, 22, "mm", track=320)
        for k, (ph, ic, lab) in enumerate((("for politicians", "parliament", "POLITICIANS"), ("for bankers", "bank", "BANKERS"), ("for economists", "university", "ECONOMISTS"))):
            x = 560 + k * 400
            t0 = s.P(ph) - 0.3
            draw_icon(img, ic, x, 800, 120, t, t0, GOLD, 2, 0.85)
            stamp(img, lab, x, 890, t, t0 + 0.2, CREAM, 20, "mm", track=260)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Street(Base):
    """A street of homes and shops: prices tick up, a shutter drops, lights go out, then every house turns amber."""
    ROW = ["house", "shop", "house", "house", "shop", "house", "factory", "house", "shop", "house"]

    def frame(s, t):
        img = dark_plate(0.15).copy()
        d = ImageDraw.Draw(img)
        off = -120 * eio(seg(t, 0, s.dur))
        base_y = 700
        d.line([(0, base_y + 124), (W, base_y + 124)], fill=GOLD_D, width=2)
        t_food, t_bus, t_jobs, t_all = s.P("food becomes"), s.P("Businesses begin"), s.P("Jobs disappear"), s.P("starts affecting")
        for k, nm in enumerate(s.ROW):
            x = 150 + k * 250 + off
            lit = 1.0
            if nm == "factory":
                lit = 1 - sm(seg(t, t_jobs, t_jobs + 1.2))
            if nm == "house":
                lit = 1 - 0.55 * sm(seg(t, t_all + 0.3 * (k % 4), t_all + 1.5 + 0.3 * (k % 4)))
            col = mix((70, 50, 25), (200, 150, 70), lit)
            add_glow(img, x, base_y + 10, 95, col, 0.6 * lit)
            draw_icon(img, nm, x, base_y, 230, color=GOLD if nm != "house" or t < t_all else mix(GOLD, RED_L, sm(seg(t, t_all, t_all + 1.5))), width=3)
            if nm == "shop":
                # price tag ticks up
                if t > t_food - 0.2:
                    p = 1.20 + 0.65 * eo(seg(t, t_food, t_food + 3.0))
                    stamp(img, "BREAD", x, base_y - 250, t, t_food - 0.2, MUTE, 18, "mm", track=200)
                    text(img, "%.2f" % p, "disp", 40, x, base_y - 196, RED_L if p > 1.4 else CREAM, sm(seg(t, t_food - 0.2, t_food + 0.6)))
                # shutter
                su = eo(seg(t, t_bus + 0.2 * k / 3, t_bus + 1.6 + 0.2 * k / 3))
                if su > 0:
                    for j in range(int(9 * su)):
                        yy = base_y - 55 + j * 17
                        d.line([(x - 95, yy), (x + 95, yy)], fill=(120, 110, 96), width=3)
            if nm == "factory" and t > t_jobs:
                for j in range(3):
                    u = seg(t, t_jobs + 0.3 * j, t_jobs + 3.5 + 0.3 * j)
                    draw_icon(img, "person", x + 60 + u * 220, base_y + 40, 60, color=CREAM, width=2, alpha=(1 - u) * sm(seg(t, t_jobs, t_jobs + 0.5)))
        stamp(img, "EVERY HOUSEHOLD", W / 2, 220, t, t_all + 1.0, GOLD_L, 30, "mm", track=380)
        return img, dict(fade=s.fades(t, 0.4, 0.5), grain=6)


class Globe(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        r = np.random.default_rng(2)
        isos = [i for i in WORLD if WORLD[i]["rings"] and i != "ATA"]
        s.lit = list(r.choice(isos, 40, replace=False))
        s.mv = MapView({i: (GOLD_L, 1.0) for i in s.lit}, 0.3)

    def frame(s, t):
        img = map_plate()
        dim = 1 - 0.85 * sm(seg(t, s.P("And perhaps") - 0.5, s.P("And perhaps") + 1.0))
        # light countries in sequence
        n = int(40 * seg(t, 1.0, s.P("find itself")))
        s.mv.hl = {i: (GOLD_L, 0.9) for i in s.lit[:n]}
        s.mv.draw(img, (lerp(10, 25, seg(t, 0, s.dur)), 18, lerp(0.2, 0.17, eio(seg(t, 0, s.dur)))), 0.9 * dim)
        tb = s.P("worth billions")
        tr = s.P("or even trillions")
        if t > tb - 0.3:
            v = 1e9 if t < tr else 1e9 * 10 ** (3 * eo(seg(t, tr, tr + 1.6)))
            a = sm(seg(t, tb - 0.3, tb + 0.4)) * (1 - sm(seg(t, s.P("find itself"), s.P("find itself") + 0.8)))
            img = Image.blend(img, Image.new("RGB", (W, H), (10, 10, 9)), 0.55 * a)
            text(img, "$" + money(v), "disp", 108, W / 2, H / 2, GOLD_L, a)
        tq = s.P("who actually pays")
        question(img, "Who actually pays the price?", t, tq - 0.2, H / 2, 86)
        stamp(img, "WHEN A COUNTRY GOES BROKE", W / 2, H / 2 - 140, t, s.P("when a country goes broke") - 0.2, MUTE, 24, "mm", track=360)
        return img, dict(fade=s.fades(t, 0.5, 0.0), grain=6)


class Title(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(80, 9)
        s.mv = MapView()

    def frame(s, t):
        img = map_plate()
        s.mv.draw(img, (20, 15, 0.21 - 0.01 * seg(t, 0, s.dur)), 0.25)
        s.dust.draw(img, t, 0.6)
        add_glow(img, W / 2, 520, 620, (70, 54, 30), 0.8 * sm(seg(t, 0, 2.0)))
        rise(img, "WHAT HAPPENS WHEN", "sans_m", 34, W / 2, 400, t, 0.3, CREAM, 1.0, 14, track=520)
        u = eo(seg(t, 0.7, 2.6))
        text(img, "A Country Goes Broke?", "disp", 124, W / 2, 520, GOLD, u, scale=lerp(1.06, 1.0, u))
        add_glow(img, lerp(500, 1420, seg(t, 1.2, 3.4)), 520, 260, (90, 70, 30), 0.6 * math.sin(math.pi * seg(t, 1.2, 3.4)))
        rule(img, W / 2 - 320, 625, W / 2 + 320, seg(t, 1.6, 2.8), GOLD_D)
        rise(img, "MONEYMIND  ·  EPISODE 02", "sans_m", 24, W / 2, 680, t, 2.2, MUTE, track=420)
        return img, dict(fade=s.fades(t, 0.6, 1.0), grain=6)


ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"]


class Chapter(Base):
    def __init__(s, n, title, dur=5.4, hook=None):
        super().__init__(dur, 0, dur, "")
        s.n, s.title, s.hook = n, title, hook
        s.dust = Dust(40, 20 + n)

    def frame(s, t):
        img = dark_plate(0.4).copy()
        s.dust.draw(img, t, 0.5)
        rise(img, ("CHAPTER " + ROMAN[s.n]) if s.n < 8 else "CONCLUSION", "sans_m", 26, W / 2, 420, t, 0.3, GOLD, track=400)
        rule(img, W / 2 - 220, 475, W / 2 + 220, seg(t, 0.6, 1.8), GOLD_D)
        rise(img, s.title, "corm", 92, W / 2, 555, t, 0.7, CREAM, 1.2, 20)
        if s.hook:
            rise(img, s.hook, "corm_i", 44, W / 2, 680, t, 1.7, GOLD_L, 1.0, 10)
        return img, dict(fade=s.fades(t, 0.7, 0.9), grain=6)


# ====================================================================== I. where does a country get its money
class Household(Base):
    def frame(s, t):
        img = paper(2)
        ink_text(img, "Where does the money come from?", "corm_i", 64, W / 2, 170, t, 0.4, INK, out=(s.P("Most people") - 0.4, s.P("Most people") + 0.2))
        t_you = s.P("Most people")
        a_you = win(t, t_you - 0.2, s.dur + 1)
        if a_you > 0:
            draw_icon(img, "house", 330, 330, 150, t, t_you, INK, 3)
            ink_text(img, "A HOUSEHOLD", "sans_m", 24, 330, 440, t, t_you + 0.2, INK, track=260)
            rows = (("EARN", "You earn", 620, GOLD_D), ("SPEND", "You spend", 520, INK), ("SAVE", "you save some", 100, GOLD_D))
            for k, (lab, ph, wv, c) in enumerate(rows):
                y = 560 + k * 110
                t0 = s.P(ph) - 0.2
                ink_text(img, lab, "sans_b", 26, 200, y, t, t0, INK, "lm", track=200)
                bar_w = wv * eo(seg(t, t0 + 0.1, t0 + 1.0))
                if bar_w > 1:
                    ImageDraw.Draw(img).rectangle([330, y - 22, 330 + bar_w, y + 22], fill=c)
        t_gov = s.P("Governments operate")
        if t > t_gov - 0.3:
            ImageDraw.Draw(img).line([(W / 2 + 40, 290), (W / 2 + 40, 940)], fill=mix(PAPER, INK, 0.35 * sm(seg(t, t_gov - 0.3, t_gov + 0.5))), width=2)
            draw_icon(img, "parliament", 1390, 330, 160, t, t_gov, INK, 3)
            ink_text(img, "A GOVERNMENT", "sans_m", 24, 1390, 440, t, t_gov + 0.2, INK, track=260)
            for k, (lab, wv, c) in enumerate((("COLLECTS", 600, GOLD_D), ("SPENDS", 700, INK), ("BORROWS", 160, RED))):
                y = 560 + k * 110
                t0 = t_gov + 0.8 + k * 0.6
                ink_text(img, lab, "sans_b", 26, 1060, y, t, t0, INK, "lm", track=200)
                bw = wv * 0.62 * eo(seg(t, t0 + 0.1, t0 + 1.0))
                if bw > 1:
                    ImageDraw.Draw(img).rectangle([1260, y - 22, 1260 + bw, y + 22], fill=c)
            ink_text(img, "The same basic idea.", "corm_i", 46, W / 2, 960, t, s.P("surprisingly familiar"), GOLD_D)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Taxes(Base):
    SRC = (("briefcase", "INCOME", "earn money"), ("basket", "PURCHASES", "purchase certain"), ("house", "PROPERTY", "own property"), ("shop", "BUSINESS", "run businesses"))
    DST = (("road", "ROADS", "for roads"), ("hospital", "HOSPITALS", "hospitals"), ("school", "SCHOOLS", "schools"), ("person", "PUBLIC WORKERS", "public workers"),
           ("bridge", "INFRASTRUCTURE", "infrastructure"))

    def frame(s, t):
        img = paper(3)
        d = ImageDraw.Draw(img)
        cx, cy = W / 2, 540
        t_tax = s.P("is taxes") - 0.3
        draw_icon(img, "parliament", cx, cy - 40, 220, t, t_tax, INK, 3)
        ink_text(img, "TAX REVENUE", "sans_b", 28, cx, cy + 110, t, t_tax + 0.3, GOLD_D, track=300)
        ink_text(img, "Taxes", "corm_i", 64, cx, 150, t, t_tax, INK)
        for k, (ic, lab, ph) in enumerate(s.SRC):
            y = 230 + k * 200
            t0 = s.P(ph) - 0.3
            draw_icon(img, ic, 260, y, 110, t, t0, INK, 3)
            ink_text(img, lab, "sans_m", 20, 260, y + 72, t, t0 + 0.2, INK, track=220)
            u = seg(t, t0 + 0.3, t0 + 1.0)
            if u > 0:
                dashed(img, [(340, y), (cx - 140, cy - 40)], mix(PAPER, INK, 0.4), 2, 10, 8, u)
                for j in range(3):
                    ph_ = ((t - t0) * 0.45 + j / 3) % 1
                    if t > t0 + 1.0:
                        put(img, icon("coin", 30, GOLD_D, 3), lerp(340, cx - 140, ph_), lerp(y, cy - 40, ph_), 0.9, "mm")
        t_out = s.P("That money helps")
        for k, (ic, lab, ph) in enumerate(s.DST):
            y = 170 + k * 175
            t0 = max(s.P(ph) - 0.3, t_out)
            draw_icon(img, ic, 1660, y, 100, t, t0, INK, 3)
            ink_text(img, lab, "sans_m", 20, 1660, y + 66, t, t0 + 0.2, INK, track=220)
            u = seg(t, t0 + 0.2, t0 + 0.9)
            if u > 0:
                dashed(img, [(cx + 140, cy - 40), (1580, y)], mix(PAPER, INK, 0.4), 2, 10, 8, u)
                for j in range(2):
                    ph_ = ((t - t0) * 0.45 + j / 2) % 1
                    if t > t0 + 0.9:
                        put(img, icon("coin", 30, GOLD_D, 3), lerp(cx + 140, 1580, ph_), lerp(cy - 40, y, ph_), 0.9, "mm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Deficit(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        base = 860
        xs, xr = 690, 1050
        t_more = s.P("spend more money")
        t_rev = s.P("Tax revenue is falling")
        sp = 380 + 120 * eo(seg(t, t_more, t_more + 1.5)) + 30 * eo(seg(t, s.P("still needs"), s.P("still needs") + 1.5))
        rv = 380 - 130 * eo(seg(t, t_rev - 0.5, t_rev + 1.5)) - 20 * eo(seg(t, s.P("Businesses are"), s.P("Businesses are") + 1))
        a = sm(seg(t, 0.2, 1.0))
        d.line([(520, base), (1400, base)], fill=GOLD_D, width=2)
        if a > 0:
            d.rectangle([xs, base - sp * a, xs + 180, base], fill=mix(CHAR, CREAM, 0.85))
            d.rectangle([xr, base - rv * a, xr + 180, base], fill=GOLD)
        stamp(img, "SPENDING", xs + 90, base + 40, t, 0.4, CREAM, 22, "mm", track=260)
        stamp(img, "REVENUE", xr + 90, base + 40, t, 0.6, GOLD_L, 22, "mm", track=260)
        ga = sm(seg(t, t_more + 0.6, t_more + 1.4))
        if ga > 0 and sp > rv + 4:
            ytop, ybot = base - sp, base - rv
            d.rectangle([xr, ytop, xr + 180, ybot], outline=RED_L, width=3)
            for yy in range(int(ytop) + 8, int(ybot), 14):
                d.line([(xr + 4, yy), (xr + 176, yy)], fill=mix(CHAR, RED_L, 0.35 * ga), width=1)
            text(img, "DEFICIT", "sans_b", 30, xr + 220, (ytop + ybot) / 2, RED_L, ga, "lm", track=260)
        stamp(img, "SOMETIMES BY CHOICE", 1400, 260, t, s.P("deliberately choose"), MUTE, 22, "rm", out=(s.P("Imagine a country") - 0.3, s.P("Imagine a country") + 0.3))
        red_stamp(img, "RECESSION", 500, 230, t, s.P("recession") - 0.1, 54, -6)
        tn = s.P("still needs")
        for k, (ic, lab) in enumerate((("hospital", "HEALTH"), ("school", "SCHOOLS"), ("road", "ROADS"))):
            draw_icon(img, ic, 290, 440 + k * 160, 100, t, tn + 0.3 * k, CREAM, 2)
            stamp(img, lab, 370, 440 + k * 160, t, tn + 0.3 * k + 0.2, CREAM, 18, "lm", track=200)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Bond(Base):
    def frame(s, t):
        img = dark_plate(0.4).copy()
        add_glow(img, W / 2, 520, 700, (80, 60, 32), 0.8)
        question(img, "So where does the extra money come from?", t, 0.3, 480, 64, out=(s.P("One answer") + 0.6, s.P("One answer") + 1.2))
        stamp(img, "BORROWING", W / 2, 600, t, s.P("is borrowing") - 0.1, GOLD, 34, "mm", out=(s.P("Governments borrow") + 0.2, s.P("Governments borrow") + 0.8), track=500)
        tb = s.P("by issuing bonds") - 0.2
        draw_bond(img, W / 2 + 120 * (1 - eo(seg(t, tb, tb + 1.4))), 560, t, tb, ["1,000", "5% A YEAR", "10 YEARS"], coupons=(s.P("usually with interest") - 0.2, 0.18))
        tp = s.P("promise investors")
        if t > tp - 0.3:
            for k in range(3):
                x = 1790
                y = 360 + k * 190
                draw_icon(img, "person", x, y, 110, t, tp + 0.2 * k, CREAM, 2)
                u = ((t - tp - 0.8 - 0.3 * k) * 0.6) % 1 if t > tp + 0.8 else -1
                if u >= 0:
                    put(img, icon("coin", 36, GOLD_L, 3), lerp(x - 70, 1500, u), lerp(y, 560, u), 1 - u, "mm")
            stamp(img, "INVESTORS", 1790, 920, t, tp + 0.4, CREAM, 20, "mm", track=260)
        stamp(img, "ILLUSTRATIVE TERMS", 120, 1010, t, tb + 1.0, MUTE, 16, "lm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Bridge(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.art = line_art(lambda d, ss, w: _bridge_big(d, ss, w), color=GOLD, width=3)

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        tb = s.P("build infrastructure") - 0.5
        reveal(img, s.art, seg(t, tb, tb + 3.0), "lr", 0.95)
        # timeline of yearly slices
        ty = s.P("spread the cost")
        d.line([(260, 820), (1660, 820)], fill=mix(CHAR, GOLD_D, sm(seg(t, ty - 1, ty))), width=2)
        for k in range(21):
            x = 260 + k * 70
            a = sm(seg(t, ty + 0.08 * k, ty + 0.08 * k + 0.4))
            if a > 0:
                d.rectangle([x - 22, 790, x + 22, 818], fill=mix(CHAR, GOLD, 0.8 * a))
            if k % 5 == 0:
                stamp(img, str(2025 + k), x, 860, t, ty + 0.08 * k, MUTE, 20, "mm")
        stamp(img, "THE COST, SPREAD ACROSS MANY YEARS", W / 2, 920, t, ty + 1.2, GOLD_L, 22, "mm", track=260, out=(s.P("The problem begins") - 0.3, s.P("The problem begins") + 0.3))
        # obligations stack
        to = s.P("every loan creates")
        fade_b = 1 - 0.7 * sm(seg(t, s.P("The problem begins"), s.P("The problem begins") + 1.0))
        if fade_b < 1:
            img = Image.blend(dark_plate(0.3), img, fade_b)
        for k in range(7):
            ta = to + 0.3 * k
            u = eo(seg(t, ta, ta + 0.5))
            if u > 0:
                put(img, icon("doc", 120, CREAM, 2), 1480 + (k % 2) * 20, 760 - k * 70 - 80 * (1 - u), u, "mm")
        rise(img, "Every loan creates an obligation.", "corm_i", 58, 780, 460, t, to, GOLD_L)
        tdis = s.P("don't disappear")
        rule(img, 520, 510, 1040, seg(t, tdis, tdis + 0.8), RED_L, 3)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


def _bridge_big(d, ss, w):
    S = ss
    y = 640
    d.line([(260 * S, y * S), (1660 * S, y * S)], fill=255, width=w)
    for x0, x1 in ((260, 960), (960, 1660)):
        d.arc([x0 * S, (y - 300) * S, x1 * S, (y + 300) * S], 180, 360, fill=255, width=w)
        for k in range(1, 14):
            x = x0 + k * (x1 - x0) / 14
            dx = (x - (x0 + x1) / 2) / ((x1 - x0) / 2)
            yy = y - 300 * math.sqrt(max(0, 1 - dx * dx))
            d.line([(x * S, yy * S), (x * S, y * S)], fill=255, width=max(1, w // 2))
    for x in (260, 960, 1660):
        d.line([(x * S, y * S), (x * S, (y + 150) * S)], fill=255, width=w)


# ====================================================================== II. when debt becomes a problem
class Shop(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        add_glow(img, 470, 560, 420, (80, 60, 32), 0.9)
        draw_icon(img, "shop", 470, 520, 440, t, 0.3, GOLD, 4)
        d.line([(200, 760), (740, 760)], fill=GOLD_D, width=3)
        # chart: sales + expenses
        x0, x1, yb = 980, 1760, 820
        d.line([(x0, yb), (x1, yb)], fill=GOLD_D, width=2)
        d.line([(x0, yb), (x0, 300)], fill=GOLD_D, width=2)
        tp, tf, te = s.P("everything looks promising"), s.P("sales fall"), s.P("expenses increase")
        n = 60
        sales = [yb - 120 - 300 * math.sin(math.pi * min(1, i / n * 0.95)) ** 0.8 * (1 if i < n * 0.55 else 1 - 0.9 * (i - n * 0.55) / (n * 0.45)) for i in range(n + 1)]
        us = seg(t, tp - 0.5, tf + 1.5)
        k = int(n * us)
        if k > 1:
            pts = [(lerp(x0, x1, i / n), sales[i]) for i in range(k + 1)]
            d.line(pts, fill=GOLD_L, width=4)
            text(img, "SALES", "sans_m", 20, pts[-1][0] + 12, pts[-1][1], GOLD_L, 1, "lm", track=200)
        ue = seg(t, te - 0.3, te + 2.0)
        k = int(n * ue)
        if k > 1:
            pts = [(lerp(x0, x1, (n * 0.5 + i * 0.5) / n), yb - 200 - 2.6 * i) for i in range(k + 1)]
            d.line(pts, fill=RED_L, width=4)
            text(img, "COSTS", "sans_m", 20, pts[-1][0] + 12, pts[-1][1], RED_L, 1, "lm", track=200)
        ti = s.P("interest on your loans")
        for j in range(6):
            ta = ti + 0.45 * j
            u = eo(seg(t, ta, ta + 0.6))
            if u > 0:
                put(img, icon("envelope", 110, CREAM, 2), 330 + (j % 3) * 30 + j * 12, 820 - j * 26 - 300 * (1 - u), u, "mm")
        stamp(img, "INTEREST DUE", 340, 940, t, ti + 0.4, CREAM, 22, "mm", track=260)
        red_stamp(img, "OVERDUE", 470, 380, t, s.P("Eventually") + 0.8, 58, -8)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


def gauge(img, cx, cy, r, val, label, color, a=1.0):
    """val in [0,1] left→right."""
    if a <= 0:
        return
    d = ImageDraw.Draw(img)
    c = mix(CHAR, GOLD_D, a)
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=c, width=4)
    for k in range(11):
        ang = math.pi + k * math.pi / 10
        d.line([(cx + math.cos(ang) * r * 0.86, cy + math.sin(ang) * r * 0.86), (cx + math.cos(ang) * r, cy + math.sin(ang) * r)], fill=c, width=2)
    ang = math.pi + val * math.pi
    d.line([(cx, cy), (cx + math.cos(ang) * r * 0.8, cy + math.sin(ang) * r * 0.8)], fill=mix(CHAR, color, a), width=6)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=mix(CHAR, color, a))
    text(img, label, "sans_m", 22, cx, cy + 50, CREAM, a, track=240)


class Gauges(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        G = (("GROWTH", "may slow down", 0.7, 0.2, RED_L), ("TAX REVENUE", "Tax revenue may", 0.65, 0.25, RED_L), ("INTEREST RATES", "Interest rates", 0.25, 0.85, RED_L))
        for k, (lab, ph, v0, v1, c) in enumerate(G):
            t0 = s.P(ph)
            a = sm(seg(t, 0.3 + 0.3 * k, 1.2 + 0.3 * k))
            v = lerp(v0, v1, eio(seg(t, t0, t0 + 1.4)))
            gauge(img, 480 + k * 480, 470, 190, v, lab, GOLD_L if v == v0 else c, a)
        te = s.P("extremely expensive") - 0.8
        u = eo(seg(t, s.P("And loans") - 0.2, te + 1.5))
        if u > 0:
            d = ImageDraw.Draw(img)
            d.rectangle([480 - 100, 760, 480 - 100 + 1060 * u, 820], fill=RED)
            text(img, "THE COST OF INTEREST", "sans_b", 24, 380, 730, CREAM, sm(seg(t, s.P("And loans"), s.P("And loans") + 0.6)), "lm", track=260)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Scale(Base):
    def frame(s, t):
        img = paper(5)
        d = ImageDraw.Draw(img)
        tl = s.P("Then its currency loses")
        rate = 1 + 2 * eio(seg(t, tl, tl + 3.0))
        tilt = 0.12 * eio(seg(t, tl + 0.5, tl + 3.5))
        cx, cy = W / 2, 470
        a = sm(seg(t, 0.2, 1.0))
        # stand
        d.line([(cx, cy), (cx, 880)], fill=mix(PAPER, INK, a), width=6)
        d.polygon([(cx - 120, 900), (cx + 120, 900), (cx, 860)], outline=mix(PAPER, INK, a), width=4)
        L = 560
        lx, ly = cx - L * math.cos(tilt), cy + L * math.sin(tilt)
        rx, ry = cx + L * math.cos(tilt), cy - L * math.sin(tilt)
        lx, ly, rx, ry = cx - L * math.cos(tilt), cy - L * math.sin(-tilt) + 0, cx + L * math.cos(tilt), cy - L * math.sin(tilt) * -1
        # beam goes down on the right (local currency side heavier)
        lx, ly = cx - L * math.cos(tilt), cy - L * math.sin(tilt)
        rx, ry = cx + L * math.cos(tilt), cy + L * math.sin(tilt)
        d.line([(lx, ly), (rx, ry)], fill=mix(PAPER, INK, a), width=6)
        for px, py in ((lx, ly), (rx, ry)):
            d.line([(px, py), (px - 150, py + 200)], fill=mix(PAPER, INK, a), width=2)
            d.line([(px, py), (px + 150, py + 200)], fill=mix(PAPER, INK, a), width=2)
            d.arc([px - 170, py + 140, px + 170, py + 260], 0, 180, fill=mix(PAPER, INK, a), width=4)
        # left: dollar debt, constant
        td = s.P("US dollars") - 0.3
        for k in range(3):
            put(img, icon("note", 140, GOLD_D, 3), lx - 80 + k * 80, ly + 175 - (k % 2) * 30, sm(seg(t, td + 0.2 * k, td + 0.2 * k + 0.6)), "mm")
        ink_text(img, "DEBT IN DOLLARS", "sans_b", 24, lx, ly + 300, t, td, INK, track=220)
        ink_text(img, "$1 BILLION", "disp", 46, lx, ly + 350, t, td + 0.3, GOLD_D)
        # right: local currency needed, grows with the rate
        tb = s.P("borrowed billions") - 0.3
        nloc = int(round(3 * rate)) if t > tb else 0
        for k in range(nloc):
            put(img, icon("note", 120, INK, 2), rx - 120 + (k % 4) * 80, ry + 185 - (k // 4) * 38, sm(seg(t, tb + 0.2 * min(k, 3), tb + 0.6 + 0.2 * min(k, 3))), "mm")
        ink_text(img, "COST IN LOCAL CURRENCY", "sans_b", 24, rx, ry + 300, t, tb, INK, track=220)
        if t > tb:
            text(img, "%.0f BILLION" % rate if rate < 2.99 else "3 BILLION", "disp", 46, rx, ry + 350, RED if rate > 1.2 else INK, sm(seg(t, tb + 0.3, tb + 1.0)))
        # exchange rate panel
        if t > tb:
            ra = sm(seg(t, tb, tb + 0.8))
            text(img, "EXCHANGE RATE", "sans_m", 22, cx, 150, INK, ra, track=300)
            text(img, "$1  =  %.1f  local" % rate, "disp", 50, cx, 205, RED if rate > 1.2 else INK, ra)
        ink_text(img, "Same debt.  Heavier burden.", "corm_i", 56, cx, 990, t, s.P("But the burden"), GOLD_D)
        ink_text(img, "ILLUSTRATION", "sans_m", 16, 110, 1020, t, 1.0, INK, "lm", track=300)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Lenders(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        add_glow(img, W / 2, 620, 600, (70, 52, 28), 0.8)
        # long table in perspective
        a = sm(seg(t, 0.2, 1.2))
        d.polygon([(380, 760), (1540, 760), (1300, 620), (620, 620)], outline=mix(CHAR, GOLD_D, a), width=3)
        for k in range(6):
            x = 470 + k * 196
            draw_icon(img, "person", x, 560, 140, t, 0.3 + 0.15 * k, mix(GOLD, CREAM, 0.3), 2, 0.9)
            tq = s.P("uncomfortable question") + 0.12 * k
            if t > tq:
                text(img, "?", "disp", 54, x, 440 - 6 * math.sin(t * 2 + k), RED_L, sm(seg(t, tq, tq + 0.5)))
        stamp(img, "LENDERS", W / 2, 840, t, 0.8, MUTE, 22, "mm", track=400)
        rise(img, "A much bigger crisis", "corm_i", 52, W / 2, 200, t, s.P("a much bigger crisis") - 0.4, CREAM, out=(s.P("Will this") - 0.6, s.P("Will this") - 0.1))
        question(img, "Will this government actually be able to repay us?", t, s.P("Will this") - 0.2, 220, 62)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Wall(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        # left: borrowing cost rising
        x0, x1, yb, yt = 180, 860, 820, 300
        a = sm(seg(t, 0.2, 1.0))
        d.line([(x0, yb), (x1, yb)], fill=mix(CHAR, GOLD_D, a), width=2)
        d.line([(x0, yb), (x0, yt)], fill=mix(CHAR, GOLD_D, a), width=2)
        stamp(img, "BORROWING COST", x0, yt - 40, t, 0.4, CREAM, 22, "lm", track=240)
        th = s.P("demand higher")
        u = seg(t, 0.5, th + 2.5)
        n = 50
        k = int(n * u)
        if k > 1:
            pts = [(lerp(x0, x1, i / n), yb - 60 - 380 * (i / n) ** 3 * (1 if t > th else 0.3) - 8 * math.sin(i * 1.3)) for i in range(k + 1)]
            d.line(pts, fill=RED_L if t > th else GOLD_L, width=4)
        # right: refinancing wall
        stamp(img, "LOANS COMING DUE", 1080, yt - 40, t, 0.6, CREAM, 22, "lm", track=240)
        hs = [120, 180, 260, 210, 300, 240]
        tr = s.P("refuse to lend")
        trf = s.P("refinance existing")
        for j, hh in enumerate(hs):
            xx = 1080 + j * 120
            ua = eo(seg(t, 0.8 + 0.15 * j, 1.6 + 0.15 * j))
            d.rectangle([xx, yb - hh * ua, xx + 80, yb], fill=mix(CHAR, CREAM, 0.75))
            stamp(img, str(2026 + j), xx + 40, yb + 30, t, 0.8 + 0.15 * j, MUTE, 18, "mm")
            # new loans cover the bar (until lenders refuse)
            cov = eo(seg(t, trf + 0.15 * j, trf + 0.6 + 0.15 * j)) * (1 if j < 2 or t < tr else 0)
            if j < 2:
                cov = eo(seg(t, 1.6 + 0.2 * j, 2.4 + 0.2 * j))
            if cov > 0:
                d.rectangle([xx, yb - hh * cov, xx + 80, yb], fill=GOLD)
            if j >= 2 and t > tr + 0.3 * (j - 2):
                xa = sm(seg(t, tr + 0.3 * (j - 2), tr + 0.3 * (j - 2) + 0.4))
                d.line([(xx + 10, yb - hh - 50), (xx + 70, yb - hh - 10)], fill=mix(CHAR, RED_L, xa), width=5)
                d.line([(xx + 70, yb - hh - 50), (xx + 10, yb - hh - 10)], fill=mix(CHAR, RED_L, xa), width=5)
        stamp(img, "NEW LOANS PAY OLD ONES", 1080, yb + 80, t, 1.8, GOLD_L, 20, "lm", track=220)
        tw = s.P("withdraw their")
        for j in range(10):
            u = seg(t, tw + 0.1 * j, tw + 1.6 + 0.1 * j)
            if 0 < u < 1:
                put(img, icon("coin", 34, GOLD_L, 3), 1400 + 260 * u + 20 * math.sin(j), 500 - 300 * u + j * 15, 1 - u, "mm")
        tc = s.P("a crisis of confidence")
        if t > s.P("This is how") - 0.4:
            img = Image.blend(img, Image.new("RGB", (W, H), (10, 10, 9)), 0.75 * sm(seg(t, s.P("This is how") - 0.4, s.P("This is how") + 0.6)))
            rise(img, "A CRISIS OF CONFIDENCE", "disp", 84, W / 2, H / 2, t, tc - 0.2, GOLD, 1.0, 16, track=80)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


# ====================================================================== III. when the world stops trusting you
class Trust(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(60, 12, (700, 380, 1220, 480))

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        tc = s.P("If confidence disappears")
        tl = s.P("Imagine a country")
        a1 = 1 - sm(seg(t, tl - 0.4, tl + 0.4))
        if a1 > 0:
            draw_icon(img, "person", 640, 440, 200, t, 0.3, CREAM, 2, a1)
            draw_icon(img, "parliament", 1280, 440, 220, t, 0.6, GOLD, 3, a1)
            stamp(img, "LENDER", 640, 580, t, 0.6, CREAM, 22, "mm", track=300)
            stamp(img, "GOVERNMENT", 1280, 580, t, 0.9, GOLD_L, 22, "mm", track=300)
            # the line of trust, which breaks into dust
            ua = sm(seg(t, 0.8, 1.8)) * (1 - sm(seg(t, tc, tc + 1.0))) * a1
            if ua > 0:
                d.line([(760, 430), (1160, 430)], fill=mix(CHAR, GOLD_L, ua), width=4)
                text(img, "TRUST", "sans_b", 26, W / 2, 395, GOLD_L, ua, track=400)
            if t > tc:
                s.dust.draw(img, t, (1 - sm(seg(t, tc + 1.0, tc + 3.0))) * a1)
            rise(img, "Money depends on trust.", "corm_i", 60, W / 2, 780, t, 0.4, GOLD_L, out=(tl - 0.6, tl))
        if t > tl - 0.4:
            # calendar with the old loan due date
            ca = sm(seg(t, tl - 0.2, tl + 0.6))
            cx, cy = 600, 520
            d.rectangle([cx - 190, cy - 210, cx + 190, cy + 210], fill=mix(CHAR, PAPER, 0.92 * ca))
            d.rectangle([cx - 190, cy - 210, cx + 190, cy - 140], fill=mix(CHAR, INK, ca))
            text(img, "LOAN DUE", "sans_b", 28, cx, cy - 175, CREAM, ca, track=300)
            for r in range(5):
                for c in range(7):
                    xx, yy = cx - 160 + c * 53, cy - 100 + r * 60
                    text(img, str(1 + r * 7 + c) if 1 + r * 7 + c <= 31 else "", "sans", 22, xx + 10, yy + 20, INK, ca)
            tcir = s.P("repay an older loan")
            u = seg(t, tcir, tcir + 1.0)
            if u > 0:
                d.arc([cx - 160 + 4 * 53 - 12, cy - 100 + 3 * 60 - 6, cx - 160 + 4 * 53 + 44, cy - 100 + 3 * 60 + 46], -90, -90 + 360 * eo(u), fill=RED_L, width=4)
            for k, (lab, ph) in enumerate((("BILLS TO PAY", "bills to pay"), ("PUBLIC SERVICES", "public services"), ("DEBT PAYMENTS DUE", "debt payments"))):
                t0 = s.P(ph) - 0.4
                u = eo(seg(t, t0, t0 + 0.6))
                if u > 0:
                    y = 760 - k * 130
                    d.rectangle([1060, y - 48 - 40 * (1 - u), 1640, y + 48 - 40 * (1 - u)], fill=mix(CHAR, CHAR2, u), outline=mix(CHAR, GOLD_D, u), width=2)
                    text(img, lab, "sans_b", 30, 1350, y - 40 * (1 - u), CREAM if k < 2 else RED_L, u, track=260)
            stamp(img, "NO NEW LENDERS", 600, 800, t, s.P("no longer want") + 0.2, RED_L, 24, "mm", track=300)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Options(Base):
    CARDS = (("RAISE TAXES", "doc", "raise taxes"), ("CUT SPENDING", "briefcase", "Reduce spending"), ("SELL ASSETS", "bank", "Sell assets"),
             ("NEGOTIATE", "chair", "Negotiate"), ("SEEK HELP", "globe", "seek financial"))

    def frame(s, t):
        img = dark_plate(0.4).copy()
        add_glow(img, W / 2, 540, 760, (84, 62, 32), 0.9)
        tn = s.P("But sometimes")
        dim = 1 - 0.45 * sm(seg(t, tn + 0.5, tn + 1.5))
        for k, (lab, ic, ph) in enumerate(s.CARDS):
            t0 = s.P(ph) - 0.4
            u = eo(seg(t, t0, t0 + 0.7))
            if u <= 0:
                continue
            x = 300 + k * 330
            y = 520 - 500 * (1 - u)
            rot = (k - 2) * 2.5 * (1 - 0.5 * u)
            card = Image.new("RGBA", (270, 380), (0, 0, 0, 0))
            cd = ImageDraw.Draw(card)
            cd.rounded_rectangle([0, 0, 269, 379], radius=14, fill=mix(PAPER, CHAR, 1 - dim) + (255,), outline=GOLD_D + (255,), width=3)
            card.alpha_composite(icon(ic, 130, INK, 3), (70, 70))
            f = fnt("sans_b", 22)
            cd.text((135, 290), lab, font=f, fill=INK + (255,), anchor="mm")
            card = card.rotate(rot, expand=True, resample=Image.BICUBIC)
            put(img, card, x, y, 1.0, "mm")
        red_stamp(img, "NOT ENOUGH", W / 2, 540, t, s.P("none of these") + 0.4, 88, -7)
        rise(img, "DEFAULT", "disp", 72, W / 2, 900, t, s.P("prevent a default") + 0.1, RED_L, track=200)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Define(Base):
    def frame(s, t):
        img = paper(6)
        d = ImageDraw.Draw(img)
        ink_text(img, "sov·er·eign de·fault", "disp", 92, 260, 250, t, 0.2, INK, "lm")
        ink_text(img, "noun", "corm_i", 44, 262, 335, t, 0.6, GOLD_D, "lm")
        dfn = "When a government fails to meet its debt obligations on the agreed terms."
        para(img, dfn, "corm", 54, 260, 440, t, s.P("fails to meet") - 0.8, INK, 1400, 1.25, 0.3, "lm")
        items = (("A missed interest payment", "missed interest"), ("A missed repayment of the amount borrowed", "missed principal"), ("Another breach of the contract", "another failure"))
        for k, (lab, ph) in enumerate(items):
            t0 = s.P(ph) - 0.3
            y = 640 + k * 100
            a = sm(seg(t, t0, t0 + 0.6))
            if a > 0:
                d.rectangle([262, y - 22, 306, y + 22], outline=mix(PAPER, INK, a), width=3)
                u = seg(t, t0 + 0.4, t0 + 0.8)
                if u > 0:
                    d.line([(268, y), (282, y + 14), (282 + 26 * eo(u), y + 14 - 38 * eo(u))], fill=RED, width=5)
            ink_text(img, lab, "serif", 44, 340, y, t, t0, INK, "lm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Court(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        tn = s.P("There is no international")
        tg = s.P("Instead, the government")
        a = 1 - sm(seg(t, tg - 0.3, tg + 0.6))
        if a > 0:
            draw_icon(img, "bank", 560, 440, 280, t, 0.3, CREAM, 3, a)
            stamp(img, "A COMPANY", 560, 640, t, 0.5, CREAM, 24, "mm", track=300, out=(tg - 0.3, tg + 0.3))
            stamp(img, "BANKRUPTCY COURT", 560, 690, t, s.P("bankruptcy court") - 0.3, MUTE, 20, "mm", track=260, out=(tg - 0.3, tg + 0.3))
            tj = s.P("a judge")
            ang = -35 + 45 * (math.exp(-((t - tj - 0.5) * 6) ** 2)) if t > tj else -35
            g = icon("gavel", 160, GOLD_L, 3).rotate(ang + 35, resample=Image.BICUBIC, expand=True)
            put(img, g, 760, 330, a * sm(seg(t, tj - 0.4, tj + 0.2)), "mm")
            draw_icon(img, "globe", 1360, 440, 280, t, s.P("a country cannot") - 0.2, GOLD, 3, a)
            stamp(img, "A COUNTRY", 1360, 640, t, s.P("a country cannot"), GOLD_L, 24, "mm", track=300, out=(tg - 0.3, tg + 0.3))
            if t > tn - 0.3:
                ua = sm(seg(t, tn - 0.3, tn + 0.4)) * a
                d.rectangle([1360 - 300, 700, 1360 + 300, 790], outline=mix(CHAR, RED_L, ua), width=3)
                text(img, "NO INTERNATIONAL BANKRUPTCY COURT", "sans_b", 22, 1360, 745, RED_L, ua, track=200)
        if t > tg - 0.3:
            ta = sm(seg(t, tg - 0.3, tg + 0.8))
            cx, cy = W / 2, 520
            d.ellipse([cx - 260, cy - 160, cx + 260, cy + 160], outline=mix(CHAR, GOLD, ta), width=4)
            draw_icon(img, "parliament", cx, cy + 250, 120, t, tg, GOLD_L, 3, ta)
            for k in range(5):
                ang = math.pi + 0.3 + k * (math.pi - 0.6) / 4
                draw_icon(img, "person", cx + math.cos(ang) * 360, cy + math.sin(ang) * 230, 100, t, tg + 0.3 + 0.15 * k, CREAM, 2, ta)
            stamp(img, "CREDITORS", cx, 170, t, tg + 0.8, CREAM, 22, "mm", track=400)
            stamp(img, "NEGOTIATION", cx, cy, t, tg + 1.2, GOLD_L, 28, "mm", track=400)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Restructure(Base):
    def frame(s, t):
        img = dark_plate(0.4).copy()
        add_glow(img, W / 2, 540, 700, (80, 60, 32), 0.8)
        te, tr, tl = s.P("extending repayment"), s.P("reducing interest"), s.P("accept less")
        th = s.P("And history gives")
        out = sm(seg(t, th - 0.2, th + 1.2))
        draw_bond(img, W / 2 - 900 * out, 560, t, 0.1, ["1,000", "5% A YEAR", "10 YEARS"],
                  edits=[(2, "20 YEARS", te + 0.4), (1, "2% A YEAR", tr + 0.4), (0, "700", tl + 0.4)], alpha=1 - out)
        if t > tl + 1.0:
            text(img, "HAIRCUT", "sans_b", 22, W / 2 - 900 * out - 105, 486, RED_L, sm(seg(t, tl + 1.0, tl + 1.6)) * (1 - out), "mm", track=300)
        rise(img, "DEBT RESTRUCTURING", "disp", 64, W / 2, 140, t, s.P("This process is called") + 0.3, GOLD, track=120, out=(th - 0.2, th + 0.6))
        rise(img, "History gives us some very real examples.", "corm_i", 60, W / 2, H / 2, t, th + 0.4, GOLD_L)
        stamp(img, "ILLUSTRATIVE TERMS", 120, 1010, t, 1.0, MUTE, 16, "lm", out=(th - 0.2, th + 0.6))
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)
