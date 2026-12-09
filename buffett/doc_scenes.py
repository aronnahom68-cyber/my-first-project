"""Scenes for 'Warren Buffett - The Man Behind the Billions'.
Each scene: __init__(dur, lead, sp, txt) and frame(t) -> (PIL RGB, post kwargs).
dur = total scene length, lead = narration start offset, sp = speech length, txt = narration text."""
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from doc_core import *

GEO = json.load(open(os.path.join(HERE, "data", "geo.json")))


class Base:
    def __init__(s, dur, lead=0.8, sp=None, txt=""):
        s.dur, s.lead, s.sp, s.txt = dur, lead, sp if sp is not None else dur - lead, txt

    def P(s, phrase, frac=0.0):
        """Approximate time (scene-local) when `phrase` is spoken."""
        if not s.txt or phrase not in s.txt:
            return s.lead + frac * s.sp
        i = s.txt.index(phrase)
        return s.lead + s.sp * i / max(1, len(s.txt))

    def fades(s, t, fi=0.6, fo=0.6):
        return min(seg(t, 0, fi) if fi else 1, 1 - seg(t, s.dur - fo, s.dur) if fo else 1)


def stamp(img, s, x, y, t, t0, color=GOLD, size=26, anchor="lm", out=None):
    rise(img, s, "sans_m", size, x, y, t, t0, color, 0.8, 10, anchor, track=180, out=out)


def rule(img, x0, y, x1, u, color=GOLD, w=2, alpha=1.0):
    if u <= 0:
        return
    d = ImageDraw.Draw(img)
    c = mix(img.getpixel((int(x0), int(y))), color, alpha)
    d.line([(x0, y), (lerp(x0, x1, eo(u)), y)], fill=c, width=w)


def quote_card(img, q, who, t, t0, x=W / 2, y=H / 2, size=58, color=CREAM, maxw=1400, out=None, kind="corm_i"):
    n = para(img, "“" + q + "”", kind, size, x, y, t, t0, color, maxw, 1.25, 0.3, out=out)
    if who:
        rise(img, who, "sans_m", 24, x, y + n * size * 0.63 + 60, t, t0 + 0.3 * n + 0.4, GOLD, track=160, out=out)


