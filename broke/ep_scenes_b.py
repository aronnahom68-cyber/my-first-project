"""Episode 02 scenes: chapters IV-VIII, end card, credits."""
from ep_scenes_a import *

BA = (-58.38, -34.60)
COLOMBO = (79.86, 6.93)
ATHENS = (23.73, 37.98)


def card(img, lines, x, y, t, t0, w=760, out=None, accent=GOLD, anchor="l"):
    """Dated archive card on the dark background: first line = date (gold), rest = headline (cream serif)."""
    u = eo(seg(t, t0, t0 + 0.7))
    a = u * (1 if out is None else 1 - sm(seg(t, out[0], out[1])))
    if a <= 0.01:
        return
    d = ImageDraw.Draw(img)
    hl = wrap(lines[1], "corm_b", 46, w - 60)
    h = 90 + len(hl) * 54
    x0 = x if anchor == "l" else x - w
    x0 += -40 * (1 - u)
    base = img.crop((int(x0), int(y), int(x0 + w), int(y + h)))
    panel = Image.blend(base, Image.new("RGB", base.size, (12, 12, 11)), 0.82 * a)
    img.paste(panel, (int(x0), int(y)))
    d.line([(x0, y), (x0, y + h)], fill=mix(CHAR, accent, a), width=5)
    text(img, lines[0], "sans_m", 22, x0 + 30, y + 40, accent, a, "lm", track=240)
    for k, ln in enumerate(hl):
        text(img, ln, "corm_b", 46, x0 + 30, y + 92 + k * 54, CREAM, a, "lm")


_ill = {}


def illustration(kind, seed=0):
    """Engraved-look illustrated plate (night skyline, backlit crowd) used where no archive photo is available."""
    k = (kind, seed)
    if k in _ill:
        return _ill[k]
    Wi, Hi = int(W * 1.2), int(H * 1.2)
    r = np.random.default_rng(seed + 11)
    yy = np.linspace(0, 1, Hi)[:, None, None]
    sky = np.array([16, 15, 13], np.float32) * (1 - yy) + np.array([58, 44, 26], np.float32) * yy
    im = Image.fromarray(np.broadcast_to(sky, (Hi, Wi, 3)).astype(np.uint8))
    add_glow(im, Wi / 2, Hi * 0.62, Wi * 0.45, (150, 105, 50), 0.8)
    d = ImageDraw.Draw(im)
    horizon = Hi * (0.70 if kind == "crowd" else 0.78)
    # skyline: two depth layers of buildings with lit windows
    for layer, (shade, hmin, hmax, wmin, wmax) in enumerate(((34, 180, 520, 90, 220), (22, 120, 380, 120, 260))):
        x = -40.0
        while x < Wi:
            bw = r.uniform(wmin, wmax)
            bh = r.uniform(hmin, hmax) * (1.25 if kind == "building" and abs(x - Wi / 2) < 300 else 1)
            top = horizon - bh + layer * 60
            col = (shade + 4, shade + 2, shade)
            d.rectangle([x, top, x + bw - 6, Hi], fill=col)
            if r.random() < 0.25:
                d.rectangle([x + bw * 0.35, top - 40, x + bw * 0.45, top], fill=col)
            for wy in np.arange(top + 24, horizon + layer * 60 - 10, 30):
                for wx in np.arange(x + 14, x + bw - 20, 26):
                    if r.random() < (0.22 if layer else 0.12):
                        c = (int(200 * r.uniform(0.6, 1)), int(150 * r.uniform(0.6, 1)), 70)
                        d.rectangle([wx, wy, wx + 9, wy + 13], fill=c)
            x += bw
    d.rectangle([0, horizon + 60, Wi, Hi], fill=(18, 16, 14))
    if kind == "building":
        # a classical facade, centred: steps, columns, pediment
        cx, by = Wi / 2, horizon + 60
        d.rectangle([cx - 470, by - 40, cx + 470, by], fill=(44, 40, 34))
        d.rectangle([cx - 420, by - 380, cx + 420, by - 40], fill=(30, 28, 25))
        for k2 in range(8):
            xx = cx - 380 + k2 * 108
            d.rectangle([xx, by - 360, xx + 40, by - 40], fill=(70, 60, 46))
        d.polygon([(cx - 460, by - 380), (cx + 460, by - 380), (cx, by - 520)], fill=(40, 36, 31))
        add_glow(im, cx, by - 200, 420, (170, 120, 55), 0.45)
    if kind == "crowd":
        # backlit crowd silhouettes in three depth rows; a few raised placards
        for row, (sz, y0, n) in enumerate(((70, horizon + 40, 46), (100, horizon + 140, 34), (150, horizon + 290, 22))):
            for j in range(n):
                cx = (j + r.uniform(-0.3, 0.3)) * Wi / (n - 1)
                hs = sz * r.uniform(0.85, 1.1)
                cy = y0 + r.uniform(-12, 12)
                c = (10 + row * 2, 9 + row * 2, 8 + row * 2)
                d.ellipse([cx - hs * 0.22, cy - hs * 0.95, cx + hs * 0.22, cy - hs * 0.5], fill=c)
                d.rounded_rectangle([cx - hs * 0.42, cy - hs * 0.5, cx + hs * 0.42, cy + hs * 1.4], radius=hs * 0.3, fill=c)
                if r.random() < 0.12:
                    d.line([(cx + hs * 0.3, cy - hs * 0.4), (cx + hs * 0.3, cy - hs * 1.9)], fill=c, width=max(3, int(hs * 0.06)))
                    d.rectangle([cx - hs * 0.2, cy - hs * 2.5, cx + hs * 0.8, cy - hs * 1.8], fill=(46, 40, 32))
    im = Image.blend(im, Image.new("RGB", im.size, (10, 9, 8)), 0.15)
    _ill[k] = im
    return im


def photo_or_people(img, key, t, t0, t1, z0=1.04, z1=1.12, p0=(0.5, 0.5), p1=(0.5, 0.48), caption=None, dim=0.0, kind="crowd"):
    """Archive photo if available, otherwise an illustrated plate (captioned as an illustration)."""
    if has_photo(key):
        return full_photo(img, key, t, t0, t1, z0=z0, z1=z1, p0=p0, p1=p1, caption=caption, dim=dim)
    if t < t0 - 0.01 or t > t1 + 0.01:
        return img, 0.0
    a = sm(seg(t, t0, t0 + 0.8)) * (1 - sm(seg(t, t1 - 0.8, t1)))
    if a <= 0:
        return img, 0.0
    fr = cam(illustration(kind, sum(map(ord, key)) % 7), t - t0, t1 - t0, z0, z1, p0[0], p0[1], p1[0], p1[1])
    if dim:
        fr = Image.blend(fr, Image.new("RGB", (W, H), (8, 8, 7)), dim)
    img = Image.blend(img, fr, a)
    if caption:
        text(img, caption + "  ·  ILLUSTRATION", "sans_m", 22, 110, H - 110, CREAM, a * 0.85, "lm", track=220)
    return img, a


# ====================================================================== IV. when the crisis becomes real
class Argentina(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.mv = MapView({"ARG": (GOLD_L, 1.0)}, 0.28)

    def frame(s, t):
        img = map_plate()
        u = eio(seg(t, 0.0, 5.0))
        view = (lerp(-30, -63, u), lerp(5, -36, u), lerp(0.16, 0.028, u))
        s.mv.draw(img, view, 1.0, hl_alpha=sm(seg(t, 1.0, 2.5)))
        bx, by = s.mv.xy(*BA, view)
        pa = sm(seg(t, 3.5, 4.5))
        if pa > 0:
            pul = (t * 0.8) % 1
            add_glow(img, bx, by, 30 + 50 * pul, GOLD, pa * (1 - pul))
            add_glow(img, bx, by, 14, (255, 230, 170), pa)
            text(img, "BUENOS AIRES", "sans_b", 26, bx + 30, by, CREAM, pa, "lm", track=300)
        stamp(img, "ARGENTINA", 140, 140, t, 1.2, GOLD, 30, track=500)
        stamp(img, "END OF 2001", 140, 190, t, s.P("At the end of 2001"), CREAM, 24, track=300)
        tc = s.P("The country had been")
        if has_photo("ar_city"):
            img, a = photo_or_people(img, "ar_city", t, tc - 0.4, s.dur + 1, z0=1.05, z1=1.15, p0=(0.4, 0.5), p1=(0.6, 0.5), caption="BUENOS AIRES  ·  2009")
        if t > tc:
            for k, (lab, ph) in enumerate((("RECESSION", "recession"), ("DEBT PROBLEMS", "debt problems"))):
                stamp(img, lab, 140 + k * 300, 250, t, s.P(ph) - 0.2, GOLD_L, 26, track=300)
            tm = s.P("a monetary system")
            card(img, ("1991 – 2002  ·  THE CONVERTIBILITY SYSTEM", "One peso, fixed at one US dollar"), 1140, 640, t, tm - 0.2, 680)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Corralito(Base):
    def frame(s, t):
        img = dark_plate(0.2).copy()
        img, a = photo_or_people(img, "ar_saqueos", t, 0.0, s.dur + 1, z0=1.04, z1=1.16, p0=(0.5, 0.55), p1=(0.45, 0.45), dim=0.35,
                                 caption="BUENOS AIRES  ·  20 DECEMBER 2001")
        td, tw = s.P("The government defaulted"), s.P("restrictions on bank")
        card(img, ("LATE DECEMBER 2001", "Argentina stops paying much of its debt"), 110, 140, t, td - 0.2, 820, out=(tw - 0.6, tw - 0.1))
        card(img, ("DECEMBER 2001  ·  “EL CORRALITO”", "Cash withdrawals from banks are restricted"), 110, 140, t, tw - 0.2, 820)
        card(img, ("JANUARY 2002", "The peso’s fixed link to the dollar ends"), 110, 480, t, tw + 2.0, 820)
        stamp(img, "BANKS UNDER PRESSURE", 1810, 140, t, s.P("Banks faced") - 0.2, GOLD_L, 22, "rm", track=260)
        stamp(img, "SAVINGS AT RISK", 1810, 190, t, s.P("People worried") - 0.2, GOLD_L, 22, "rm", track=260)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class ArgPeople(Base):
    SHOTS = (("ar_corralito1", "access their own money", "PROTEST AGAINST THE CORRALITO  ·  BUENOS AIRES, FEBRUARY 2002", -2),
             ("ar_corralito2", "keep their businesses", "PROTEST AGAINST THE CORRALITO  ·  BUENOS AIRES, FEBRUARY 2002", 2),
             ("ar_corralito3", "whether their savings", "PROTEST AGAINST THE CORRALITO  ·  BUENOS AIRES, FEBRUARY 2002", -1.5))

    def frame(s, t):
        img = dark_plate(0.3).copy()
        add_glow(img, W / 2, 520, 700, (70, 52, 28), 0.7)
        rise(img, "Not an argument about bonds.", "corm_i", 64, W / 2, H / 2, t, 0.4, GOLD_L, out=(s.P("It was about") - 0.5, s.P("It was about")))
        avail = [sh for sh in s.SHOTS if has_photo(sh[0])]
        tv = s.P("The crisis showed")
        for k, (key, ph, cap, rot) in enumerate(s.SHOTS):
            t0 = s.P(ph) - 0.6
            t1 = s.P(s.SHOTS[k + 1][1]) - 0.2 if k + 1 < len(s.SHOTS) else tv + 0.3
            if has_photo(key):
                img, _ = print_photo(img, key, t, t0, t1, W / 2, 500, 700, cap, 0.5, rot)
            else:
                img, _ = photo_or_people(img, key, t, t0, t1, caption=cap)
        # the peso's value drains
        if t > tv - 0.3:
            a = sm(seg(t, tv - 0.3, tv + 0.5))
            img = Image.blend(img, dark_plate(0.3), a)
            u = eio(seg(t, tv + 0.6, tv + 4.0))
            v = 1.0 - 0.7 * u
            put(img, note(560, mix(GOLD, (110, 104, 94), round(u * 12) / 12), "1", "O N E   P E S O"), 620, 520, a, "mm")
            text(img, "ONE PESO, IN US DOLLARS", "sans_m", 22, 1300, 400, CREAM, a, "mm", track=260)
            text(img, "$%.2f" % v if u < 0.98 else "$0.30", "disp", 110, 1300, 510, RED_L if u > 0.1 else GOLD_L, a)
            stamp(img, "THE PESO LOST ABOUT TWO-THIRDS OF ITS VALUE IN 2002", W / 2, 860, t, tv + 2.5, GOLD_L, 24, "mm", track=200)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Flight(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.mv = MapView({"ARG": (GOLD_L, 1.0), "LKA": (GOLD_L, 1.0)}, 0.3)

    def frame(s, t):
        img = map_plate()
        u = eio(seg(t, 0, s.dur))
        view = (lerp(-10, 30, u), -10, lerp(0.15, 0.13, u))
        tl = s.P("Sri Lanka")
        s.mv.hl = {"ARG": (GOLD_L, 1 - 0.7 * sm(seg(t, 3, 6))), "LKA": (GOLD_L, sm(seg(t, tl - 1.5, tl)))}
        s.mv.draw(img, view, 0.9)
        p0 = s.mv.xy(*BA, view)
        p1 = s.mv.xy(*COLOMBO, view)
        ua = seg(t, 1.0, tl)
        pts = []
        for i in range(61):
            q = i / 60
            x = lerp(p0[0], p1[0], q)
            y = lerp(p0[1], p1[1], q) - math.sin(math.pi * q) * 260
            pts.append((x, y))
        if ua > 0:
            dashed(img, pts, GOLD_L, 3, 14, 10, ua)
            hx, hy = pts[min(60, int(60 * ua))]
            add_glow(img, hx, hy, 24, (255, 220, 150), 0.9)
        stamp(img, "2001", p0[0], p0[1] + 50, t, 0.5, CREAM, 26, "mm", track=300)
        stamp(img, "2022", p1[0], p1[1] + 50, t, tl - 0.8, CREAM, 26, "mm", track=300)
        stamp(img, "MORE THAN TWENTY YEARS LATER", W / 2, 140, t, s.P("More than twenty") - 0.2, MUTE, 24, "mm", track=320)
        rise(img, "SRI LANKA", "disp", 80, p1[0] + 10, p1[1] - 120, t, tl - 0.1, GOLD, 1.0, 14, track=120)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Lanka(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        tf = s.P("The country faced")
        tq = s.P("Fuel became")
        tp = s.P("widespread public")
        img, _ = photo_or_people(img, "lk_city", t, 0.0, tf + 0.4, z0=1.04, z1=1.12, caption="COLOMBO, SRI LANKA", kind="city")
        stamp(img, "2022", 110, 120, t, 0.6, GOLD, 30, track=400, out=(tf, tf + 0.4))
        # reserves draining
        if tf - 0.2 < t < tq + 0.6:
            a = sm(seg(t, tf - 0.2, tf + 0.4)) * (1 - sm(seg(t, tq, tq + 0.6)))
            d = ImageDraw.Draw(img)
            u = eio(seg(t, tf + 0.5, tq - 0.5))
            d.rectangle([460, 480, 1460, 600], outline=mix(CHAR, GOLD_D, a), width=3)
            d.rectangle([466, 486, 466 + 988 * (1 - 0.92 * u), 594], fill=mix(CHAR, RED_L if u > 0.6 else GOLD, a))
            text(img, "FOREIGN CURRENCY", "sans_b", 30, 460, 430, CREAM, a, "lm", track=300)
            text(img, "THE DOLLARS NEEDED TO PAY FOR IMPORTS", "sans_m", 20, 460, 650, MUTE, a, "lm", track=200)
            for k, ic in enumerate(("fuel", "bread", "pill", "gear")):
                draw_icon(img, ic, 560 + k * 270, 800, 100, t, s.P("essential imports") + 0.2 * k, CREAM, 2, a)
        # fuel queue
        if tq - 0.3 < t < tp + 0.5:
            a = sm(seg(t, tq - 0.3, tq + 0.3)) * (1 - sm(seg(t, tp - 0.2, tp + 0.5)))
            d = ImageDraw.Draw(img)
            d.line([(0, 760), (W, 760)], fill=mix(CHAR, GOLD_D, a), width=2)
            draw_icon(img, "fuel", 1700, 660, 200, color=GOLD, width=3, alpha=a)
            n = int(2 + 14 * seg(t, tq, tp))
            for k in range(n):
                x = 1520 - k * 150
                if x < -100:
                    break
                ic = "car" if k % 3 != 2 else "person"
                draw_icon(img, ic, x, 700 if ic == "car" else 690, 140 if ic == "car" else 110, color=CREAM, width=2, alpha=a * min(1, (n - k)))
            stamp(img, "FUEL", 1700, 820, t, tq, GOLD_L, 24, "mm", track=400)
            for k, (lab, ph) in enumerate((("FOOD", "Food and"), ("MEDICINE", "medicine were"))):
                draw_icon(img, "bread" if k == 0 else "pill", 300 + k * 260, 330, 120, t, s.P(ph) - 0.2, CREAM, 2, a)
                stamp(img, lab, 300 + k * 260, 420, t, s.P(ph), CREAM, 20, "mm", track=260)
            red_stamp(img, "SHORTAGES", 860, 330, t, s.P("medicine were") + 0.6, 48, -6, out=(tp - 0.2, tp + 0.4))
            stamp(img, "LONG QUEUES", W / 2, 900, t, s.P("long queues") - 0.2, GOLD_L, 26, "mm", track=400)
        img, _ = photo_or_people(img, "lk_protest", t, tp - 0.3, s.dur + 1, z0=1.05, z1=1.15, p0=(0.5, 0.5), p1=(0.55, 0.45),
                                 caption="ANTI-GOVERNMENT PROTEST  ·  COLOMBO, APRIL 2022")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Suspend(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.mv = MapView({"LKA": (GOLD, 0.5)}, 0.18)

    def frame(s, t):
        img = map_plate()
        s.mv.draw(img, (80.7 + 0.3 * seg(t, 0, s.dur), 7.8, 0.0045), 0.35)
        img = Image.blend(img, Image.new("RGB", (W, H), (10, 10, 9)), 0.35)
        stamp(img, "12 APRIL 2022", W / 2, 300, t, 0.3, GOLD, 30, "mm", track=400)
        rule(img, W / 2 - 200, 345, W / 2 + 200, seg(t, 0.6, 1.4), GOLD_D)
        para(img, "Sri Lanka suspends payments on selected external debt", "corm_b", 80, W / 2, 470, t, 0.7, CREAM, 1400, 1.12, 0.3)
        stamp(img, "WHILE SEEKING A RESTRUCTURING", W / 2, 640, t, s.P("while seeking") - 0.2, MUTE, 24, "mm", track=300)
        rise(img, "Its first default since independence in 1948", "corm_i", 52, W / 2, 790, t, s.end() + 0.2, GOLD_L)
        return img, dict(fade=s.fades(t, 0.5, 0.6), grain=6)


class Compare(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        tb = s.P("But both cases")
        up = eio(seg(t, tb, tb + 1.4))
        dos = (("ARGENTINA  ·  2001", ("A currency fixed to the dollar", "Recession and debt", "Bank deposits frozen"), 520),
               ("SRI LANKA  ·  2022", ("Foreign currency runs out", "Fuel and medicine shortages", "External debt suspended"), 1400))
        for k, (hd, lines, cx) in enumerate(dos):
            a = sm(seg(t, 0.3 + 0.4 * k, 1.2 + 0.4 * k)) * (1 - up)
            if a <= 0:
                continue
            y0 = 230 - 500 * up
            d.rectangle([cx - 360, y0, cx + 360, y0 + 540], fill=mix(CHAR, PAPER, 0.92 * a))
            d.rectangle([cx - 360, y0, cx + 360, y0 + 80], fill=mix(CHAR, INK, a))
            text(img, hd, "sans_b", 28, cx, y0 + 40, GOLD_L, a, track=300)
            for j, ln in enumerate(lines):
                tl = s.P(("Their economies", "Their causes", "Their causes")[j]) + 0.3 * k
                text(img, ln, "serif", 38, cx - 320, y0 + 170 + j * 110, INK, a * sm(seg(t, min(tl, 1.0 + 0.3 * j), min(tl, 1.0 + 0.3 * j) + 0.6)), "lm")
        if t < tb + 0.4:
            rise(img, "≠", "sans_b", 120, W / 2, 500, t, s.P("Their causes"), RED_L, out=(tb, tb + 0.4))
        # the people beneath
        if up > 0:
            tg = s.P("inside government")
            draw_icon(img, "parliament", W / 2, 260, 200, t, tg - 0.4, GOLD, 3)
            r = np.random.default_rng(9)
            pos = r.random((70, 2)) * [1700, 260] + [110, 640]
            tr = s.P("They reach")
            for k, (x, y) in enumerate(pos):
                draw_icon(img, "person", x, y, 56 + (y - 640) * 0.12, color=mix(GOLD_D, CREAM, sm(seg(t, tr + k * 0.02, tr + 0.6 + k * 0.02))), width=2,
                          alpha=up * 0.9)
            lu = seg(t, tr - 0.3, tr + 1.2)
            if lu > 0:
                for k in range(5):
                    arrow(img, (W / 2, 380), (W / 2 + (k - 2) * 300, 620), lu, mix(CHAR, GOLD_L, 0.8), 2, 12)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


# ====================================================================== V. what happens to ordinary people
class Terms(Base):
    T = (("DEFAULT", "A government misses payments it promised."), ("DEBT DISTRESS", "Debts become very hard to keep paying."),
         ("CURRENCY COLLAPSE", "The money loses value fast against others."), ("INFLATION", "Prices rise across the whole economy."))
    F = (("ECONOMY", "economy,"), ("INSTITUTIONS", "institutions,"), ("CURRENCY", "currency,"), ("BANKS", "banking system"), ("CRISIS MANAGEMENT", "the way the crisis"))

    def frame(s, t):
        img = paper(8)
        d = ImageDraw.Draw(img)
        tc = s.P("The consequences depend")
        out = sm(seg(t, tc - 0.5, tc + 0.3))
        for k, (hd, ln) in enumerate(s.T):
            cx = 560 + (k % 2) * 800
            cy = 330 + (k // 2) * 300
            t0 = 0.4 + 0.5 * k
            a = sm(seg(t, t0, t0 + 0.7)) * (1 - out)
            if a <= 0:
                continue
            d.rectangle([cx - 360, cy - 120, cx + 360, cy + 120], outline=mix(PAPER, INK, a * 0.7), width=2)
            text(img, hd, "sans_b", 32, cx - 320, cy - 50, RED if k == 0 else INK, a, "lm", track=240)
            text(img, ln, "corm", 42, cx - 320, cy + 30, INK, a, "lm")
        ink_text(img, "Related. Not the same thing. Not always together.", "corm_i", 52, W / 2, 960, t, s.P("without every shop") - 0.2, GOLD_D, out=(tc - 0.5, tc + 0.3))
        ink_text(img, "It depends on…", "corm_i", 72, W / 2, 300, t, tc, INK)
        for k, (lab, ph) in enumerate(s.F):
            t0 = s.P(ph) - 0.3
            x = 260 + k * 350
            a = sm(seg(t, t0, t0 + 0.5))
            if a > 0:
                d.rounded_rectangle([x - 160, 520, x + 160, 600], radius=40, outline=mix(PAPER, INK, a), width=3)
            ink_text(img, lab, "sans_b", 22 if len(lab) < 12 else 19, x, 560, t, t0, INK, track=200)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Prices(Base):
    TAGS = (("FUEL", "fuel", "Fuel,"), ("FOOD", "bread", "food,"), ("MEDICINE", "pill", "medicine,"), ("MACHINERY", "gear", "machinery"))

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        rise(img, "First, inflation.", "corm_i", 72, W / 2, 180, t, s.P("First, inflation") - 0.1, GOLD_L)
        ti = s.P("imported goods")
        u = eio(seg(t, ti - 1.0, ti + 2.5))
        d.line([(0, 470), (W, 470)], fill=mix(CHAR, GOLD_D, 0.6), width=2)
        draw_icon(img, "ship", -200 + 700 * u, 410, 260, color=GOLD, width=3, alpha=sm(seg(t, ti - 1.0, ti)))
        stamp(img, "IMPORTS", -200 + 700 * u, 540, t, ti, CREAM, 20, "mm", track=300)
        tc = s.P("reach consumers")
        for k, (lab, ic, ph) in enumerate(s.TAGS):
            t0 = s.P(ph) - 0.3
            x = 760 + k * 300
            a = sm(seg(t, t0, t0 + 0.6))
            if a <= 0:
                continue
            mv = eio(seg(t, tc, tc + 1.4))
            xx = lerp(x, W / 2 + (k - 1.5) * 90, mv)
            yy = lerp(700, 840, mv)
            d.line([(xx, yy - 130), (xx, yy - 95)], fill=mix(CHAR, CREAM, a), width=2)
            d.polygon([(xx - 100, yy - 95), (xx + 100, yy - 95), (xx + 100, yy + 95), (xx - 100, yy + 95)], fill=mix(CHAR, PAPER, 0.9 * a * (1 - mv)))
            if mv < 1:
                put(img, icon(ic, 80, INK, 3), xx, yy - 35, a * (1 - mv), "mm")
                text(img, lab, "sans_b", 20, xx, yy + 30, INK, a * (1 - mv), track=200)
                up = seg(t, t0 + 0.4, t0 + 3.0)
                text(img, "▲ %d%%" % int(8 + 37 * up + 9 * k * up), "sans_b", 24, xx, yy + 68, RED, a * (1 - mv))
        if t > tc:
            draw_icon(img, "basket", W / 2, 880, 220, t, tc + 0.6, GOLD, 3)
            stamp(img, "CONSUMERS", W / 2, 1010, t, tc + 1.0, CREAM, 22, "mm", track=300)
        stamp(img, "ILLUSTRATION", 110, 1010, t, 1.0, MUTE, 16, "lm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Basket(Base):
    def frame(s, t):
        img = paper(9)
        d = ImageDraw.Draw(img)
        cols = (("LAST YEAR", 0.3), ("THIS YEAR", s.P("But the price")), ("NEXT YEAR", s.P("Your income hasn't")))
        items = ["bread", "fuel", "pill", "car", "house", "bread", "pill", "fuel"]
        keep = (8, 5, 3)
        for k, (lab, t0) in enumerate(cols):
            cx = 420 + k * 540
            a = sm(seg(t, t0, t0 + 0.7))
            if a <= 0:
                continue
            ink_text(img, lab, "sans_b", 26, cx, 180, t, t0, INK, track=300)
            d.rectangle([cx - 190, 240, cx + 190, 330], outline=mix(PAPER, INK, a), width=3)
            ink_text(img, "SALARY  1,000", "sans_b", 30, cx, 285, t, t0 + 0.2, GOLD_D, track=120)
            draw_icon(img, "basket", cx, 560, 300, color=INK, width=3, alpha=a)
            for j in range(keep[k]):
                xx = cx - 105 + (j % 4) * 70
                yy = 560 - (j // 4) * 66 + 20
                put(img, icon(items[j], 62, GOLD_D, 3), xx, yy, a * sm(seg(t, t0 + 0.3 + 0.08 * j, t0 + 0.6 + 0.08 * j)), "mm")
            if k:
                for j in range(keep[k], keep[0]):
                    xx = cx - 105 + (j % 4) * 70
                    yy = 560 - (j // 4) * 66 + 20
                    put(img, icon(items[j], 62, mix(PAPER, INK, 0.25), 2), xx, yy, a, "mm")
        ink_text(img, "Same salary.  Less it can buy.", "corm_i", 64, W / 2, 880, t, s.P("But what that income"), INK)
        ink_text(img, "ILLUSTRATION", "sans_m", 16, 110, 1020, t, 1.0, INK, "lm", track=300)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Factory(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.smoke = Dust(40, 31, (1080, 160, 1200, 300), (150, 140, 120))

    def frame(s, t):
        img = dark_plate(0.3).copy()
        rise(img, "Second, unemployment.", "corm_i", 64, W / 2, 140, t, 0.1, GOLD_L)
        tr, tl, tc = s.P("reduce production"), s.P("lay off workers"), s.P("close entirely")
        lit = 1 - sm(seg(t, tr, tl + 1.5))
        add_glow(img, W / 2, 620, 520, mix((40, 32, 20), (120, 90, 44), lit), 0.9)
        draw_icon(img, "factory", W / 2, 560, 560, t, 0.3, GOLD, 4)
        s.smoke.draw(img, t, 0.7 * lit)
        d = ImageDraw.Draw(img)
        for k in range(3):
            x = W / 2 - 560 / 2 + (0.18 + k * 0.22 + 0.06) * 560
            y = 560 - 280 + 0.68 * 560
            wl = 1 - sm(seg(t, tr + 0.5 * k, tr + 0.5 * k + 0.8))
            if wl > 0:
                add_glow(img, x, y, 50, (230, 180, 90), wl * 0.9)
        for k in range(6):
            u = seg(t, tl + 0.25 * k, tl + 4.5 + 0.25 * k)
            if 0 < u:
                draw_icon(img, "person", W / 2 + 200 + u * 700, 900, 90, color=CREAM, width=2, alpha=(1 - u) * sm(seg(t, tl + 0.25 * k, tl + 0.25 * k + 0.4)))
        d.line([(200, 960), (1720, 960)], fill=GOLD_D, width=2)
        red_stamp(img, "CLOSED", W / 2, 560, t, tc + 0.2, 90, -6)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Budget(Base):
    def frame(s, t):
        img = paper(10)
        d = ImageDraw.Draw(img)
        ink_text(img, "Third, public services.", "corm_i", 64, W / 2, 140, t, 0.1, INK)
        cx, cy, r = 520, 560, 260
        a = sm(seg(t, 0.4, 1.2))
        sl = ((0, 95, "HEALTH"), (95, 190, "SCHOOLS"), (190, 260, "ROADS"), (260, 360, "SALARIES"))
        tcut = s.P("difficult choices")
        cut = eo(seg(t, tcut, tcut + 1.2))
        for k, (a0, a1, lab) in enumerate(sl):
            mid = math.radians((a0 + a1) / 2)
            off = (cut * 50 if k == 2 else 0)
            ox, oy = math.cos(mid) * off, math.sin(mid) * off
            d.pieslice([cx - r + ox, cy - r + oy, cx + r + ox, cy + r + oy], a0, a1, fill=mix(PAPER, (GOLD_D, INK, RED, (120, 110, 96))[k], 0.85 * a * (1 - 0.4 * (k == 2) * cut)),
                       outline=mix(PAPER, INK, a), width=3)
            text(img, lab, "sans_b", 22, cx + math.cos(mid) * (r * 0.62) + ox, cy + math.sin(mid) * (r * 0.62) + oy, PAPER, a, track=180)
        ink_text(img, "PUBLIC SPENDING", "sans_b", 24, cx, cy + r + 60, t, 0.6, INK, track=300)
        rows = (("road", "PROJECTS", "DELAYED", "may be delayed"), ("envelope", "PUBLIC WAGES", "PAID LATE", "payment problems"), ("hospital", "ESSENTIAL SERVICES", "STRETCHED", "budget constraints"))
        for k, (ic, lab, st, ph) in enumerate(rows):
            t0 = s.P(ph) - 1.0
            y = 330 + k * 230
            draw_icon(img, ic, 1100, y, 120, t, t0, INK, 3)
            ink_text(img, lab, "sans_b", 26, 1200, y - 20, t, t0 + 0.2, INK, "lm", track=220)
            red_stamp(img, st, 1450, y + 40, t, t0 + 0.9, 32, -4, color=RED)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Savings(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        rise(img, "Fourth, savings.", "corm_i", 64, W / 2, 130, t, 0.1, GOLD_L)
        a = sm(seg(t, 0.5, 1.3))
        d.rectangle([560, 230, 1360, 520], fill=mix(CHAR, PAPER, 0.92 * a))
        d.rectangle([560, 230, 1360, 300], fill=mix(CHAR, INK, a))
        text(img, "SAVINGS ACCOUNT", "sans_b", 26, 600, 265, GOLD_L, a, "lm", track=300)
        text(img, "BALANCE", "sans_m", 24, 600, 360, INK, a, "lm", track=300)
        text(img, "10,000", "disp", 96, 1320, 430, INK, a, "rm")
        tst = s.P("stays exactly the same")
        if t > tst:
            d.rectangle([1000, 380, 1330, 480], outline=mix(mix(CHAR, PAPER, 0.92), GOLD_D, sm(seg(t, tst, tst + 0.5))), width=3)
            stamp(img, "UNCHANGED", 1165, 560, t, tst, GOLD_L, 20, "mm", track=300)
        ti = s.P("inflation can reduce")
        text(img, "WHAT IT BUYS", "sans_b", 24, W / 2, 660, CREAM, sm(seg(t, 1.5, 2.2)), track=300)
        n = 10 - int(round(6 * eio(seg(t, ti, ti + 3.0))))
        for k in range(10):
            x = W / 2 - 4.5 * 150 + k * 150
            on = k < n
            put(img, icon("basket", 110, GOLD if on else (70, 64, 56), 3), x, 800, sm(seg(t, 1.5 + 0.08 * k, 2.0 + 0.08 * k)), "mm")
        stamp(img, "ILLUSTRATION", 110, 1010, t, 1.0, MUTE, 16, "lm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Cycle(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        items = (("People hold foreign currency", "People may prefer"), ("Businesses delay investment", "Businesses may delay"), ("Lenders want higher returns", "Investors may demand"))
        tcy = s.P("become a cycle")
        out = sm(seg(t, tcy - 0.4, tcy + 0.4))
        for k, (lab, ph) in enumerate(items):
            rise(img, lab, "corm", 60, W / 2, 330 + k * 140, t, s.P(ph) - 0.2, CREAM, out=(tcy - 0.4, tcy + 0.2))
        rise(img, "Confidence, hard to restore.", "corm_i", 56, W / 2, 180, t, 0.2, GOLD_L, out=(tcy - 0.4, tcy + 0.2))
        if t > tcy - 0.3:
            cx, cy, r = W / 2, 560, 300
            a = sm(seg(t, tcy - 0.3, tcy + 0.6))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=mix(CHAR, GOLD, a), width=4)
            d.ellipse([cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16], outline=mix(CHAR, GOLD_D, a * 0.5), width=1)
            ph = (t - tcy) * 0.35
            for k in range(3):
                ang = 2 * math.pi * ((ph + k / 3) % 1) - math.pi / 2
                add_glow(img, cx + math.cos(ang) * r, cy + math.sin(ang) * r, 26, (255, 220, 150), a)
            for k, (lab, ph_, ang) in enumerate((("WEAK CONFIDENCE", "Weak confidence", -90), ("SLOWER RECOVERY", "recovery harder", 90))):
                x = cx + math.cos(math.radians(ang)) * r
                y = cy + math.sin(math.radians(ang)) * r
                tt0 = s.P(ph_) - 0.2
                ua = sm(seg(t, tt0, tt0 + 0.6))
                if ua > 0:
                    d.rectangle([x - 230, y - 40, x + 230, y + 40], fill=mix(CHAR, CHAR2, ua), outline=mix(CHAR, GOLD, ua), width=2)
                    text(img, lab, "sans_b", 28, x, y, GOLD_L if k == 0 else CREAM, ua, track=260)
            for side in (1, -1):
                ta = s.P("Weak confidence") + 0.6 if side == 1 else s.P("And slow recovery")
                u = seg(t, ta, ta + 1.2)
                if u > 0:
                    a0 = -60 if side == 1 else 120
                    d.arc([cx - r, cy - r, cx + r, cy + r], a0, a0 + 120 * eo(u), fill=RED_L, width=6)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


# ====================================================================== VI. who comes to help
class IMF(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        r = np.random.default_rng(5)
        s.c = [((r.random() * 320 - 160), (r.random() * 100 - 40)) for _ in range(18)]
        s.mv = MapView()

    def frame(s, t):
        img = map_plate()
        ti = s.P("One institution")
        view = (0, 15, 0.19)
        s.mv.draw(img, view, 0.5 * (1 - sm(seg(t, ti, ti + 1))))
        hq = s.mv.xy(-77.04, 38.9, view)
        a1 = sm(seg(t, 0.4, 1.4)) * (1 - sm(seg(t, ti, ti + 1)))
        if a1 > 0:
            for k, (lo, la) in enumerate(s.c):
                p = s.mv.xy(lo, la, view)
                u = seg(t, 0.8 + 0.12 * k, 2.2 + 0.12 * k)
                if u > 0:
                    dashed(img, [p, hq], mix(CHAR, GOLD_D, a1), 1, 8, 8, u)
                    add_glow(img, p[0], p[1], 10, GOLD_L, a1)
            add_glow(img, hq[0], hq[1], 40, (255, 220, 150), a1)
            rise(img, "Not alone.", "corm_i", 64, W / 2, 900, t, s.P("doesn't necessarily") , GOLD_L, out=(ti - 0.4, ti))
        img, a = photo_or_people(img, "imf_hq", t, ti - 0.2, s.dur + 1, z0=1.04, z1=1.14, p0=(0.5, 0.6), p1=(0.5, 0.42), dim=0.15,
                                 caption="IMF HEADQUARTERS  ·  WASHINGTON, D.C.", kind="city")
        card(img, ("CREATED AT BRETTON WOODS, 1944", "The International Monetary Fund"), 110, 140, t, s.P("International Monetary") - 0.2, 820)
        stamp(img, "FINANCING UNDER SPECIFIC PROGRAMMES", 110, 400, t, s.P("can provide financing") - 0.2, GOLD_L, 22, track=220)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Agreement(Base):
    def frame(s, t):
        img = paper(11)
        d = ImageDraw.Draw(img)
        tc = s.P("The country must")
        a0 = 1 - sm(seg(t, tc - 0.3, tc + 0.3))
        if a0 > 0:
            text(img, "UNLIMITED MONEY", "disp", 96, W / 2, 500, INK, a0 * sm(seg(t, 0.3, 1.0)))
            u = seg(t, s.P("unlimited supply") + 0.4, s.P("unlimited supply") + 1.0)
            if u > 0:
                d.line([(W / 2 - 480, 505), (W / 2 - 480 + 960 * eo(u), 505)], fill=mix(PAPER, RED, a0), width=8)
        if t > tc - 0.3:
            a = sm(seg(t, tc - 0.3, tc + 0.5))
            x0, x1 = 420, 1500
            d.rectangle([x0, 120, x1, 960], fill=mix(PAPER, (245, 238, 222), a), outline=mix(PAPER, INK, a), width=3)
            text(img, "PROGRAMME AGREEMENT", "disp", 54, W / 2, 210, INK, a)
            d.line([(x0 + 80, 260), (x1 - 80, 260)], fill=mix(PAPER, GOLD_D, a), width=2)
            cl = (("Economic reforms", "economic reforms"), ("Changes to government spending", "changes to government"), ("Revenue measures", "revenue measures"),
                  ("Other policy commitments", "other policy"))
            for k, (lab, ph) in enumerate(cl):
                t0 = s.P(ph) - 0.3
                y = 340 + k * 95
                ink_text(img, "%d." % (k + 1), "serif_b", 40, x0 + 90, y, t, t0, GOLD_D, "lm")
                ink_text(img, lab, "serif", 44, x0 + 150, y, t, t0, INK, "lm")
            td = s.P("The precise conditions")
            if t > td - 0.3:
                ua = sm(seg(t, td - 0.3, td + 0.5))
                d.rectangle([x0 + 80, 730, x1 - 80, 900], outline=mix(PAPER, GOLD_D, ua), width=2)
                text(img, "EXAMPLE  ·  SRI LANKA, 2023", "sans_b", 22, x0 + 110, 770, GOLD_D, ua, "lm", track=260)
                text(img, "About US$2.9 billion over four years", "corm_b", 50, x0 + 110, 840, INK, ua, "lm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=4, vig=0.6)


class Table(Base):
    SEATS = ("BONDHOLDERS", "BANKS", "OTHER GOVERNMENTS", "INSTITUTIONS")

    def frame(s, t):
        img = dark_plate(0.4).copy()
        d = ImageDraw.Draw(img)
        add_glow(img, 760, 560, 560, (80, 60, 32), 0.8)
        cx, cy, r = 760, 560, 230
        a = sm(seg(t, 0.2, 1.0))
        rot = 0.15 * seg(t, 0, s.dur)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=mix(CHAR, GOLD, a), width=4)
        ang0 = math.pi / 2 + rot
        x, y = cx + math.cos(ang0) * (r + 90), cy + math.sin(ang0) * (r + 90)
        draw_icon(img, "parliament", x, y, 110, color=GOLD_L, width=3, alpha=a)
        text(img, "GOVERNMENT", "sans_b", 20, x, y + 75, GOLD_L, a, track=240)
        tn = s.P("negotiate with the people")
        for k, lab in enumerate(s.SEATS):
            ang = math.pi / 2 + rot + (k + 1) * 2 * math.pi / 5
            x, y = cx + math.cos(ang) * (r + 90), cy + math.sin(ang) * (r + 90)
            draw_icon(img, "person", x, y, 100, t, tn + 0.25 * k, CREAM, 2)
            stamp(img, lab, x, y + 72, t, tn + 0.25 * k + 0.2, CREAM, 18, "mm", track=200)
        stamp(img, "DEBT RESTRUCTURING", cx, cy, t, 0.4, GOLD, 24, "mm", track=300)
        levers = (("LONGER", "to repay", "extend repayment"), ("LOWER", "interest", "lower interest"), ("LESS", "owed", "reduce the amount"))
        for k, (big, small, ph) in enumerate(levers):
            t0 = s.P(ph) - 0.3
            y = 330 + k * 200
            rise(img, big, "disp", 78, 1300, y, t, t0, GOLD if k < 2 else RED_L, anchor="lm")
            rise(img, small, "corm_i", 46, 1310, y + 62, t, t0 + 0.2, CREAM, anchor="lm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Waiting(Base):
    MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        tq = s.P("Which brings us")
        endq = sm(seg(t, tq - 0.4, tq + 0.6))
        a = sm(seg(t, 0.2, 1.0)) * (1 - endq)
        # flipping months
        tl = s.P("take a long time")
        m = int(max(0, (t - tl) * 2.2)) if t > tl else 0
        if a > 0:
            d.rectangle([W / 2 - 150, 120, W / 2 + 150, 300], fill=mix(CHAR, PAPER, 0.92 * a))
            text(img, s.MONTHS[m % 12], "disp", 80, W / 2, 200, INK, a)
            text(img, str(2022 + m // 12), "sans_m", 22, W / 2, 270, INK, a, track=300)
            ts, tr = s.P("Some may agree"), s.P("Others may resist")
            for k in range(6):
                x = 460 + k * 200
                col = CREAM
                if k in (0, 2, 3) and t > ts:
                    col = mix(CREAM, GOLD, sm(seg(t, ts + 0.2 * k, ts + 0.5 + 0.2 * k)))
                if k in (1, 4, 5) and t > tr:
                    col = mix(CREAM, RED_L, sm(seg(t, tr + 0.1 * k, tr + 0.4 + 0.1 * k)))
                draw_icon(img, "person", x, 500, 120, color=col, width=2, alpha=a)
            stamp(img, "AGREE", 460, 620, t, ts + 0.3, GOLD, 20, "mm", track=300, out=(tq - 0.4, tq))
            stamp(img, "RESIST", 660, 620, t, tr + 0.3, RED_L, 20, "mm", track=300, out=(tq - 0.4, tq))
            # the economy keeps running
            te = s.P("still has an economy")
            if t > te - 0.3:
                ea = sm(seg(t, te - 0.3, te + 0.5)) * a
                d.line([(0, 870), (W, 870)], fill=mix(CHAR, GOLD_D, ea), width=2)
                for k in range(10):
                    x = ((k * 260 + (t - te) * 90) % (W + 260)) - 130
                    draw_icon(img, ("factory", "shop", "ship", "house", "car")[k % 5], x, 810, 100, color=GOLD, width=2, alpha=ea * 0.85)
            tim = s.P("The IMF cannot")
            card(img, ("THE IMF", "Cannot force creditors to forgive"), 1180, 640, t, tim - 0.2, 640, out=(tq - 0.5, tq))
        stamp(img, "THE FINAL QUESTION", W / 2, H / 2 - 150, t, tq, GOLD_L, 26, "mm", track=420)
        question(img, "Can a country actually recover?", t, s.P("Can a country") - 0.2, H / 2, 92)
        return img, dict(fade=s.fades(t, 0.5, 0.4), grain=6)


# ====================================================================== VII. can a country come back
class Arch(Base):
    STONES = (("CURRENCY", "restoring confidence"), ("RESERVES", "Rebuilding foreign"), ("BUDGET", "Getting government"), ("TRUST", "rebuilding the trust"),
              ("DEBT", "Restructuring unsustainable"), ("BANKS", "Strengthening banks"), ("INVESTMENT", "Encouraging businesses"))

    def frame(s, t):
        img = dark_plate(0.4).copy()
        d = ImageDraw.Draw(img)
        rise(img, "Yes.", "disp", 120, W / 2, 200, t, 0.2, GOLD, out=(s.P("It can involve") - 0.4, s.P("It can involve")))
        rise(img, "But rarely simple.", "corm_i", 56, W / 2, 330, t, s.P("rarely simple") - 0.2, CREAM, out=(s.P("It can involve") - 0.4, s.P("It can involve")))
        cx, cy, r0, r1 = W / 2, 900, 330, 480
        add_glow(img, cx, cy - 300, 600, (80, 60, 32), 0.7 * sm(seg(t, s.P("rebuilding the trust"), s.P("rebuilding the trust") + 1.5)))
        n = 7
        for k, (lab, ph) in enumerate(s.STONES):
            t0 = s.P(ph) - 0.4
            u = eo(seg(t, t0, t0 + 0.8))
            if u <= 0:
                continue
            a0 = math.pi + k * math.pi / n
            a1 = math.pi + (k + 1) * math.pi / n
            g = 0.012
            pts = [(cx + math.cos(a) * rr, cy + math.sin(a) * rr - 120 * (1 - u)) for a, rr in
                   ((a0 + g, r0), (a0 + g, r1), (a1 - g, r1), (a1 - g, r0))]
            key = lab == "TRUST"
            d.polygon(pts, fill=mix(CHAR, GOLD if key else (96, 86, 70), u), outline=mix(CHAR, GOLD_L, u), width=2)
            am = (a0 + a1) / 2
            tx, ty = cx + math.cos(am) * (r0 + r1) / 2, cy + math.sin(am) * (r0 + r1) / 2 - 120 * (1 - u)
            lbl = text_sprite(lab, "sans_b", 22, CHAR if key else CREAM, 150)
            deg = -math.degrees(am) - 90
            put(img, lbl.rotate(deg, expand=True, resample=Image.BICUBIC), tx, ty, u, "mm")
        d.line([(cx - r1 - 60, cy), (cx + r1 + 60, cy)], fill=GOLD_D, width=3)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Greece(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.mv = MapView({"GRC": (GOLD_L, 1.0)}, 0.28)

    def frame(s, t):
        img = map_plate()
        u = eio(seg(t, 0, 4.0))
        view = (lerp(10, 23.5, u), lerp(46, 38.6, u), lerp(0.05, 0.0072, u))
        s.mv.draw(img, view, 1.0, hl_alpha=sm(seg(t, 0.8, 2.0)))
        stamp(img, "GREECE", 140, 140, t, 0.8, GOLD, 30, track=500, out=(s.P("received international") - 0.6, s.P("received international") - 0.1))
        ax, ay = s.mv.xy(*ATHENS, view)
        if 2.5 < t < 6:
            pa = sm(seg(t, 3.0, 3.8))
            add_glow(img, ax, ay, 16, (255, 230, 170), pa)
            text(img, "ATHENS", "sans_b", 24, ax + 26, ay, CREAM, pa, "lm", track=300)
        tr, tp, tt, tq = s.P("Its debt was"), s.P("Its economy experienced"), s.P("And its recovery"), s.P("And the costs")
        shots = (("gr_parliament", s.P("received international") - 0.3, tp + 0.2, "OUTSIDE PARLIAMENT  ·  ATHENS, JUNE 2011"),
                 ("gr_2012", tp, tq + 0.2, "DEMONSTRATION  ·  ATHENS, FEBRUARY 2012"),
                 ("gr_2015", tq, s.dur + 1, "ANTI-AUSTERITY PROTEST  ·  ATHENS, JUNE 2015"))
        for key, t0, t1, cap in shots:
            img, _ = photo_or_people(img, key, t, t0, t1, z0=1.04, z1=1.13, caption=cap, dim=0.25)
        cards = ((("2010", "First international rescue programme"), s.P("received international")),
                 (("MARCH 2012", "Private bondholders accept a 53.5% haircut"), tr),
                 (("2013", "Unemployment peaks near 28%"), tp + 0.6),
                 (("2018", "The last rescue programme ends"), tt + 0.2))
        for k, (ln, t0) in enumerate(cards):
            nxt = cards[k + 1][1] - 0.2 if k + 1 < len(cards) else s.dur + 1
            card(img, ln, 110, 150, t, t0, 900, out=(nxt - 0.4, nxt))
        # timeline strip
        if t > cards[0][1]:
            a = sm(seg(t, cards[0][1], cards[0][1] + 0.6))
            d = ImageDraw.Draw(img)
            d.line([(1000, 1000), (1800, 1000)], fill=mix(CHAR, GOLD_D, a), width=2)
            for k, yr in enumerate(range(2010, 2019)):
                x = 1000 + k * 100
                hit = yr in (2010, 2012, 2013, 2018) and t > dict(zip((2010, 2012, 2013, 2018), [c[1] for c in cards]))[yr]
                d.ellipse([x - 6, 994, x + 6, 1006], fill=mix(CHAR, GOLD_L if hit else GOLD_D, a))
                text(img, str(yr), "sans", 16, x, 1032, CREAM if hit else MUTE, a)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Endure(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.mv = MapView({"GRC": (GOLD, 1.0)}, 0.22)

    def frame(s, t):
        img = map_plate()
        tl = s.P("And that can take years")
        u = eio(seg(t, tl - 1.0, s.dur))
        view = (lerp(23, 15, u), lerp(38.6, 30, u), lerp(0.0075, 0.06, u))
        s.mv.draw(img, view, 0.55)
        td = s.P("A country does not")
        rise(img, "A country does not disappear.", "disp", 72, W / 2, 200, t, td - 0.1, GOLD, out=(tl - 0.6, tl))
        ic = (("family", "Its people", 520, 520), ("shop", "Its businesses", 1400, 520), ("factory", "industries", 620, 800), ("ship", "goods and services", 1300, 800))
        for k, (nm, ph, x, y) in enumerate(ic):
            t0 = s.P(ph) - 0.3
            a = 1 - sm(seg(t, tl - 0.6, tl))
            add_glow(img, x, y, 110, (120, 90, 44), 0.6 * a * sm(seg(t, t0, t0 + 0.8)))
            draw_icon(img, nm, x, y, 150, t, t0, CREAM, 2, a)
        tr = s.P("The real challenge")
        stamp(img, "REBUILDING THE SYSTEM", W / 2, 940, t, tr, GOLD_L, 26, "mm", track=400, out=(tl - 0.6, tl))
        if t > tl - 0.3:
            d = ImageDraw.Draw(img)
            ua = seg(t, tl, tl + 3.0)
            d.line([(360, 620), (360 + 1200 * eo(ua), 620)], fill=GOLD_L, width=4)
            for k in range(8):
                x = 360 + k * 170
                if x < 360 + 1200 * eo(ua):
                    d.line([(x, 605), (x, 635)], fill=GOLD_L, width=3)
            rise(img, "Years.", "corm_i", 72, 360, 520, t, tl + 0.2, CREAM, anchor="lm")
            rise(img, "Sometimes longer.", "corm_i", 72, 1560, 720, t, s.P("Sometimes, even") , GOLD_L, anchor="rm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


# ====================================================================== VIII. the price of a broken promise
class Zeros(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        tb = s.P("But behind those")
        dive = eio(seg(t, tb - 0.5, tb + 2.0))
        tt = s.P("trillions")
        num = "1,000,000,000" if t < tt else "1,000,000,000,000"
        a = sm(seg(t, 0.2, 1.0))
        blur = sm(seg(t, s.P("meaningless") - 0.5, s.P("meaningless") + 1.0)) * (1 - dive)
        lay = Image.new("RGB", (W, H), (0, 0, 0))
        sc = lerp(1.0, 14.0, dive)
        spr = text_sprite("$" + num, "disp", 120, GOLD)
        ox = (text_w("$" + num, "disp", 120) / 2 - text_w("$1,", "disp", 120) - text_w("0", "disp", 120) * 0.5) * sc * dive
        put(lay, spr, W / 2 + ox, H / 2, 1.0, "mm", sc)
        if blur > 0:
            lay = lay.filter(ImageFilter.GaussianBlur(4 * blur))
        img = ImageChops.add(img, lay.point(lambda v, q=a * (1 - sm(seg(t, tb + 1.2, tb + 2.2))): int(v * q)))
        if t > tb + 0.8:
            ia = sm(seg(t, tb + 0.8, tb + 2.0))
            add_glow(img, W / 2, 560, 700, (90, 66, 34), ia)
            labs = (("parliament", "GOVERNMENTS", "governments"), ("shop", "BUSINESSES", "businesses"), ("briefcase", "WORKERS", "workers"), ("family", "FAMILIES", "families"),
                    ("house", "GENERATIONS", "entire generations"))
            for k, (ic, lab, ph) in enumerate(labs):
                t0 = max(tb + 1.0, s.P(ph) - 0.3)
                x = 300 + k * 330
                draw_icon(img, ic, x, 540, 160, t, t0, GOLD, 3)
                stamp(img, lab, x, 660, t, t0 + 0.2, CREAM, 22, "mm", track=260)
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Promise(Base):
    def frame(s, t):
        img = dark_plate(0.4).copy()
        add_glow(img, W / 2, 560, 700, (80, 60, 32), 0.8)
        tb = s.P("But borrowing creates")
        tk = s.P("impossible to keep")
        lift = eo(seg(t, tb - 0.6, tb + 0.6))
        for k, (ic, ph, lab) in enumerate((("bridge", "help countries build", "BUILD"), ("hospital", "survive difficult", "SURVIVE"), ("family", "improve people", "IMPROVE LIVES"))):
            t0 = s.P(ph) - 0.3
            x = 480 + k * 480
            a = 1 - lift
            draw_icon(img, ic, x, 480, 220, t, t0, GOLD, 3, a)
            stamp(img, lab, x, 640, t, t0 + 0.2, CREAM, 24, "mm", track=300, out=(tb - 0.6, tb))
        if t > tb - 0.6:
            draw_bond(img, W / 2, 560, t, tb - 0.6, ["1,000", "5% A YEAR", "10 YEARS"], alpha=1.0, tear=eo(seg(t, tk, tk + 1.5)))
            ga = sm(seg(t, tb + 0.3, tb + 1.0)) * (1 - sm(seg(t, tk, tk + 0.8)))
            add_glow(img, W / 2, 560 - 0.58 * 1160 / 2 + 180, 240, (130, 100, 40), ga)
        tf = s.P("far beyond")
        if t > tf:
            img = Image.blend(img, Image.new("RGB", (W, H), (8, 8, 7)), 0.5 * sm(seg(t, tf, tf + 2.0)))
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Road(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        tp = s.P("But for the people")
        n = 80
        pts = [(220 + i * 1480 / n, 820 - 520 * (i / n) ** 1.6 - 30 * math.sin(i * 0.4) * (1 - i / n)) for i in range(n + 1)]
        u = seg(t, 0.3, tp)
        zoom = eio(seg(t, tp - 0.3, tp + 2.5))
        lay = dark_plate(0.3).copy()
        d = ImageDraw.Draw(lay)
        for k in range(6):
            d.line([(220, 820 - k * 100), (1700, 820 - k * 100)], fill=mix(CHAR, GOLD_D, 0.25), width=1)
        k = int(n * u)
        if k > 1:
            d.line(pts[:k + 1], fill=GOLD_L, width=5)
        labs = (("NEGOTIATE", "negotiate with creditors", 10), ("ASSISTANCE", "provide assistance", 30), ("CURRENCY STABILIZES", "eventually stabilize", 52), ("RECOVERY", "may recover", 74))
        for lab, ph, i in labs:
            t0 = s.P(ph) - 0.3
            if t > t0:
                x, y = pts[i]
                d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=GOLD)
                stamp(lay, lab, x - 10, y - 46, t, t0, CREAM, 18, "mm", track=200, out=(tp - 0.4, tp + 0.5))
        # crane down onto the line where a walker appears
        if zoom > 0:
            fx, fy = pts[30]
            z = lerp(1.0, 4.0, zoom)
            cw, ch = W / z, H / z
            x0 = clamp(lerp(0, fx - cw / 2, zoom), 0, W - cw)
            y0 = clamp(lerp(0, fy - ch / 2, zoom), 0, H - ch)
            lay = lay.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
            wa = sm(seg(t, tp + 1.5, tp + 2.5))
            if wa > 0:
                q = 30 + (t - tp - 1.5) * 1.2
                i = int(min(n - 1, q))
                fr = q - i
                wx = (lerp(pts[i][0], pts[i + 1][0], fr) - x0) * z
                wy = (lerp(pts[i][1], pts[i + 1][1], fr) - y0) * z
                put(lay, icon("person", 140, CREAM, 3), wx, wy - 70, wa, "mm")
        return lay, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Lives(Base):
    V = (("jar", "REBUILDING SAVINGS", "rebuilding savings"), ("briefcase", "ANOTHER JOB", "Finding another"), ("shop", "A BUSINESS, AGAIN", "Starting a business"),
         ("family", "A FUTURE", "restore a future"))

    def frame(s, t):
        img = dark_plate(0.3).copy()
        for k, (ic, lab, ph) in enumerate(s.V):
            t0 = s.P(ph) - 0.4
            x = 330 + k * 420
            a = sm(seg(t, t0, t0 + 0.8))
            add_glow(img, x, 520, 220, (100, 76, 38), 0.8 * a)
            draw_icon(img, ic, x, 500, 220, t, t0, GOLD, 3)
            stamp(img, lab, x, 700, t, t0 + 0.3, CREAM, 22, "mm", track=260)
            if ic == "jar" and a > 0:
                for j in range(5):
                    u = seg(t, t0 + 0.6 + 0.5 * j, t0 + 1.1 + 0.5 * j)
                    if 0 < u < 1:
                        put(img, icon("coin", 34, GOLD_L, 3), x, lerp(300, 540 - 12 * j, eo(u)), 1, "mm")
                    elif u >= 1:
                        put(img, icon("coin", 34, GOLD_L, 3), x, 540 - 12 * j, 1, "mm")
        return img, dict(fade=s.fades(t, 0.5, 0.5), grain=6)


class Final(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(90, 41, (300, 300, 1600, 900))

    def frame(s, t):
        img = dark_plate(0.2).copy()
        add_glow(img, W / 2, 560, 520, (90, 66, 34), 0.9 * sm(seg(t, 0.2, 2.0)))
        put(img, note(700, GOLD), W / 2, 600, sm(seg(t, 0.3, 1.8)) * (1 - sm(seg(t, s.P("It's what") - 0.5, s.P("It's what") + 1.0))), "mm")
        tm = s.P("the millions")
        if t > tm - 0.5:
            r = np.random.default_rng(3)
            pos = r.random((120, 2)) * [1500, 360] + [210, 560]
            for k, (x, y) in enumerate(pos):
                u = sm(seg(t, tm - 0.5 + k * 0.012, tm + 0.6 + k * 0.012))
                add_glow(img, x, y, 10 + 6 * (k % 3), (255, 220, 150), 0.8 * u)
        s.dust.draw(img, t, 0.5)
        q0 = s.end() + 0.5
        a = sm(seg(t, q0, q0 + 1.0))
        if a > 0:
            img = Image.blend(img, Image.new("RGB", (W, H), (8, 8, 7)), 0.7 * a)
            question(img, "What happens to the people who live through it?", t, q0 + 0.2, H / 2, 70)
        return img, dict(fade=s.fades(t, 0.8, 1.2), grain=6)


def aperture(img, cx, cy, r, a, t=0.0):
    """The MoneyMind mark: a keyhole of warm light inside a thin gold ring with a north point."""
    if a <= 0:
        return
    d = ImageDraw.Draw(img)
    add_glow(img, cx, cy, r * 1.6, (110, 84, 40), 0.7 * a)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=mix(CHAR, GOLD, a), width=max(2, int(r * 0.035)))
    d.polygon([(cx, cy - r - r * 0.16), (cx - r * 0.07, cy - r + 2), (cx + r * 0.07, cy - r + 2)], fill=mix(CHAR, GOLD, a))
    kr = r * 0.26
    m = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(m)
    md.ellipse([cx - kr, cy - r * 0.42 - kr, cx + kr, cy - r * 0.42 + kr], fill=255)
    md.polygon([(cx - kr * 0.55, cy - r * 0.32), (cx + kr * 0.55, cy - r * 0.32), (cx + kr * 1.05, cy + r * 0.52), (cx - kr * 1.05, cy + r * 0.52)], fill=255)
    grad = Image.linear_gradient("L").resize((W, int(r * 1.1))).point(lambda v: v)
    col = Image.new("RGB", (W, H), CREAM)
    col.paste(Image.new("RGB", (W, H), GOLD), (0, 0), Image.new("L", (W, H), 0))
    gm = Image.new("L", (W, H), 0)
    gm.paste(grad, (0, int(cy - r * 0.6)))
    lit = Image.composite(Image.new("RGB", (W, H), GOLD), Image.new("RGB", (W, H), CREAM), gm)
    img.paste(lit, (0, 0), m.point(lambda v, q=a: int(v * q)))


class EndCard(Base):
    def frame(s, t):
        img = dark_plate(0.3).copy()
        a = sm(seg(t, 0.1, 1.2))
        aperture(img, W / 2, 400, 130 * lerp(0.9, 1.0, eo(seg(t, 0, 2))), a)
        rise(img, "MONEYMIND", "disp", 84, W / 2, 640, t, 0.5, GOLD_L, track=300)
        rise(img, "Understanding the systems that shape our world.", "corm_i", 48, W / 2, 740, t, s.P("Understanding") - 0.1, CREAM)
        rise(img, "What would you protect first if your country’s currency began to fall?", "sans_m", 24, W / 2, 900, t, s.end() + 1.0, MUTE, track=60)
        return img, dict(fade=s.fades(t, 0.6, 1.2), grain=6)


class Credits(Base):
    def frame(s, t):
        img = dark_plate(0.2).copy()
        L = [("WHAT HAPPENS WHEN A COUNTRY GOES BROKE?", "sans_b", 30, GOLD),
             ("A MoneyMind documentary", "corm_i", 40, CREAM),
             ("", "sans", 10, CREAM),
             ("NARRATION  ·  synthetic voice", "sans_m", 22, CREAM),
             ("ARCHIVE PHOTOGRAPHS  ·  via Wikimedia Commons", "sans_m", 22, CREAM),
             ("EquipoDiciembre2001, AntanO, XKillSwitchXxx, DTRocks (CC BY-SA 4.0)  ·  Barcex, Ggia, Matthiasberlin (CC BY-SA 3.0)", "sans", 20, MUTE),
             ("Luis Argerich (CC BY 2.0)  ·  International Monetary Fund (public domain)  ·  links in the description", "sans", 20, MUTE),
             ("MAPS  ·  Natural Earth (public domain)", "sans_m", 22, CREAM),
             ("SOURCES  ·  IMF, European Stability Mechanism, NPR, PBS, NBER — listed in the description", "sans_m", 22, CREAM),
             ("MUSIC AND SOUND  ·  original, made for this film", "sans_m", 22, CREAM),
             ("", "sans", 10, CREAM),
             ("Illustrations are explanatory, not data, unless a source is shown.", "corm_i", 34, GOLD_L)]
        y = 250
        for k, (ln, f, sz, c) in enumerate(L):
            rise(img, ln, f, sz, W / 2, y, t, 0.3 + 0.12 * k, c, track=120 if f.startswith("sans") else 0)
            y += sz * 1.9 + 8
        return img, dict(fade=s.fades(t, 0.6, 1.5), grain=6)