# ====================================================================== ch.1
class Lamp(Base):
    """Black → market noise → a desk lamp in Omaha."""

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        r = np.random.default_rng(5)
        s.lines = []
        for j in range(7):
            y = np.cumsum(r.standard_normal(260)) * (6 + j)
            s.lines.append((y - y.mean(), r.random() * 0.6 + 0.2, j))
        s.dust = Dust(55, 7, (560, 200, 900, 700))
        # desk + papers + lamp silhouette, line art
        def art(d, ss, w):
            S = ss
            d.line([(300 * S, 820 * S), (1620 * S, 820 * S)], fill=255, width=w)
            for i in range(5):
                d.rectangle([(1100 + i * 4) * S, (800 - i * 14) * S, (1420 + i * 3) * S, (812 - i * 14) * S], outline=255, width=max(1, w // 2))
            d.line([(760 * S, 818 * S), (760 * S, 760 * S), (700 * S, 560 * S), (820 * S, 470 * S)], fill=255, width=w)
            d.polygon([(780 * S, 470 * S), (900 * S, 430 * S), (930 * S, 520 * S), (840 * S, 560 * S)], outline=255, width=w)
            d.ellipse([705 * S, 806 * S, 815 * S, 830 * S], outline=255, width=w)
        s.art = line_art(art, color=GOLD_D, width=3)

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        noise_a = sm(seg(t, 0.15, 1.1)) * (1 - sm(seg(t, s.P("they waited") - 1.0, s.P("they waited") + 1.5)))
        if noise_a > 0:
            for y, sp_, j in s.lines:
                off = int(t * 40 * sp_) % 60
                pts = [(x * 8 - off, 540 + (j - 3) * 70 + y[(x + int(t * 9 * sp_)) % 260] * 1.4) for x in range(0, 250)]
                c = mix(CHAR, (170, 70, 55) if j % 2 else (80, 150, 100), 0.8 * noise_a)
                d.line(pts, fill=c, width=2)
            img = img.filter(ImageFilter.GaussianBlur(2.2))
            # concrete moments behind "markets panicked / banks failed / everyone certain"
            crises = [("When markets panicked", "OCTOBER 19, 1987", "BLACK MONDAY"),
                      ("when banks failed", "SEPTEMBER 15, 2008", "LEHMAN BROTHERS FAILS"),
                      ("when everyone on television", "1999 \u2013 2000", "DOT-COM MANIA")]
            for k, (ph, date, head) in enumerate(crises):
                c0 = s.P(ph) - 0.15
                c1 = s.P(crises[k + 1][0]) - 0.3 if k + 1 < len(crises) else s.P("they waited") - 0.6
                if c0 - 0.1 <= t <= c1 + 0.4:
                    stamp(img, date, W / 2, 470, t, c0, GOLD_L, 26, "mm", out=(c1, c1 + 0.3))
                    rise(img, head, "sans_b", 58, W / 2, 545, t, c0 + 0.08, CREAM, 0.3, 10, track=120, out=(c1, c1 + 0.3))
        lamp_t = s.P("They waited", 0.4) if "They waited" in s.txt else s.P("they waited")
        la = sm(seg(t, lamp_t + 0.6, lamp_t + 2.0))
        if la > 0:
            z = lerp(1.0, 1.06, seg(t, lamp_t, s.dur))
            add_glow(img, 870, 560, 520 * z, (120, 82, 40), la, 1.7)
            add_glow(img, 870, 500, 180, (255, 210, 150), la * 0.8, 2.2)
            reveal(img, s.art, la, "radial", 0.9 * la, cx=0.45, cy=0.6, soft=0.5)
            put(img, silhouette(520, fill=(16, 15, 13), flip=True), 1180 + 30 * (1 - la), 822, la, "mb")
            s.dust.draw(img, t, la * 0.9)
        stamp(img, "OMAHA, NEBRASKA", 140, 960, t, s.P("He didn't run") + 0.2, GOLD, 24)
        return img, dict(fade=s.fades(t, 1.2, 0.0), grain=6)


class Announce(Base):
    def frame(s, t):
        img = dark_plate(0.2).copy()
        cy = 380
        stamp(img, "DECEMBER 1, 2026", W / 2, cy - 140, t, 0.3, GOLD, 26, "mm")
        rule(img, W / 2 - 160, cy - 100, W / 2 + 160, seg(t, 0.6, 1.6), GOLD_D)
        hl = "Berkshire Hathaway announces the passing of Warren E. Buffett"
        para(img, hl, "corm_b", 76, W / 2, cy, t, 0.8, CREAM, 1400, 1.15, 0.35, out=(s.P("His son") - 0.6, s.P("His son")))
        stamp(img, "— BERKSHIRE HATHAWAY INC.", W / 2, cy + 150, t, 1.8, MUTE, 22, "mm", out=(s.P("His son") - 0.6, s.P("His son")))
        stamp(img, "CHAIRMAN EMERITUS", W / 2, 840, t, s.P("chairman emeritus") - 0.2, GOLD_L, 26, "mm", out=(s.P("His son") - 0.6, s.P("His son")))
        t96 = s.P("He was ninety-six")
        a = sm(seg(t, t96, t96 + 1.2)) * (1 - sm(seg(t, s.P("His son") - 0.6, s.P("His son"))))
        text(img, "1930 — 2026", "disp", 64, W / 2, 760, GOLD, a, track=60)
        pa = sm(seg(t, 1.2, 2.6)) * (1 - sm(seg(t, s.P("His son") - 0.6, s.P("His son"))))
        tk, ts = s.P("Think about"), s.P("That's the story")
        ga = sm(seg(t, tk + 0.8, tk + 2.0)) * (1 - sm(seg(t, ts + 0.2, ts + 1.0)))
        if ga > 0:
            add_glow(img, W / 2 - 60, 640, 380, (70, 54, 30), 0.8 * ga)
            put(img, silhouette(560), W / 2, H + 6 - 14 * ga, ga, "mb")
        th = s.P("His son")
        quote_card(img, "Today, our family lost a father, grandfather, and great-grandfather.", "HOWARD BUFFETT, FAMILY STATEMENT", t, th + 0.5,
                   W / 2, 640, 50, CREAM, 1300, out=(s.P("Think about") + 0.5, s.P("Think about") + 1.4))
        tq = s.P("That's the story")
        para(img, "What does a man leave behind?", "corm_i", 72, W / 2, 560, t, tq + 0.6, GOLD_L, 1400)
        return img, dict(fade=s.fades(t, 0.5, 0.8), grain=6)


class Title(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(80, 9)

    def frame(s, t):
        img = dark_plate(0.6).copy()
        s.dust.draw(img, t, 0.7)
        pu = eo(seg(t, 0.0, 3.0))
        add_glow(img, 520, 620, 420, (70, 54, 30), 0.8 * pu)
        put(img, silhouette(760), 430 - 40 * (1 - pu) + 12 * seg(t, 0, s.dur), H + 10, 0.85 * pu, "mb")
        u = eo(seg(t, 0.4, 2.6))
        sc = lerp(1.08, 1.0, u)
        text(img, "WARREN BUFFETT", "disp", 112, 1220, 480, GOLD, u, track=120, scale=sc)
        add_glow(img, lerp(500, 1420, seg(t, 1.0, 3.2)), 480, 260, (90, 70, 30), 0.6 * math.sin(math.pi * seg(t, 1.0, 3.2)))
        rule(img, 1220 - 300, 575, 1220 + 300, seg(t, 1.6, 2.8), GOLD_D)
        rise(img, "THE MAN BEHIND THE BILLIONS", "sans_m", 30, 1220, 630, t, 2.0, CREAM, track=420)
        return img, dict(fade=s.fades(t, 0.8, 1.0), grain=6)


ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII"]


class Chapter(Base):
    def __init__(s, n, title, dur=4.6, hook=None):
        super().__init__(dur, 0, dur, "")
        s.n, s.title, s.hook = n, title, hook
        s.dust = Dust(40, 20 + n)

    def frame(s, t):
        img = dark_plate(0.4).copy()
        s.dust.draw(img, t, 0.5)
        rise(img, "CHAPTER " + ROMAN[s.n], "sans_m", 26, W / 2, 420, t, 0.3, GOLD, track=400)
        rule(img, W / 2 - 220, 475, W / 2 + 220, seg(t, 0.6, 1.8), GOLD_D)
        rise(img, s.title, "corm", 96, W / 2, 555, t, 0.7, CREAM, 1.2, 20)
        if s.hook:  # one curiosity line per chapter: a question the chapter answers
            rise(img, s.hook, "corm_i", 44, W / 2, 680, t, 1.7, GOLD_L, 1.0, 10)
        return img, dict(fade=s.fades(t, 0.7, 0.9), grain=6)


# ====================================================================== ch.2
def lonlat(lo, la, box):
    # box = (lo0, la0, lo1, la1, x0, y0, x1, y1) simple equirectangular w/ cos correction
    lo0, la0, lo1, la1, x0, y0, x1, y1 = box
    return x0 + (lo - lo0) / (lo1 - lo0) * (x1 - x0), y0 + (la1 - la) / (la1 - la0) * (y1 - y0)


NEB = [(-104.05, 43.0), (-98.5, 43.0), (-97.9, 42.85), (-97.2, 42.85), (-96.6, 42.6), (-96.4, 42.45), (-96.35, 42.2), (-96.1, 41.8),
       (-96.05, 41.5), (-95.9, 41.3), (-95.85, 40.9), (-95.75, 40.6), (-95.31, 40.0), (-102.05, 40.0), (-102.05, 41.0), (-104.05, 41.0)]
OMAHA = (-95.94, 41.26)


class BoyMap(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.box = (-126, 23, -66, 50, 0, 0, 3840, 2160 * 0.95)
        PW, PH = 3840, 2160

        def art(d, ss, w):
            pts = [lonlat(x, y, s.box) for x, y in GEO["us"][0]]
            d.line([(x * ss, y * ss) for x, y in pts] + [(pts[0][0] * ss, pts[0][1] * ss)], fill=255, width=w, joint="curve")
        s.us = line_art(art, PW, PH, 1, GOLD, 3)

        def art2(d, ss, w):
            pts = [lonlat(x, y, s.box) for x, y in NEB]
            d.polygon([(x * ss, y * ss) for x, y in pts], outline=255, width=w)
        s.ne = line_art(art2, PW, PH, 1, GOLD_L, 5)
        s.om = lonlat(*OMAHA, s.box)
        plate = Image.new("RGB", (PW, PH), CHAR)
        plate.paste(radial_plate((44, 38, 30), (12, 12, 11), w=PW // 4, h=PH // 4).resize((PW, PH)), (0, 0))
        s.plate = plate
        s.items = [("SIX-PACKS, SOLD BY THE BOTTLE", "He bought six-packs"), ("CHEWING GUM, DOOR TO DOOR", "He sold chewing gum"),
                   ("THE WASHINGTON POST ROUTE", "he delivered"), ("FIRST TAX RETURN — AGE 13", "He filed")]

    def frame(s, t):
        t_born = s.lead
        t_kid = s.P("Warren was the kind")
        plate = s.plate.copy()
        u_us = eio(seg(t, 0.2, 3.0))
        reveal(plate, s.us, u_us, "lr", 0.9)
        u_ne = seg(t, 2.6, 4.0)
        if u_ne > 0:
            pts = [lonlat(x, y, s.box) for x, y in NEB]
            ImageDraw.Draw(plate).polygon(pts, fill=mix(CHAR, GOLD_D, 0.35 * sm(u_ne)))
            reveal(plate, s.ne, sm(u_ne), "radial", 1.0, cx=s.om[0] / 3840, cy=s.om[1] / 2160, soft=0.4)
        # zoom from whole US to Nebraska
        z = lerp(1.0, 3.6, eio(seg(t, 2.0, 6.5)))
        ox, oy = s.om
        cx = lerp(1920, ox - 150, eio(seg(t, 2.0, 6.5)))
        cy = lerp(1100, oy, eio(seg(t, 2.0, 6.5)))
        cw, ch = 3840 / z, 2160 / z
        x0, y0 = clamp(cx - cw / 2, 0, 3840 - cw), clamp(cy - ch / 2, 0, 2160 - ch)
        img = plate.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
        px_, py_ = (ox - x0) / cw * W, (oy - y0) / ch * H
        pa = sm(seg(t, 4.5, 5.5))
        if pa > 0:
            pul = (t * 0.8) % 1
            add_glow(img, px_, py_, 40 + 60 * pul, GOLD, pa * (1 - pul))
            add_glow(img, px_, py_, 16, (255, 230, 170), pa)
            text(img, "OMAHA", "sans_b", 30, px_ + 34, py_ - 2, CREAM, pa, "lm", track=300)
        km = 1 - sm(seg(t, t_kid - 0.4, t_kid + 0.6))
        rise(img, "AUGUST 30, 1930", "sans_m", 28, 140, 900, t, max(5.2, s.P("on August")), GOLD, anchor="lm", track=260, out=(t_kid - 0.6, t_kid))
        rise(img, "Born in Omaha, Nebraska", "corm_i", 54, 140, 960, t, max(5.4, s.P("on August") + 0.3), CREAM, anchor="lm", out=(t_kid - 0.6, t_kid))
        img = Image.blend(paper_plate(), img, km) if km < 1 else img
        if t > t_kid - 0.4:
            ia = 1 - km
            for i, (lab, ph) in enumerate(s.items):
                t0 = max(t_kid + 0.4, s.P(ph) - 0.3)
                x = 330 + i * 420
                u = eo(seg(t, t0, t0 + 0.8))
                if u <= 0:
                    continue
                act = u * (1 - sm(seg(t, nxt, nxt + 0.6))) if i < 4 else 0.0
                if act > 0:
                    add_glow(img, x - 20, y + 30, 520, (255, 236, 200), 0.16 * act, 1.4)
                u = u * spot
                d = ImageDraw.Draw(img)
                yy = 540 + 30 * (1 - u)
                col = mix(PAPER, INK, u * ia)
                d.rounded_rectangle([x - 170, yy - 190, x + 170, yy + 190], 10, outline=mix(PAPER, GOLD_D, u * ia), width=2)
                self_icon(d, i, x, yy - 40, col)
                for j, ln in enumerate(wrap(lab, "sans_m", 21, 290)):
                    text(img, ln, "sans_m", 21, x, yy + 110 + j * 30, INK, u * ia, track=120)
            rise(img, "A KID WHO COUNTED THINGS", "sans_m", 26, W / 2, 200, t, t_kid + 0.2, GOLD_D, track=320)
        return img, dict(fade=s.fades(t, 0.8, 0.6), grain=6)


def self_icon(d, i, x, y, c):
    if i == 0:  # six bottles
        for k in range(6):
            bx = x - 100 + (k % 3) * 70 + (k // 3) * 20
            by = y - 30 + (k // 3) * 30
            d.rounded_rectangle([bx - 12, by - 20, bx + 12, by + 50], 6, outline=c, width=3)
            d.rectangle([bx - 5, by - 45, bx + 5, by - 20], outline=c, width=3)
    elif i == 1:  # gum packs
        for k in range(3):
            d.rounded_rectangle([x - 90 + k * 50, y - 50 + k * 18, x + 10 + k * 50, y + 0 + k * 18], 5, outline=c, width=3)
    elif i == 2:  # newspaper
        d.rectangle([x - 90, y - 70, x + 90, y + 60], outline=c, width=3)
        d.rectangle([x - 75, y - 55, x + 75, y - 30], fill=c)
        for k in range(5):
            d.line([(x - 75, y - 15 + k * 14), (x + (75 if k % 2 else 20), y - 15 + k * 14)], fill=c, width=2)
    else:  # tax form
        d.rectangle([x - 70, y - 80, x + 70, y + 70], outline=c, width=3)
        d.text((x - 50, y - 70), "1040", fill=c, font=fnt("mono", 26))
        for k in range(5):
            d.line([(x - 55, y - 20 + k * 16), (x + 55, y - 20 + k * 16)], fill=c, width=2)


class FirstStock(Base):
    def frame(s, t):
        img = paper_plate(seed=2).copy()
        d = ImageDraw.Draw(img)
        # certificate
        u = eo(seg(t, 0.2, 1.2))
        if u > 0:
            c = mix(PAPER, INK, u)
            g = mix(PAPER, GOLD_D, u)
            x0, y0 = 160, 210 + 20 * (1 - u)
            d.rectangle([x0, y0, x0 + 640, y0 + 380], outline=g, width=3)
            d.rectangle([x0 + 14, y0 + 14, x0 + 626, y0 + 366], outline=g, width=1)
            text(img, "CITIES SERVICE COMPANY", "serif_b", 40, x0 + 320, y0 + 80, INK, u, track=40)
            text(img, "PREFERRED STOCK", "sans_m", 22, x0 + 320, y0 + 130, GOLD_D, u, track=380)
            text(img, "3", "disp", 120, x0 + 320, y0 + 235, INK, u)
            text(img, "SHARES", "sans_m", 22, x0 + 320, y0 + 320, INK, u, track=380)
            stamp(img, "1942 · AGE 11", x0, y0 + 430, t, 0.6, GOLD_D, 24)
            stamp(img, "+ 3 SHARES FOR HIS SISTER, DORIS", x0, y0 + 475, t, s.P("and three for"), INK, 20)
        # price path (schematic)
        cx0, cy0, cw, ch = 960, 260, 800, 420
        pts = [(0, .55), (.08, .6), (.16, .8), (.26, .9), (.36, .78), (.44, .5), (.5, .48)]
        after = [(.5, .48), (.62, .38), (.72, .3), (.82, .2), (.92, .08), (1.0, .02)]
        t_drop = s.P("The price dropped")
        t_sold = s.P("he sold")
        t_up = s.P("and then watched")
        u1 = seg(t, t_drop - 0.2, t_sold + 0.4)
        d.line([(cx0, cy0 + ch), (cx0 + cw, cy0 + ch)], fill=mix(PAPER, MUTE, seg(t, t_drop - 1, t_drop)), width=2)

        def path(ps, u, col, w):
            if u <= 0:
                return
            n = len(ps) - 1
            k = u * n
            out = [ps[0]]
            for i in range(1, n + 1):
                if i <= k:
                    out.append(ps[i])
                else:
                    f = k - (i - 1)
                    a, b = ps[i - 1], ps[i]
                    out.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f)))
                    break
            d.line([(cx0 + x * cw, cy0 + y * ch) for x, y in out], fill=col, width=w, joint="curve")
        path(pts, eio(u1), INK, 5)
        if t > t_sold:
            x, y = cx0 + .5 * cw, cy0 + .48 * ch
            a = sm(seg(t, t_sold, t_sold + 0.5))
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=mix(PAPER, RED, a))
            text(img, "SOLD", "sans_b", 24, x, y + 40, RED, a, track=200)
        u2 = seg(t, t_up, t_up + 2.5)
        if u2 > 0:
            n = 40
            for i in range(int(n * eio(u2))):
                a0 = after[0]
                f0, f1 = i / n, (i + 0.5) / n
                def at(f):
                    k = f * (len(after) - 1)
                    j = min(int(k), len(after) - 2)
                    r = k - j
                    return (lerp(after[j][0], after[j + 1][0], r), lerp(after[j][1], after[j + 1][1], r))
                p0, p1 = at(f0), at(f1)
                d.line([(cx0 + p0[0] * cw, cy0 + p0[1] * ch), (cx0 + p1[0] * cw, cy0 + p1[1] * ch)], fill=GOLD_D, width=4)
            text(img, "without him", "corm_i", 40, cx0 + 0.86 * cw, cy0 - 10, GOLD_D, sm(seg(t, t_up + 1.5, t_up + 2.5)))
        # lessons
        for i, (ph, ln) in enumerate([("Don't fixate", "Don’t fixate on what you paid."), ("Don't grab", "Don’t grab a small, quick gain."),
                                      ("And when you're", "Treat other people’s money seriously.")]):
            rise(img, ln, "corm_i", 46, 960, 780 + i * 66, t, s.P(ph) - 0.1, INK, anchor="lm")
        return img, dict(fade=s.fades(t, 0.6, 0.6), grain=4, vig=0.7)


class Graham(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(40, 12)

    def frame(s, t):
        img = dark_plate(0.5).copy()
        t_idea = s.P("Graham's idea")
        t_offer = s.P("Buffett offered")
        bk = 1 - sm(seg(t, t_idea - 0.3, t_idea + 0.6))
        if bk > 0:
            d = ImageDraw.Draw(img)
            u = eo(seg(t, 0.3, 1.6))
            x, y = 700, 540 + 30 * (1 - u)
            col = mix(CHAR, CREAM, u * bk * 0.92)
            d.rectangle([x - 230, y - 320, x + 230, y + 320], fill=col)
            d.rectangle([x - 250, y - 320, x - 228, y + 320], fill=mix(CHAR, (180, 168, 140), u * bk))
            d.rectangle([x - 190, y - 250, x + 190, y - 246], fill=mix(CHAR, GOLD_D, u * bk))
            text(img, "The", "serif_i", 40, x, y - 170, INK, u * bk)
            text(img, "INTELLIGENT", "serif_b", 54, x, y - 110, INK, u * bk, track=60)
            text(img, "INVESTOR", "serif_b", 54, x, y - 50, INK, u * bk, track=60)
            text(img, "BENJAMIN GRAHAM", "sans_m", 22, x, y + 200, INK, u * bk, track=300)
            add_glow(img, x, y - 100, 420, (60, 48, 30), 0.5 * u * bk)
            stamp(img, "READ AT 19", 1100, 420, t, s.lead + 0.6, GOLD, 26, out=(t_idea - 0.4, t_idea))
            stamp(img, "HARVARD BUSINESS SCHOOL — REJECTED", 1100, 500, t, s.P("Harvard"), MUTE, 22, out=(t_idea - 0.4, t_idea))
            stamp(img, "COLUMBIA — STUDIED UNDER GRAHAM", 1100, 560, t, s.P("So he went"), CREAM, 22, out=(t_idea - 0.4, t_idea))
        # margin of safety diagram
        ma = sm(seg(t, t_idea, t_idea + 0.8)) * (1 - sm(seg(t, t_offer - 0.3, t_offer + 0.4)))
        if ma > 0:
            d = ImageDraw.Draw(img)
            x0, x1, yv = 240, 1680, 430
            d.line([(x0, yv), (x0 + (x1 - x0) * eo(seg(t, t_idea + 0.3, t_idea + 1.5)), yv)], fill=mix(CHAR, GOLD, ma), width=4)
            text(img, "WHAT THE BUSINESS IS WORTH", "sans_m", 22, x0, yv - 36, GOLD, ma, "lm", track=200)
            tp = s.P("A stock is not")
            up = seg(t, tp, s.P("Leave yourself") + 1.0)
            pts = []
            for i in range(0, int(220 * up) + 1):
                xx = x0 + i * (x1 - x0) / 220
                yy = yv + 40 + 120 * math.sin(i * 0.11) + 60 * math.sin(i * 0.37 + 1) + (170 if 120 < i < 175 else 0) * math.sin((i - 120) / 55 * math.pi)
                pts.append((xx, yy))
            if len(pts) > 1:
                d.line(pts, fill=mix(CHAR, CREAM, ma), width=3, joint="curve")
            text(img, "PRICE", "sans_m", 22, x0, yv + 250, CREAM, ma * sm(seg(t, tp, tp + 1)), "lm", track=200)
            tm = s.P("Leave yourself")
            mu = sm(seg(t, tm - 0.4, tm + 0.6))
            if mu > 0:
                xm = x0 + 150 * (x1 - x0) / 220
                ym = yv + 40 + 120 * math.sin(150 * 0.11) + 60 * math.sin(150 * 0.37 + 1) + 170 * math.sin(30 / 55 * math.pi)
                d.line([(xm, yv + 6), (xm, ym - 8)], fill=mix(CHAR, GOLD_L, mu * ma), width=3)
                text(img, "MARGIN OF SAFETY", "sans_b", 28, xm + 24, (yv + ym) / 2, GOLD_L, mu * ma, "lm", track=220)
            rise(img, "A stock is a piece of a business.", "corm_i", 60, W / 2, 860, t, tp + 0.3, CREAM, out=(t_offer - 0.3, t_offer + 0.3))
        # offer / hired
        if t > t_offer - 0.3:
            stamp(img, "OFFERED TO WORK FOR FREE", W / 2, 440, t, t_offer, MUTE, 26, "mm")
            rise(img, "Graham said no.", "corm_i", 64, W / 2, 520, t, s.P("Graham said no"), CREAM)
            rise(img, "1954", "disp", 120, W / 2, 680, t, s.P("in 1954") - 0.2, GOLD)
            rise(img, "HIRED BY BENJAMIN GRAHAM", "sans_m", 24, W / 2, 780, t, s.P("Graham finally"), GOLD_L, track=300)
        s.dust.draw(img, t, 0.4)
        return img, dict(fade=s.fades(t, 0.6, 0.8), grain=6)


# ====================================================================== ch.3
class Ledger(Base):
    def frame(s, t):
        img = paper_plate(seed=4).copy()
        d = ImageDraw.Draw(img)
        lu = eo(seg(t, 0.1, 1.4))
        for i in range(12):
            y = 220 + i * 54
            d.line([(240, y), (240 + 1440 * lu, y)], fill=mix(PAPER, (170, 160, 140), 0.6), width=1)
        d.line([(1300, 190), (1300, 190 + 640 * lu)], fill=mix(PAPER, RED, 0.4), width=2)
        text(img, "BUFFETT PARTNERSHIP", "sans_b", 30, 260, 170, INK, lu, "lm", track=300)
        text(img, "OMAHA · 1956", "sans_m", 22, 1680, 170, GOLD_D, lu, "rm", track=260)
        rows = [("Family & friends", "$105,000", s.P("with money from")), ("W. E. Buffett", "$100", s.P("His own contribution")),
                ("Total", "$105,100", s.P("His own contribution") + 1.5)]
        for i, (a, b, t0) in enumerate(rows):
            y = 302 + i * 108
            typewriter(img, a, "serif_i", 50, 280, y, t, t0, 22, INK)
            u = sm(seg(t, t0 + 0.5, t0 + 1.0))
            text(img, b, "serif_m", 50, 1600, y, RED if i == 1 else INK, u, "rm")
        # bar
        tb = s.P("His own contribution") + 0.5
        bu = eo(seg(t, tb, tb + 1.5))
        if bu > 0:
            d.rectangle([240, 760, 240 + 1440 * bu, 800], fill=mix(PAPER, (120, 110, 95), 0.8))
            d.rectangle([240, 760, 240 + max(2, 1440 * 100 / 105100), 800], fill=RED)
            text(img, "His share: about one-tenth of one percent", "corm_i", 40, 240, 850, INK, sm(seg(t, tb + 1.2, tb + 2.2)), "lm")
        tm = s.P("But here's")
        if t > tm - 0.6:
            a = sm(seg(t, tm - 0.6, tm + 0.6))
            img = Image.blend(img, dark_plate(0.4), a)
            rise(img, "It began as a mistake.", "corm_i", 78, W / 2, 540, t, s.P("began as a mistake") - 0.3, CREAM)
        return img, dict(fade=s.fades(t, 0.6, 0.6), grain=4, vig=0.8)


class Mill(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.win = []

        def art(d, ss, w):
            S = ss
            d.line([(80 * S, 760 * S), (1840 * S, 760 * S)], fill=255, width=w)
            d.rectangle([260 * S, 420 * S, 1500 * S, 760 * S], outline=255, width=w)
            d.line([(240 * S, 420 * S), (880 * S, 330 * S), (1520 * S, 420 * S)], fill=255, width=w)
            d.rectangle([1560 * S, 160 * S, 1630 * S, 760 * S], outline=255, width=w)
            for r in range(3):
                for c in range(16):
                    d.rectangle([(300 + c * 74) * S, (460 + r * 92) * S, (346 + c * 74) * S, (520 + r * 92) * S], outline=255, width=max(1, w // 2))
        for r in range(3):
            for c in range(16):
                s.win.append((300 + c * 74, 460 + r * 92))
        s.art = line_art(art, color=GOLD, width=2)
        rng = np.random.default_rng(4)
        s.order = rng.permutation(len(s.win))

    def frame(s, t):
        img = dark_plate(0.2).copy()
        d = ImageDraw.Draw(img)
        t_dark = s.P("The textile business")
        t_close = s.P("mills finally closed")
        t_yet = s.P("And yet")
        dark_u = seg(t, t_dark, t_close + 0.5)
        on = sm(seg(t, 1.2, 2.5))
        n_off = int(dark_u * len(s.win))
        for k, (x, y) in enumerate(s.win):
            lit = on * (0 if np.where(s.order == k)[0][0] < n_off else 1)
            if lit > 0:
                d.rectangle([x + 2, y + 2, x + 44, y + 58], fill=mix(CHAR, (220, 170, 90), 0.75 * lit))
        reveal(img, s.art, eio(seg(t, 0.1, 2.2)), "lr", 0.9)
        # smoke
        sa = 1 - dark_u
        for i in range(6):
            ph = (t * 0.15 + i / 6) % 1
            add_glow(img, 1595 + 60 * ph + 20 * math.sin(t + i), 140 - 260 * ph, 30 + 70 * ph, (70, 66, 60), 0.5 * sa * (1 - ph))
        stamp(img, "BERKSHIRE HATHAWAY · NEW BEDFORD, MASSACHUSETTS", 260, 840, t, 0.8, CREAM, 24)
        stamp(img, "EARLY 1960s — THE PARTNERSHIP STARTS BUYING", 260, 890, t, s.P("started buying"), GOLD, 20, out=(s.P("Irritated") - 0.4, s.P("Irritated")))
        stamp(img, "1965 — BUFFETT TAKES CONTROL", 260, 890, t, s.P("Irritated"), GOLD, 20, out=(t_dark - 0.4, t_dark))
        stamp(img, "1985 — TEXTILE OPERATIONS CLOSE", 260, 890, t, t_close - 0.3, RED, 20, out=(t_yet - 0.3, t_yet + 0.3))
        rise(img, "“The dumbest stock I ever bought.”", "corm_i", 52, 260, 210, t, s.P("Decades later"), CREAM, anchor="lm", out=(t_yet - 0.4, t_yet))
        if t > t_yet - 0.2:
            a = sm(seg(t, t_yet - 0.2, t_yet + 1.0))
            add_glow(img, 880, 560, 700, (120, 90, 40), 0.6 * a)
            rise(img, "The mistake became the vessel.", "corm_i", 66, W / 2, 210, t, t_yet + 0.4, GOLD_L)
        return img, dict(fade=s.fades(t, 0.6, 0.6), grain=7)


class Hub(Base):
    NODES = [("INSURANCE", -0.0, 0.0), ("SEE'S CANDIES", 1972, 0), ("GEICO", 1996, 0), ("COCA-COLA STAKE", 1988, 0),
             ("BNSF RAILWAY", 2010, 0), ("BERKSHIRE HATHAWAY ENERGY", 0, 0)]

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.pos = []
        for i in range(6):
            ang = -math.pi / 2 + i * 2 * math.pi / 6
            s.pos.append((W / 2 + 520 * math.cos(ang), 520 + 330 * math.sin(ang)))
        r = np.random.default_rng(2)
        s.pp = r.random(40)

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        t_owner = s.P("Now, this is important")
        t_quote = s.P("Our favorite")
        t_circle = s.P("He stayed inside")
        hub_a = 1 - sm(seg(t, t_owner - 0.3, t_owner + 0.5))
        times = [s.lead, s.P("A candy company"), s.P("A car insurer"), s.P("Then he started") + 0.6, s.P("Later, a railroad"), s.P("Later, a railroad") + 0.8]
        labels = ["INSURANCE", "SEE'S CANDIES", "GEICO", "COCA-COLA (STAKE)", "BNSF RAILWAY", "ENERGY & UTILITIES"]
        cx, cy = W / 2, 520
        if hub_a > 0:
            ca = sm(seg(t, 0.2, 1.0)) * hub_a
            add_glow(img, cx, cy, 200, (110, 80, 30), ca)
            d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], outline=mix(CHAR, GOLD, ca), width=3)
            text(img, "BERKSHIRE", "sans_b", 30, cx, cy - 18, CREAM, ca, track=260)
            text(img, "HATHAWAY", "sans_b", 30, cx, cy + 22, CREAM, ca, track=260)
            for i, (lab, t0) in enumerate(zip(labels, times)):
                u = eo(seg(t, t0, t0 + 0.9)) * hub_a
                if u <= 0:
                    continue
                x, y = s.pos[i]
                xx, yy = lerp(cx, x, u), lerp(cy, y, u)
                d.line([(cx + (xx - cx) * 120 / max(1, math.hypot(xx - cx, yy - cy)), cy + (yy - cy) * 120 / max(1, math.hypot(xx - cx, yy - cy))), (xx, yy)],
                       fill=mix(CHAR, GOLD_D, u), width=2)
                d.ellipse([xx - 10, yy - 10, xx + 10, yy + 10], fill=mix(CHAR, GOLD if i else GOLD_L, u))
                text(img, lab, "sans_m", 24, xx, yy + (40 if y >= cy else -40), CREAM, u, track=200)
            # float particles: insurance -> hub
            fa = sm(seg(t, s.P("float") - 0.5, s.P("float") + 0.5)) * hub_a
            if fa > 0:
                x, y = s.pos[0]
                for p in s.pp:
                    f = (p + t * 0.35) % 1
                    add_glow(img, lerp(x, cx, f), lerp(y + 10, cy - 120, f), 10, GOLD_L, fa * math.sin(math.pi * f))
                text(img, "FLOAT", "sans_b", 22, x + 70, (y + cy) / 2 - 40, GOLD_L, fa, "lm", track=300)
        # business owner / quote
        if t_owner - 0.3 < t < t_circle + 0.3:
            rise(img, "NOT A STOCK PICKER.", "sans_b", 40, W / 2, 380, t, t_owner + 0.6, MUTE, track=260, out=(t_quote - 0.4, t_quote))
            rise(img, "A BUSINESS OWNER.", "sans_b", 56, W / 2, 470, t, s.P("He thought of himself") , GOLD, track=260, out=(t_quote - 0.4, t_quote))
            quote_card(img, "Our favorite holding period is forever.", "SHAREHOLDER LETTER, 1988", t, t_quote, W / 2, 500, 72, CREAM, out=(t_circle - 0.4, t_circle + 0.1))
        if t > t_circle - 0.2:
            a = sm(seg(t, t_circle, t_circle + 1.0))
            r = 300 * eo(seg(t, t_circle, t_circle + 1.4))
            d.ellipse([cx - r, 540 - r, cx + r, 540 + r], outline=mix(CHAR, GOLD, a), width=3)
            text(img, "CIRCLE OF COMPETENCE", "sans_b", 26, cx, 540 - 380, GOLD, a, track=300)
            for i, w_ in enumerate(["insurance", "candy", "railroads", "soft drinks", "utilities"]):
                ang = i * 1.256
                text(img, w_, "corm_i", 40, cx + 160 * math.cos(ang), 540 + 140 * math.sin(ang), CREAM, a * sm(seg(t, t_circle + 0.5 + i * 0.2, t_circle + 1.2 + i * 0.2)))
            tt = s.P("That meant passing")
            for i, w_ in enumerate(["search", "e-commerce", "social media", "chips"]):
                ang = 0.4 + i * 1.6
                rr = 520 + 30 * math.sin(t + i)
                text(img, w_, "corm_i", 36, cx + rr * math.cos(ang), 540 + 0.75 * rr * math.sin(ang), MUTE, 0.8 * sm(seg(t, tt + i * 0.3, tt + 1 + i * 0.3)))
            rise(img, "“Missed some of the great companies of his era.”", "corm_i", 40, W / 2, 1000, t, s.P("He said plainly"), GOLD_L)
        return img, dict(fade=s.fades(t, 0.5, 0.6), grain=6)


class FearGreed(Base):
    def frame(s, t):
        img = dark_plate(0.2).copy()
        d = ImageDraw.Draw(img)
        t_oct = s.P("In October 2008")
        t_hl = s.P("Buy American")
        # crash line
        u = seg(t, 0.2, t_oct + 2.0)
        pts = []
        for i in range(int(300 * u)):
            x = 120 + i * 5.6
            y = 380 + 40 * math.sin(i * 0.15) + (0 if i < 170 else (i - 170) ** 1.35 * 1.4) + 14 * math.sin(i * 1.7)
            pts.append((x, min(980, y)))
        if len(pts) > 1:
            d.line(pts, fill=mix(CHAR, (150, 50, 45), 0.8), width=3, joint="curve")
        img = img.filter(ImageFilter.GaussianBlur(1.2)) if t < t_oct else img
        quote_card(img, "Be fearful when others are greedy, and greedy only when others are fearful.", "SHAREHOLDER LETTER, 1986", t, s.P("Be fearful") - 0.2,
                   W / 2, 470, 60, CREAM, 1300, out=(t_oct - 0.5, t_oct + 0.2))
        stamp(img, "OCTOBER 2008 · FINANCIAL CRISIS", W / 2, 250, t, t_oct + 0.2, (190, 80, 70), 26, "mm")
        t_op = s.P("he wrote an op-ed")
        if t > t_op - 0.6:
            a = eo(seg(t, t_op - 0.6, t_op + 0.4))
            pw, ph = 1080, 460
            if a <= 0.01:
                return img, dict(fade=s.fades(t, 0.5, 0.7), grain=7)
            x0, y0 = W / 2 - pw / 2, 330 + 30 * (1 - a)
            d = ImageDraw.Draw(img)
            d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=mix(CHAR, PAPER, a))
            d.line([(x0 + 60, y0 + 110), (x0 + pw - 60, y0 + 110)], fill=mix(PAPER, INK, a * 0.6), width=1)
            text(img, "OP-ED · THE NEW YORK TIMES", "sans_m", 20, W / 2, y0 + 72, INK, a, track=300)
            text(img, "Buy American. I Am.", "disp", 96, W / 2, y0 + 230, INK, a * sm(seg(t, t_hl - 0.6, t_hl + 0.3)))
            text(img, "By Warren E. Buffett", "serif_i", 34, W / 2, y0 + 340, INK, a)
            for k in range(3):
                d.line([(x0 + 120, y0 + 395 + k * 18), (x0 + pw - 120 - k * 140, y0 + 395 + k * 18)], fill=mix(PAPER, (150, 140, 120), a), width=2)
        return img, dict(fade=s.fades(t, 0.5, 0.7), grain=7)


class Compound(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(40, 31, color=WHITE)

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        t_snow = s.P("He compared it")
        t_chart = s.P("By his 2024")
        t_late = s.P("A lot of the size")
        # opening: small dots growing (compounding)
        if t < t_snow + 0.3:
            a = 1 - sm(seg(t, t_snow - 0.4, t_snow + 0.3))
            v = 1.0
            for i in range(26):
                x = 200 + i * 60
                ui = sm(seg(t, 0.3 + i * 0.12, 0.8 + i * 0.12))
                r = 3 + v
                v *= 1.2
                add_glow(img, x, 560, r * 2.2 * ui + 1, GOLD_L, a * ui)
            rise(img, "Small gains, left alone, for a very long time.", "corm_i", 54, W / 2, 800, t, s.P("Small gains"), CREAM, out=(t_snow - 0.4, t_snow))
        # snowball on a long hill
        if t_snow - 0.3 < t < t_chart + 0.3:
            a = sm(seg(t, t_snow - 0.3, t_snow + 0.4)) * (1 - sm(seg(t, t_chart - 0.4, t_chart + 0.3)))
            d.line([(80, 260), (1840, 900)], fill=mix(CHAR, WHITE, 0.7 * a), width=3)
            f = eio(seg(t, t_snow, t_chart))
            x = lerp(140, 1700, f)
            y = 260 + (x - 80) * (640 / 1760)
            r = lerp(10, 90, f ** 1.6)
            nx, ny = 0.342, -0.94
            cx_, cy_ = x + nx * r, y + ny * r
            d.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=mix(CHAR, WHITE, a))
            add_glow(img, cx_, cy_, r * 2.2, (90, 90, 95), a * 0.6)
            s.dust.draw(img, t, a * 0.6)
            rise(img, "WET SNOW. A REALLY LONG HILL.", "sans_m", 26, 140, 980, t, s.P("You need wet"), CREAM, anchor="lm", track=320, out=(t_chart - 0.5, t_chart))
        # chart
        if t > t_chart - 0.3:
            a = sm(seg(t, t_chart - 0.3, t_chart + 0.5))
            x0, y0, x1, y1 = 220, 860, 1640, 200
            d.line([(x0, y0), (x1, y0)], fill=mix(CHAR, MUTE, a), width=2)
            for yr in range(1965, 2025, 10):
                x = lerp(x0, x1, (yr - 1965) / 59)
                text(img, str(yr), "sans", 20, x, y0 + 30, MUTE, a)
            u = eio(seg(t, t_chart + 0.2, t_late))
            n = int(200 * u)
            bp, sp = [], []
            for i in range(n + 1):
                f = i / 200
                wig = 0.012 * math.sin(f * 60) * (1 - f)
                bp.append((lerp(x0, x1, f), y0 - (y0 - y1) * (4.74 / 5.0) * (f ** 0.82 + wig)))
                sp.append((lerp(x0, x1, f), y0 - (y0 - y1) * (2.59 / 5.0) * (f + 0.6 * wig)))
            if n > 1:
                d.line(sp, fill=mix(CHAR, MUTE, a), width=3)
                d.line(bp, fill=mix(CHAR, GOLD, a), width=5, joint="curve")
            la = sm(seg(t, t_late - 0.5, t_late + 1.5))
            text(img, "BERKSHIRE: MORE THAN +5,000,000%", "sans_b", 28, x1 - 10, y1 - 30, GOLD_L, la, "rm", track=120)
            text(img, "S&P 500, DIVIDENDS INCLUDED", "sans_m", 22, x1 - 10, y0 - 60, MUTE, la, "rm", track=160)
            text(img, "Per-share market value, 1965–2024 · log scale, illustrative path · source: 2024 shareholder letter", "serif_i", 26, x0, 140, MUTE, a, "lm")
            text(img, "about 20% a year", "corm_i", 60, x0 + 40, 330, CREAM, sm(seg(t, s.P("roughly twenty"), s.P("roughly twenty") + 1)), "lm")
        return img, dict(fade=s.fades(t, 0.5, 0.7), grain=6)


# ====================================================================== ch.4
class Munger(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(50, 41)

    def frame(s, t):
        img = dark_plate(0.6).copy()
        t_met = s.P("In 1959")
        t_cig = s.P("Graham had taught")
        t_push = s.P("Munger pushed")
        u = eio(seg(t, t_met, t_met + 2.2))
        a = 1 - sm(seg(t, t_cig - 0.5, t_cig + 0.2))
        if a > 0:
            a1 = a * sm(seg(t, 0.3, 1.2))
            a2 = a * sm(seg(t, s.P("Charlie Munger") - 0.4, s.P("Charlie Munger") + 0.5))
            put(img, silhouette(380), lerp(260, 620, u), 1000, a1, "mb")
            put(img, silhouette(400, fill=(30, 28, 25), flip=True, glasses=True), lerp(1660, 1300, u), 1000, a2, "mb")
            add_glow(img, lerp(300, 600, u), 470, 240, (120, 86, 40), 0.7 * a * sm(seg(t, 0.3, 1.2)))
            add_glow(img, lerp(1620, 1320, u), 470, 240, (120, 86, 40), 0.7 * a * sm(seg(t, s.P("Charlie Munger") - 0.4, s.P("Charlie Munger") + 0.5)))
            text(img, "WARREN BUFFETT", "sans_b", 36, lerp(300, 600, u), 470, CREAM, a * sm(seg(t, 0.3, 1.2)), track=240)
            text(img, "CHARLIE MUNGER", "sans_b", 36, lerp(1620, 1320, u), 470, CREAM, a * sm(seg(t, s.P("Charlie Munger") - 0.4, s.P("Charlie Munger") + 0.5)), track=240)
            rise(img, "OMAHA · 1959", "sans_m", 26, W / 2, 360, t, t_met + 0.3, GOLD, track=360, out=(t_cig - 0.5, t_cig))
            rise(img, "Lawyer · Omaha-born · moved to Los Angeles", "corm_i", 40, 1320, 540, t, s.P("a lawyer"), MUTE, out=(t_cig - 0.5, t_cig))
            rise(img, "Both worked at the Buffett family grocery — years apart", "corm_i", 46, W / 2, 250, t, s.P("As boys"), CREAM, out=(t_cig - 0.5, t_cig))
        if t > t_cig - 0.3:
            ca = sm(seg(t, t_cig - 0.3, t_cig + 0.6))
            d = ImageDraw.Draw(img)
            x, y = 760, 600
            d.rounded_rectangle([x, y - 26, x + 300, y + 26], 18, outline=mix(CHAR, CREAM, ca), width=3)
            d.line([(x + 230, y - 26), (x + 230, y + 26)], fill=mix(CHAR, GOLD_D, ca), width=2)
            add_glow(img, x + 4, y, 22, (230, 110, 50), ca)
            for i in range(30):
                f = ((t - t_cig) * 0.3 + i / 30) % 1
                add_glow(img, x - 10 + 40 * math.sin(f * 7 + i) * f, y - 30 - 330 * f, 14 + 30 * f, (90, 88, 84), 0.35 * ca * (1 - f))
            rise(img, "“CIGAR BUTTS”", "sans_b", 40, W / 2, 300, t, t_cig + 0.3, GOLD, track=300)
            rise(img, "one last puff left", "corm_i", 48, W / 2, 800, t, s.P("one last puff"), CREAM)
            if t > t_push - 0.3:
                pa = sm(seg(t, t_push - 0.3, t_push + 0.8))
                ImageDraw.Draw(img).line([(x - 60, y + 80), (x + 360, y - 80)], fill=mix(CHAR, RED, pa), width=6)
        s.dust.draw(img, t, 0.4)
        return img, dict(fade=s.fades(t, 0.6, 0.7), grain=6)


class Sees(Base):
    def frame(s, t):
        img = paper_plate(seed=6).copy()
        d = ImageDraw.Draw(img)
        t_q = s.P("Buffett later put")
        a = 1 - sm(seg(t, t_q - 0.5, t_q + 0.2))
        if a > 0:
            u = eo(seg(t, 0.2, 1.4))
            x, y = 620, 560
            bc = mix(PAPER, INK, u * a)
            d.rectangle([x - 300, y - 120, x + 300, y + 180], outline=bc, width=4)
            lid = eio(seg(t, 1.2, 2.6))
            ly = y - 120 - 220 * lid
            d.rectangle([x - 310, ly - 30, x + 310, ly + 4], outline=bc, width=4)
            for r in range(2):
                for c in range(5):
                    cx_, cy_ = x - 220 + c * 110, y - 40 + r * 120
                    if lid > 0.3:
                        d.ellipse([cx_ - 40, cy_ - 40, cx_ + 40, cy_ + 40], fill=mix(PAPER, (92, 58, 38), a * sm((lid - 0.3) / 0.7)))
            text(img, "SEE’S CANDIES", "sans_b", 40, 1200, 360, INK, a * u, "lm", track=300)
            rise(img, "1972", "disp", 110, 1200, 480, t, 0.6, RED, anchor="lm", out=(t_q - 0.5, t_q))
            rise(img, "about $25 million", "corm_i", 56, 1200, 590, t, s.P("for about"), INK, anchor="lm", out=(t_q - 0.5, t_q))
            rise(img, "Loyal customers. Pricing power.", "corm_i", 48, 1200, 690, t, s.P("But See's"), GOLD_D, anchor="lm", out=(t_q - 0.5, t_q))
            rise(img, "Far more cash back than it cost.", "corm_i", 48, 1200, 760, t, s.P("It went on"), INK, anchor="lm", out=(t_q - 0.5, t_q))
        if t > t_q - 0.4:
            quote_card(img, "It’s far better to buy a wonderful company at a fair price than a fair company at a wonderful price.",
                       "SHAREHOLDER LETTER, 1989", t, t_q + 0.2, W / 2, 470, 62, INK, 1400)
            rise(img, "He credited Charlie.", "corm_i", 46, W / 2, 800, t, s.P("And he gave"), RED)
        return img, dict(fade=s.fades(t, 0.6, 0.7), grain=4, vig=0.8)


class Stage(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        r = np.random.default_rng(8)
        s.crowd = [(r.random() * W, 820 + r.random() * 260, 3 + r.random() * 9, r.random() * 6) for _ in range(160)]

    def frame(s, t):
        img = dark_plate(0.15).copy()
        d = ImageDraw.Draw(img)
        t_died = s.P("Charlie Munger died")
        t_q = s.P("Buffett wrote that")
        t_arch = s.P("He called Charlie")
        sa = 1 - sm(seg(t, t_died - 0.6, t_died + 0.3))
        if sa > 0:
            for x in (760, 1160):
                add_glow(img, x, 520, 330, (110, 85, 50), 0.7 * sa)
                d.rectangle([x - 70, 600, x + 70, 620], fill=mix(CHAR, (60, 52, 44), sa))
                d.line([(x - 60, 620), (x - 60, 700)], fill=mix(CHAR, (60, 52, 44), sa), width=6)
                d.line([(x + 60, 620), (x + 60, 700)], fill=mix(CHAR, (60, 52, 44), sa), width=6)
                d.line([(x, 600), (x, 470)], fill=mix(CHAR, (90, 80, 70), sa), width=3)
                d.ellipse([x - 10, 455, x + 10, 475], fill=mix(CHAR, (120, 110, 95), sa))
            put(img, silhouette(300), 700, 612, sa, "mb")
            put(img, silhouette(300, fill=(30, 28, 25), flip=True), 1220, 612, sa, "mb")
            d = ImageDraw.Draw(img)
            d.rectangle([300, 700, 1620, 712], fill=mix(CHAR, (70, 60, 48), sa))
            for x, y, r, ph in s.crowd:
                add_glow(img, x, y, r * 2, (120, 100, 70), 0.25 * sa * (0.6 + 0.4 * math.sin(t * 0.7 + ph)))
            stamp(img, "BERKSHIRE ANNUAL MEETING · OMAHA", W / 2, 130, t, 0.4, GOLD, 24, "mm", out=(t_died - 0.6, t_died))
            ta = s.P("I have nothing")
            rise(img, "“I have nothing to add.”", "corm_i", 70, W / 2, 210, t, ta - 0.1, CREAM, out=(s.P("They disagreed") - 0.2, s.P("They disagreed") + 0.3))
            rise(img, "— CHARLIE MUNGER, OFTEN", "sans_m", 22, W / 2, 272, t, ta + 0.4, GOLD, track=200, out=(s.P("They disagreed") - 0.2, s.P("They disagreed") + 0.3))
            rise(img, "They disagreed. They argued.", "corm_i", 60, W / 2, 215, t, s.P("They disagreed") + 0.3, CREAM, out=(t_died - 0.6, t_died))
        if t > t_died - 0.5:
            rise(img, "CHARLES T. MUNGER", "sans_b", 40, W / 2, 300, t, t_died, CREAM, track=300, out=(t_q - 0.4, t_q))
            rise(img, "1924 — 2023", "disp", 70, W / 2, 400, t, t_died + 0.4, GOLD, out=(t_q - 0.4, t_q))
            quote_card(img, "Berkshire Hathaway could not have been built to its present status without Charlie’s inspiration, wisdom and participation.",
                       "WARREN BUFFETT, NOVEMBER 2023", t, t_q, W / 2, 460, 56, CREAM, 1400, out=(t_arch - 0.5, t_arch))
            if t > t_arch - 0.3:
                a = sm(seg(t, t_arch, t_arch + 1.0))
                rise(img, "CHARLIE", "sans_m", 28, 620, 420, t, t_arch, MUTE, track=300)
                rise(img, "The architect", "corm_i", 80, 620, 510, t, t_arch + 0.2, GOLD)
                rise(img, "WARREN", "sans_m", 28, 1300, 420, t, s.P("and himself"), MUTE, track=300)
                rise(img, "The general contractor", "corm_i", 80, 1300, 510, t, s.P("and himself") + 0.2, CREAM)
        return img, dict(fade=s.fades(t, 0.6, 0.8), grain=7)


# ====================================================================== ch.5
class House(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)

        def art(d, ss, w):
            S = ss
            d.line([(0, 820 * S), (W * S, 820 * S)], fill=255, width=w)
            d.rectangle([700 * S, 520 * S, 1220 * S, 820 * S], outline=255, width=w)
            d.line([(660 * S, 540 * S), (960 * S, 330 * S), (1260 * S, 540 * S)], fill=255, width=w)
            d.rectangle([920 * S, 660 * S, 1000 * S, 820 * S], outline=255, width=w)
            for x in (760, 1100):
                d.rectangle([x * S, 590 * S, (x + 80) * S, 670 * S], outline=255, width=w)
            d.rectangle([1080 * S, 370 * S, 1120 * S, 450 * S], outline=255, width=w)
            for i in range(9):
                x = 120 + i * 210
                if 600 < x < 1300:
                    continue
                d.line([(x * S, 820 * S), (x * S, (700 - (i % 3) * 30) * S)], fill=255, width=max(1, w // 2))
                d.ellipse([(x - 50) * S, (600 - (i % 3) * 30) * S, (x + 50) * S, (720 - (i % 3) * 30) * S], outline=255, width=max(1, w // 2))
        s.art = line_art(art, color=GOLD_L, width=2)
        r = np.random.default_rng(14)
        s.stars = [(r.random() * W, r.random() * 420, r.random()) for _ in range(90)]

    def frame(s, t):
        t_letters = s.P("He wrote his shareholder")
        t_dex = s.P("Dexter Shoe")
        base = radial_plate((48, 44, 60), (14, 14, 18), 0.5, 0.75, 1.1) if not hasattr(s, "sky") else s.sky
        s.sky = base
        img = base.copy()
        ha = 1 - sm(seg(t, t_letters - 0.5, t_letters + 0.3))
        if ha > 0:
            for x, y, p in s.stars:
                add_glow(img, x, y, 3, (220, 220, 235), ha * (0.3 + 0.3 * math.sin(t * 1.3 + p * 9)))
            reveal(img, s.art, eio(seg(t, 0.1, 2.4)), "lr", 0.85 * ha)
            add_glow(img, 960, 640, 150, (220, 160, 80), 0.8 * ha * sm(seg(t, 1.6, 2.6)))
            add_glow(img, 800, 630, 60, (220, 170, 90), 0.6 * ha * sm(seg(t, 2.0, 3.0)))
            items = [("DROVE HIMSELF", s.P("He drove")), ("BRIDGE", s.P("He liked bridge")), ("CHERRY COKE", s.P("and Cherry Coke")),
                     ("BREAKFAST, PRICED BY THE MARKET", s.P("In a 2017"))]
            for i, (lab, t0) in enumerate(items):
                stamp(img, lab, 120, 160 + i * 56, t, t0, CREAM, 24, out=(t_letters - 0.5, t_letters))
            rise(img, "“Becoming Warren Buffett,” HBO, 2017", "serif_i", 26, 120, 160 + 4 * 56, t, s.P("In a 2017") + 0.5, MUTE, anchor="lm", out=(t_letters - 0.5, t_letters))
        if t > t_letters - 0.4:
            a = sm(seg(t, t_letters - 0.4, t_letters + 0.4))
            img = Image.blend(img, paper_plate(seed=7), a)
            d = ImageDraw.Draw(img)
            for i in range(14):
                d.line([(300, 220 + i * 50), (1620, 220 + i * 50)], fill=mix(PAPER, (180, 170, 150), 0.5 * a), width=1)
            text(img, "To the Shareholders of Berkshire Hathaway Inc.:", "serif_i", 44, 300, 190, INK, a, "lm")
            if t > t_dex - 0.4:
                u = sm(seg(t, t_dex - 0.2, t_dex + 0.6))
                text(img, "Dexter Shoe — paid for in Berkshire stock.", "serif", 50, 300, 420, INK, u, "lm")
                su = eo(seg(t, t_dex + 1.0, t_dex + 1.5))
                if su > 0:
                    text(img, "MISTAKE", "sans_b", int(lerp(140, 96, su)), 1250, 560, RED, su * 0.9, track=300)
                rise(img, "Wrong, in public. Again and again.", "corm_i", 58, W / 2, 800, t, s.P("He said he'd been wrong"), INK)
        return img, dict(fade=s.fades(t, 0.6, 0.6), grain=6, vig=0.8)


class Complex(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)

        def art(d, ss, w):
            S = ss
            cx = 960
            d.line([(300 * S, 860 * S), (1620 * S, 860 * S)], fill=255, width=w)
            d.rectangle([520 * S, 700 * S, 1400 * S, 860 * S], outline=255, width=w)
            for i in range(12):
                x = 560 + i * 72
                d.line([(x * S, 700 * S), (x * S, 860 * S)], fill=255, width=max(1, w // 2))
            d.rectangle([760 * S, 560 * S, 1160 * S, 700 * S], outline=255, width=w)
            d.arc([780 * S, 330 * S, 1140 * S, 690 * S], 180, 360, fill=255, width=w)
            d.rectangle([930 * S, 260 * S, 990 * S, 340 * S], outline=255, width=w)
            d.line([(cx * S, 200 * S), (cx * S, 260 * S)], fill=255, width=w)
        s.cap = line_art(art, color=GOLD, width=2)

    def frame(s, t):
        t_rep = s.P("That's the reputation")
        t_comp = s.P("And that's where")
        img = dark_plate(0.25).copy()
        ca = 1 - sm(seg(t, t_rep - 0.6, t_rep + 0.2))
        if ca > 0:
            reveal(img, s.cap, eio(seg(t, 0.2, 2.0)), "bt", 0.55 * ca)
            stamp(img, "SALOMON BROTHERS · 1991", W / 2, 140, t, 0.5, GOLD, 26, "mm", out=(t_rep - 0.6, t_rep))
            rise(img, "INTERIM CHAIRMAN", "sans_m", 22, W / 2, 190, t, s.P("Buffett stepped in"), MUTE, track=300, out=(t_rep - 0.6, t_rep))
            tq = s.P("Lose money")
            typewriter(img, "“Lose money for the firm, and I will be understanding.", "corm_i", 56, 260, 340, t, tq, 24, CREAM)
            typewriter(img, "Lose a shred of reputation for the firm,", "corm_i", 56, 260, 420, t, s.P("Lose a shred"), 24, CREAM)
            typewriter(img, "and I will be ruthless.”", "corm_i", 64, 260, 505, t, s.P("and I will be ruthless"), 20, GOLD_L)
        if t > t_rep - 0.4:
            a = sm(seg(t, t_rep - 0.4, t_rep + 0.5))
            img = Image.blend(img, paper_plate(seed=9), a * (1 - 0.0))
            rise(img, "And that’s where things get complicated.", "corm_i", 64, W / 2, 540, t, min(t_comp - 0.2, t_rep + 0.4), INK, out=(s.P("He was not a perfect") - 0.2, s.P("He was not a perfect") + 0.4))
            cards = [("NOT ALWAYS PRESENT", "as a young father, by his own account", s.P("He was not a perfect")),
                     ("SUSAN THOMPSON BUFFETT", "1932 – 2004 · pushed him toward civil rights and giving", s.P("His first wife")),
                     ("CLAYTON HOMES", "2015 investigation into its lending practices", s.P("Some of Berkshire's")),
                     ("A BILLIONAIRE FOR HIGHER TAXES", "on people like himself", s.P("He was a capitalist")),
                     ("“THE OVARIAN LOTTERY”", "born in America, 1930, a white male — luck he named", s.P("He called his own luck"))]
            t_end = s.P("He never pretended")
            cards[4] = cards[4][:2] + (t_end - 0.35,)
            for i, (h, sub, t0) in enumerate(cards):
                nxt = cards[i + 1][2] if i + 1 < len(cards) else 1e9
                spot = 1 - 0.6 * sm(seg(t, nxt, nxt + 0.6)) * (1 - sm(seg(t, t_end, t_end + 0.8)))
                col, row = i % 2, i // 2
                if i == 4:
                    x, y = W / 2, 820
                else:
                    x, y = 560 + col * 800, 280 + row * 270
                u = eo(seg(t, t0, t0 + 0.8))
                if u <= 0:
                    continue
                act = u * (1 - sm(seg(t, nxt, nxt + 0.6))) if i < 4 else 0.0
                if act > 0:
                    add_glow(img, x - 20, y + 30, 520, (255, 236, 200), 0.16 * act, 1.4)
                u = u * spot
                d = ImageDraw.Draw(img)
                d.line([(x - 300, y - 60 + 12 * (1 - u)), (x - 300 + 600 * u, y - 60 + 12 * (1 - u))], fill=mix(PAPER, RED if i in (2,) else GOLD_D, u), width=2)
                text(img, h, "sans_b", 30, x - 300, y - 15 + 12 * (1 - u), INK, u, "lm", track=160)
                for j, ln in enumerate(wrap(sub, "corm_i", 38, 600)):
                    text(img, ln, "corm_i", 38, x - 300, y + 40 + j * 44 + 12 * (1 - u), (90, 80, 66), u, "lm")
            rise(img, "He never pretended he’d done it all himself.", "corm_i", 50, W / 2, 990, t, s.P("He never pretended"), RED)
        return img, dict(fade=s.fades(t, 0.6, 0.6), grain=6)


class Giving(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        PW, PH = W, H
        box = (-180, -60, 180, 84, 60, 40, W - 60, H - 40)

        def art(d, ss, w):
            for poly in GEO["world"]:
                pts = [lonlat(x, y, box) for x, y in poly]
                d.line([(x * ss, y * ss) for x, y in pts], fill=255, width=max(1, w // 2))
        s.world = line_art(art, color=(110, 96, 70), width=2)
        r = np.random.default_rng(3)
        pts = []
        for poly in GEO["world"]:
            for x, y in poly[::5]:
                pts.append(lonlat(x, y, box))
        pts = np.array(pts)
        s.lights = pts[r.choice(len(pts), 260, replace=False)] + r.standard_normal((260, 2)) * 12
        s.ld = r.random(260)

    def frame(s, t):
        img = dark_plate(0.2).copy()
        t_06 = s.P("In 2006")
        t_10 = s.P("In 2010")
        t_34 = s.P("Late in life")
        t_letter = s.P("In his last Thanksgiving")
        wa = 1 - sm(seg(t, t_letter - 0.6, t_letter + 0.2))
        if wa > 0:
            reveal(img, s.world, sm(seg(t, 0.3, 2.0)), "radial", 0.8 * wa, soft=0.5)
            spread = seg(t, t_06, t_34 + 3)
            for (x, y), dd in zip(s.lights, s.ld):
                a = sm((spread - dd * 0.9) * 5)
                if a > 0:
                    add_glow(img, x, y, 7, GOLD_L, a * wa * (0.6 + 0.4 * math.sin(t * 2 + dd * 20)))
            ys = 760
            for i, (yr, lab, t0) in enumerate([("2006", "Pledges most of his Berkshire fortune — much of it to the Gates Foundation", t_06),
                                                ("2010", "The Giving Pledge — more than 99% of his wealth", t_10),
                                                ("2034", "Goal: his children finish giving away his remaining shares", t_34)]):
                u = eo(seg(t, t0, t0 + 0.8)) * wa
                x = 180 + i * 560
                text(img, yr, "disp", 64, x, ys, GOLD, u, "lm")
                for j, ln in enumerate(wrap(lab, "corm_i", 32, 480)):
                    text(img, ln, "corm_i", 32, x, ys + 62 + j * 38, CREAM, u, "lm")
            k = sm(seg(t, 0.2, 1.4)) * (1 - sm(seg(t, t_06 - 0.4, t_06)))
            text(img, "99%", "disp", 260, W / 2, 470, GOLD, k * wa)
        if t > t_letter - 0.4:
            a = sm(seg(t, t_letter - 0.4, t_letter + 0.4))
            img = Image.blend(img, paper_plate(seed=12), a)
            stamp(img, "THANKSGIVING LETTER · NOVEMBER 2025", W / 2, 180, t, t_letter + 0.2, GOLD_D, 24, "mm")
            quote_card(img, "Kindness is costless but also priceless.", None, t, s.P("Kindness is costless") - 0.2, W / 2, 380, 72, INK, 1500)
            quote_card(img, "Greatness does not come about through accumulating great amounts of money, great amounts of publicity or great power in government.",
                       None, t, s.P("Greatness does not") - 0.2, W / 2, 680, 54, RED, 1400)
        return img, dict(fade=s.fades(t, 0.6, 0.8), grain=6)


# ====================================================================== ch.6
class Calendar(Base):
    PAGES = [("MAY", "2025", "Announces Greg Abel will become CEO", "In May 2025"),
             ("NOV", "2025", "“Going quiet… sort of.”", "That November"),
             ("JAN 1", "2026", "Greg Abel becomes chief executive", "Abel took over"),
             ("SEP 18", "2026", "Steps down as chairman · “Father Time always wins.”", "On September"),
             ("DEC 1", "2026", "Warren E. Buffett, 1930 – 2026", "Ten weeks later")]

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        times = [s.P(p[3]) for p in s.PAGES]
        idx = max([i for i, tt in enumerate(times) if t >= tt - 0.4] + [0])
        t_ap = s.P("According to the Associated")
        t_cause = s.P("Berkshire did not disclose")
        for i, (m, y, lab, _) in enumerate(s.PAGES):
            t0 = times[i] - 0.4
            u = eo(seg(t, t0, t0 + 0.7))
            if u <= 0:
                continue
            gone = sm(seg(t, times[i + 1] - 0.5, times[i + 1] + 0.1)) if i + 1 < len(times) else 0
            if gone >= 1:
                continue
            x, yy = W / 2, 470 - 160 * gone
            al = u * (1 - gone)
            fill = mix(CHAR, CREAM if i < 4 else (220, 210, 190), al * 0.95)
            d.rectangle([x - 260, yy - 230 + 40 * (1 - u), x + 260, yy + 230 + 40 * (1 - u)], fill=fill)
            d.rectangle([x - 260, yy - 230 + 40 * (1 - u), x + 260, yy - 150 + 40 * (1 - u)], fill=mix(CHAR, RED if i < 4 else INK, al))
            text(img, y, "sans_b", 36, x, yy - 190 + 40 * (1 - u), WHITE, al, track=300)
            text(img, m, "disp", 120 if len(m) < 4 else 96, x, yy + 10 + 40 * (1 - u), INK, al)
            for j, ln in enumerate(wrap(lab, "corm_i", 44, 1300)):
                text(img, ln, "corm_i", 44, W / 2, 800 + j * 50, CREAM, al)
        if t > t_cause - 0.3:
            stamp(img, "CAUSE OF DEATH NOT DISCLOSED BY BERKSHIRE", W / 2, 950, t, t_cause, MUTE, 20, "mm", out=(t_ap - 0.3, t_ap))
            stamp(img, "BURIED IN OMAHA IN A SMALL FAMILY CEREMONY — AP", W / 2, 950, t, t_ap, MUTE, 20, "mm", out=(s.P("Berkshire said it would") - 0.2, s.P("Berkshire said it would") + 0.3))
            stamp(img, "TO BE HONORED AT THE NEXT ANNUAL MEETING", W / 2, 950, t, s.P("Berkshire said it would") + 0.3, GOLD, 20, "mm")
        return img, dict(fade=s.fades(t, 0.6, 0.8), grain=6)


class Future(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        r = np.random.default_rng(5)
        s.n = 44
        s.ang = np.linspace(0, 2 * np.pi, s.n, endpoint=False) + r.random(s.n) * 0.05
        s.rr = 330 + r.random(s.n) * 60

    def frame(s, t):
        img = dark_plate(0.3).copy()
        d = ImageDraw.Draw(img)
        t_q = s.P("The harder question")
        t_miss = s.P("What his shareholders")
        cx, cy = W / 2, 540
        oa = 1 - sm(seg(t, t_q - 0.4, t_q + 0.4))
        if oa > 0:
            ring = sm(seg(t, 0.3, 2.0)) * oa
            for a_, r_ in zip(s.ang, s.rr):
                aa = a_ + t * 0.03
                add_glow(img, cx + r_ * 1.35 * math.cos(aa), cy + r_ * math.sin(aa), 10, GOLD, ring * 0.8)
            for lab, sub, x, y, t0 in [("GREG ABEL", "PRESIDENT & CEO · SINCE JAN 2026", cx, cy - 70, s.P("Abel runs")),
                                         ("HOWARD BUFFETT", "CHAIRMAN · SINCE SEPT 2026", cx, cy + 90, s.P("Howard chairs"))]:
                u = eo(seg(t, t0 - 0.2, t0 + 0.7)) * oa
                text(img, lab, "sans_b", 46, x, y, CREAM, u, track=200)
                text(img, sub, "sans_m", 20, x, y + 44, GOLD, u, track=260)
            rise(img, "“a safeguard for Berkshire’s culture”", "corm_i", 40, cx, 960, t, s.P("a role his father"), MUTE, out=(s.P("And over the coming") - 0.3, s.P("And over the coming")))
            rise(img, "His shares → charity, over the coming years", "corm_i", 40, cx, 960, t, s.P("And over the coming") + 0.1, MUTE, out=(t_q - 0.4, t_q))
        if t > t_q - 0.4:
            rise(img, "Can a culture outlast its founder?", "corm_i", 78, W / 2, 470, t, s.P("It's whether"), CREAM, out=(t_miss - 0.5, t_miss))
            rise(img, "Nobody knows yet.", "corm_i", 52, W / 2, 590, t, s.P("Nobody knows"), GOLD, out=(t_miss - 0.5, t_miss))
            if t > t_miss - 0.3:
                rise(img, "What they’ll miss:", "sans_m", 26, W / 2, 360, t, t_miss, GOLD, track=300)
                rise(img, "letters written to a smart friend", "corm_i", 64, W / 2, 480, t, s.P("the letters that"), CREAM)
                rise(img, "a voice that told them to calm down", "corm_i", 64, W / 2, 590, t, s.P("and the voice"), CREAM)
        return img, dict(fade=s.fades(t, 0.6, 1.0), grain=6)


# ====================================================================== ch.7
class Principles(Base):
    WORDS = [("PATIENCE", "Patience"), ("HONESTY ABOUT MISTAKES", "Honesty"), ("READING, EVERY DAY", "A habit of reading"),
             ("CHOOSING GOOD PEOPLE", "Choosing good"), ("REPUTATION", "A rule about"), ("GIVING IT AWAY", "And a fortune")]

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.lamp = Lamp(dur=s.dur, lead=0, sp=1, txt="")
        s.dust = Dust(50, 51, (560, 200, 900, 700))

    def frame(s, t):
        img = dark_plate(0.2).copy()
        z = lerp(1.0, 1.05, seg(t, 0, s.dur))
        add_glow(img, 870, 560, 520 * z, (110, 76, 38), sm(seg(t, 0.2, 2.0)), 1.7)
        add_glow(img, 870, 500, 170, (255, 210, 150), 0.6 * sm(seg(t, 0.2, 2.0)), 2.2)
        reveal(img, s.lamp.art, 1.0, alpha=0.6 * sm(seg(t, 0.2, 2.0)))
        put(img, silhouette(520, fill=(16, 15, 13), flip=True), 1180, 822, sm(seg(t, 0.2, 2.0)) * (1 - 0.6 * seg(t, s.dur - 6, s.dur)), "mb")
        s.dust.draw(img, t, 0.7)
        rise(img, "Take away the money.", "corm_i", 64, W / 2, 200, t, s.lead, CREAM, out=(s.P("Patience") - 0.3, s.P("Patience") + 0.2))
        for i, (w_, ph) in enumerate(s.WORDS):
            t0 = s.P(ph) - 0.1
            t1 = s.P(s.WORDS[i + 1][1]) - 0.2 if i + 1 < len(s.WORDS) else s.dur - 0.6
            rise(img, w_, "sans_b", 64, W / 2, 200, t, t0, GOLD_L, 0.8, 20, track=300, out=(t1 - 0.3, t1))
        return img, dict(fade=s.fades(t, 1.0, 0.8), grain=6, vig=1.1)


class Final(Base):
    def frame(s, t):
        img = paper_plate(seed=21).copy()
        t_most = s.P("Most of us")
        t_w = s.P("A person's wealth")
        t_l = s.P("Their legacy")
        a1 = 1 - sm(seg(t, t_most - 0.5, t_most))
        if a1 > 0:
            para(img, "The snowball that mattered: help one person, and they help someone else.", "corm_i", 64, W / 2, 520, t, s.P("It was what happens"), INK, 1400, out=(t_most - 0.5, t_most))
            rise(img, "LIFE IS LIKE A SNOWBALL", "sans_m", 26, W / 2, 300, t, s.lead, GOLD_D, track=360, out=(t_most - 0.5, t_most))
        a2 = 1 - sm(seg(t, t_w - 0.5, t_w))
        if t > t_most - 0.4 and a2 > 0:
            for i, (ln, ph) in enumerate([("How we treat people.", "in how we treat"), ("What we teach.", "what we teach"), ("What we give away.", "and what we give")]):
                rise(img, ln, "corm_i", 70, W / 2, 380 + i * 110, t, s.P(ph), INK, out=(t_w - 0.5, t_w))
            rise(img, "EVERYONE IS BUILDING SOMETHING THAT COMPOUNDS", "sans_m", 24, W / 2, 250, t, s.P("But every one"), GOLD_D, track=300, out=(t_w - 0.5, t_w))
        if t > t_w - 0.3:
            rise(img, "A person’s wealth tells you what they accumulated.", "corm", 66, W / 2, 430, t, t_w, INK, 1.4)
            rise(img, "Their legacy tells you what they left in the world.", "corm_b", 74, W / 2, 590, t, t_l, (150, 112, 40), 1.6)
        return img, dict(fade=s.fades(t, 0.8, 1.6), grain=4, vig=0.7)


class EndCard(Base):
    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(40, 61)

    def frame(s, t):
        img = Image.new("RGB", (W, H), (8, 8, 7))
        s.dust.draw(img, t, 0.35 * sm(seg(t, 0.5, 2)))
        put(img, silhouette(300), W / 2, 400, 0.9 * sm(seg(t, 0.3, 2.0)), "mb")
        rise(img, "WARREN E. BUFFETT", "disp", 84, W / 2, 490, t, 0.8, CREAM, 1.6, 0, track=160)
        rise(img, "1930 – 2026", "corm", 56, W / 2, 590, t, 1.8, GOLD, 1.6, 0, track=100)
        rise(img, "What will you leave behind?", "corm_i", 44, W / 2, 760, t, 3.4, MUTE, 1.4, 8)
        return img, dict(fade=s.fades(t, 0.6, 1.6), grain=5)


class Credits(Base):
    LINES = ["SOURCES", "Berkshire Hathaway shareholder letters and announcements (1965–2026)",
             "Associated Press · CNBC · CNN · NPR · CBS News · PBS NewsHour · Fortune · Fox Business",
             "“The Snowball: Warren Buffett and the Business of Life,” Alice Schroeder (2008)", "",
             "Narration: synthetic voice (Andrew, via FreeTTS and TTSforfree) · Music and sound design: original, synthesized",
             "Photographs supplied by the producer. Silhouettes are illustrations, not likenesses.",
             "Interpretive passages reflect the filmmaker’s view, not Berkshire Hathaway or the Buffett family."]

    def frame(s, t):
        img = Image.new("RGB", (W, H), (10, 10, 9))
        for i, ln in enumerate(s.LINES):
            if not ln:
                continue
            if i == 0:
                rise(img, ln, "sans_b", 26, W / 2, 300, t, 0.3, GOLD, track=400)
            else:
                rise(img, ln, "serif" if i < 5 else "serif_i", 34, W / 2, 300 + i * 66, t, 0.4 + i * 0.12, CREAM if i < 5 else MUTE)
        return img, dict(fade=s.fades(t, 0.6, 1.2), grain=4)


# ====================================================================== cold open (first seconds)
class ColdOpen(Base):
    """Hook: lit paper silhouette from frame one, the question that the film answers at the end.
    VO clip (cut from ch.7) starts at s.lead: 'Take away the money,' ~0.04-0.82, 'and what's left?' ~1.16-1.79 (clip time)."""

    def __init__(s, *a, **k):
        super().__init__(*a, **k)
        s.dust = Dust(60, 91, (900, 150, 1800, 950))
        r = np.random.default_rng(9)
        s.coins = [(r.uniform(-300, 300), r.uniform(-20, 20), r.uniform(0.0, 0.5), r.uniform(3, 7)) for _ in range(70)]

    def frame(s, t):
        L = s.lead
        img = dark_plate(0.35).copy()
        push = 1.0 + 0.05 * sm(seg(t, 0, s.dur))
        flick = 0.92 + 0.08 * math.sin(t * 11.0) * math.sin(t * 3.7)
        add_glow(img, 1040, 470, 560 * push, (120, 82, 40), 0.95 * flick, 1.7)
        add_glow(img, 1040, 430, 170, (255, 210, 150), 0.75 * flick, 2.2)
        put(img, silhouette(int(660 * push), fill=(16, 15, 13), flip=True), 1390, 1010, 1.0, "mb")
        s.dust.draw(img, t, 0.8)
        cx = 540
        stamp(img, "WARREN E. BUFFETT  ·  1930 – 2026", cx, 300, t, -1.0, GOLD, 24, "mm")
        rise(img, "TAKE AWAY", "sans_b", 44, cx, 420, t, L + 0.0, CREAM, 0.35, 10, track=320)
        ms = 1.0 - 0.6 * sm(seg(t, L + 1.0, L + 1.6))
        rise(img, "THE MONEY", "disp", 120, cx, 535, t, L + 0.38, mix(CHAR, GOLD, ms), 0.35, 12, track=40)
        # strike-through wipes across as the word lands
        u = eo(seg(t, L + 0.85, L + 1.15))
        if u > 0:
            hw = text_w("THE MONEY", "disp", 120, 40) / 2 + 20
            d = ImageDraw.Draw(img)
            d.line([(cx - hw, 548), (cx - hw + 2 * hw * u, 530)], fill=RED, width=7)
        # a few gold flecks fall away from the word
        tc = t - (L + 0.95)
        if tc > 0:
            d = ImageDraw.Draw(img)
            for x0, y0, dl, r_ in s.coins:
                tt = tc - dl
                if tt <= 0:
                    continue
                y = 560 + y0 + 260 * tt * tt
                a = max(0.0, 1 - tt / 1.6)
                if a <= 0 or y > H:
                    continue
                c = mix(CHAR, GOLD_L, a)
                d.ellipse([cx + x0 - r_ / 2, y - r_ / 2, cx + x0 + r_ / 2, y + r_ / 2], fill=c)
        rise(img, "and what\u2019s left?", "corm_i", 84, cx, 690, t, L + 1.12, CREAM, 0.5, 14)
        rise(img, "He pledged more than 99% of his fortune to philanthropy.", "corm", 36, cx, 800, t, L + 2.2, GOLD_L, 0.6, 8)
        return img, dict(fade=s.fades(t, 0, 0.45), grain=5)


class Teaser(Base):
    """Part-1 ending: back to the opening image and its question, pointing to Part II."""

    def __init__(s, dur=6.0):
        super().__init__(dur, 0, dur, "")
        s.dust = Dust(60, 91, (900, 150, 1800, 950))

    def frame(s, t):
        img = dark_plate(0.35).copy()
        pu = sm(seg(t, 0, 1.2))
        flick = 0.92 + 0.08 * math.sin(t * 11.0) * math.sin(t * 3.7)
        add_glow(img, 1040, 470, 560, (120, 82, 40), 0.95 * flick * pu, 1.7)
        add_glow(img, 1040, 430, 170, (255, 210, 150), 0.75 * flick * pu, 2.2)
        put(img, silhouette(660, fill=(16, 15, 13), flip=True), 1390, 1010, pu, "mb")
        s.dust.draw(img, t, 0.8 * pu)
        cx = 540
        stamp(img, "COMING IN PART II", cx, 300, t, 0.4, GOLD, 24, "mm")
        rise(img, "TAKE AWAY", "sans_b", 44, cx, 420, t, 0.7, CREAM, 0.5, 10, track=320)
        rise(img, "THE MONEY", "disp", 120, cx, 535, t, 0.9, mix(CHAR, GOLD, 0.4), 0.5, 12, track=40)
        u = eo(seg(t, 1.3, 1.6))
        if u > 0:
            hw = text_w("THE MONEY", "disp", 120, 40) / 2 + 20
            ImageDraw.Draw(img).line([(cx - hw, 548), (cx - hw + 2 * hw * u, 530)], fill=RED, width=7)
        rise(img, "What\u2019s left?", "corm_i", 84, cx, 690, t, 1.8, CREAM, 0.6, 14)
        rise(img, "What His Death Means  \u00b7  What He Leaves Behind", "corm", 36, cx, 800, t, 2.6, GOLD_L, 0.8, 8)
        return img, dict(fade=s.fades(t, 0.5, 0.8), grain=5)
