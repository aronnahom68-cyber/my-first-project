"""Episode 02 toolkit on top of mm_core: maps, archive-photo treatment, line-art icons, cards, charts."""
import json
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from mm_core import *

WORLD = json.load(open(os.path.join(HERE, "data", "world50.json")))
PHOTOS = os.path.join(HERE, "photos")
CREDITS = json.load(open(os.path.join(PHOTOS, "CREDITS.json"))) if os.path.exists(os.path.join(PHOTOS, "CREDITS.json")) else {}
RED_L = (178, 52, 44)


class Base:
    def __init__(s, dur, lead=0.8, sp=None, txt=""):
        s.dur, s.lead, s.sp, s.txt = dur, lead, sp if sp is not None else dur - lead, txt

    def P(s, phrase, frac=0.0):
        """Scene-local time at which `phrase` is spoken (proportional to character position)."""
        if not s.txt or phrase not in s.txt:
            return s.lead + frac * s.sp
        i = s.txt.index(phrase)
        return s.lead + s.sp * i / max(1, len(s.txt))

    def end(s):
        return s.lead + s.sp

    def fades(s, t, fi=0.6, fo=0.6):
        return min(seg(t, 0, fi) if fi else 1, 1 - seg(t, s.dur - fo, s.dur) if fo else 1)


def stamp(img, s, x, y, t, t0, color=GOLD, size=26, anchor="lm", out=None, track=180):
    rise(img, s, "sans_m", size, x, y, t, t0, color, 0.8, 10, anchor, track=track, out=out)


def rule(img, x0, y, x1, u, color=GOLD, w=2):
    if u <= 0:
        return
    ImageDraw.Draw(img).line([(x0, y), (lerp(x0, x1, eo(u)), y)], fill=color, width=w)


def win(t, a, b, fi=0.5, fo=0.5):
    """Visibility window: fade in at a, fade out ending at b."""
    return sm(seg(t, a, a + fi)) * (1 - sm(seg(t, b - fo, b)))


def question(img, q, t, t0, y=H / 2, size=72, color=GOLD_L, out=None, maxw=1500):
    para(img, q, "corm_i", size, W / 2, y, t, t0, color, maxw, 1.2, 0.3, out=out)


# ---------------------------------------------------------------- red stamp (rotated box)
_stc = {}


def red_stamp(img, s, x, y, t, t0, size=46, rot=-8, color=RED_L, out=None):
    u = seg(t, t0, t0 + 0.25)
    if u <= 0:
        return
    a = 1.0 if out is None else 1 - sm(seg(t, out[0], out[1]))
    key = (s, size, rot, color)
    if key not in _stc:
        f = fnt("sans_b", size)
        tw = int(f.getlength(s)) + int(size * 1.2)
        th = int(size * 1.9)
        im = Image.new("RGBA", (tw, th), color + (0,))
        d = ImageDraw.Draw(im)
        d.rectangle([3, 3, tw - 4, th - 4], outline=color + (255,), width=max(3, size // 10))
        d.text((tw / 2, th / 2), s, font=f, fill=color + (255,), anchor="mm")
        # worn ink
        r = np.random.default_rng(len(s))
        al = np.asarray(im.getchannel("A"), np.float32) * (0.75 + 0.25 * r.random((th, tw)))
        im.putalpha(Image.fromarray(al.astype(np.uint8)))
        _stc[key] = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    sc = lerp(1.6, 1.0, eo(u))
    put(img, _stc[key], x, y, a * min(1, u * 2), "mm", sc)


# ---------------------------------------------------------------- icons (line art, normalized coords)
def _ic_house(d, P, w):
    d.line([P(.15, .5), P(.5, .18), P(.85, .5)], fill=255, width=w)
    d.rectangle([P(.24, .47), P(.76, .86)], outline=255, width=w)
    d.rectangle([P(.43, .62), P(.57, .86)], outline=255, width=w)


def _ic_shop(d, P, w):
    d.rectangle([P(.12, .35), P(.88, .86)], outline=255, width=w)
    for k in range(5):
        x0 = .12 + k * .152
        d.arc([P(x0, .27), P(x0 + .152, .43)], 0, 180, fill=255, width=w)
    d.line([P(.12, .35), P(.88, .35)], fill=255, width=w)
    d.rectangle([P(.2, .5), P(.52, .75)], outline=255, width=w)
    d.rectangle([P(.6, .5), P(.8, .86)], outline=255, width=w)


def _ic_factory(d, P, w):
    d.line([P(.1, .86), P(.1, .5), P(.3, .38), P(.3, .5), P(.5, .38), P(.5, .5), P(.7, .38), P(.7, .5), P(.9, .5), P(.9, .86), P(.1, .86)], fill=255, width=w)
    d.rectangle([P(.74, .16), P(.84, .5)], outline=255, width=w)
    for k in range(3):
        d.rectangle([P(.18 + k * .22, .62), P(.3 + k * .22, .74)], outline=255, width=w)


def _ic_hospital(d, P, w):
    d.rectangle([P(.18, .3), P(.82, .86)], outline=255, width=w)
    d.line([P(.5, .4), P(.5, .62)], fill=255, width=w * 2)
    d.line([P(.39, .51), P(.61, .51)], fill=255, width=w * 2)
    d.rectangle([P(.43, .7), P(.57, .86)], outline=255, width=w)


def _ic_school(d, P, w):
    d.line([P(.1, .45), P(.5, .2), P(.9, .45)], fill=255, width=w)
    d.rectangle([P(.17, .45), P(.83, .86)], outline=255, width=w)
    d.ellipse([P(.44, .27), P(.56, .39)], outline=255, width=w)
    for k in range(3):
        d.rectangle([P(.25 + k * .2, .56), P(.33 + k * .2, .7)], outline=255, width=w)


def _ic_road(d, P, w):
    d.line([P(.3, .9), P(.45, .15)], fill=255, width=w)
    d.line([P(.7, .9), P(.55, .15)], fill=255, width=w)
    for k in range(4):
        y = .22 + k * .18
        d.line([P(.5, y), P(.5, y + .08)], fill=255, width=w)


def _ic_bridge(d, P, w):
    d.line([P(.05, .6), P(.95, .6)], fill=255, width=w)
    d.arc([P(.12, .3), P(.88, .9)], 180, 360, fill=255, width=w)
    for k in range(7):
        x = .2 + k * .1
        yy = .6 - .29 * math.sqrt(max(0, 1 - ((x - .5) / .38) ** 2))
        d.line([P(x, yy), P(x, .6)], fill=255, width=max(1, w // 2))
    d.line([P(.12, .6), P(.12, .85)], fill=255, width=w)
    d.line([P(.88, .6), P(.88, .85)], fill=255, width=w)


def _ic_bank(d, P, w):
    d.polygon([P(.1, .35), P(.5, .14), P(.9, .35)], outline=255, width=w)
    d.line([P(.1, .38), P(.9, .38)], fill=255, width=w)
    for k in range(4):
        x = .22 + k * .19
        d.line([P(x, .42), P(x, .78)], fill=255, width=w)
    d.line([P(.1, .82), P(.9, .82)], fill=255, width=w)
    d.line([P(.06, .88), P(.94, .88)], fill=255, width=w)


def _ic_parliament(d, P, w):
    d.arc([P(.32, .14), P(.68, .5)], 180, 360, fill=255, width=w)
    d.line([P(.5, .14), P(.5, .06)], fill=255, width=w)
    d.rectangle([P(.28, .32), P(.72, .46)], outline=255, width=w)
    d.line([P(.08, .5), P(.92, .5)], fill=255, width=w)
    for k in range(6):
        x = .14 + k * .144
        d.line([P(x, .53), P(x, .82)], fill=255, width=w)
    d.line([P(.06, .86), P(.94, .86)], fill=255, width=w)


def _ic_university(d, P, w):
    d.polygon([P(.5, .14), P(.92, .32), P(.5, .5), P(.08, .32)], outline=255, width=w)
    d.line([P(.25, .4), P(.25, .62)], fill=255, width=w)
    d.arc([P(.25, .5), P(.75, .74)], 0, 180, fill=255, width=w)
    d.line([P(.75, .4), P(.75, .62)], fill=255, width=w)
    d.line([P(.88, .32), P(.88, .62)], fill=255, width=max(1, w // 2))


def _ic_person(d, P, w):
    d.ellipse([P(.38, .1), P(.62, .34)], outline=255, width=w)
    d.arc([P(.2, .38), P(.8, 1.05)], 180, 360, fill=255, width=w)
    d.line([P(.2, .72), P(.2, .95)], fill=255, width=w)
    d.line([P(.8, .72), P(.8, .95)], fill=255, width=w)


def _ic_coin(d, P, w):
    d.ellipse([P(.12, .12), P(.88, .88)], outline=255, width=w)
    d.ellipse([P(.24, .24), P(.76, .76)], outline=255, width=max(1, w // 2))


def _ic_note(d, P, w):
    d.rectangle([P(.04, .26), P(.96, .74)], outline=255, width=w)
    d.rectangle([P(.1, .32), P(.9, .68)], outline=255, width=max(1, w // 2))
    d.ellipse([P(.38, .36), P(.62, .64)], outline=255, width=w)


def _ic_envelope(d, P, w):
    d.rectangle([P(.08, .25), P(.92, .78)], outline=255, width=w)
    d.line([P(.08, .25), P(.5, .55), P(.92, .25)], fill=255, width=w)


def _ic_fuel(d, P, w):
    d.rectangle([P(.2, .15), P(.62, .88)], outline=255, width=w)
    d.rectangle([P(.28, .24), P(.54, .42)], outline=255, width=w)
    d.line([P(.62, .35), P(.78, .42), P(.78, .72), P(.86, .72), P(.86, .3)], fill=255, width=w)
    d.line([P(.12, .88), P(.7, .88)], fill=255, width=w)


def _ic_bread(d, P, w):
    d.arc([P(.1, .25), P(.9, .75)], 180, 360, fill=255, width=w)
    d.line([P(.1, .5), P(.12, .78), P(.88, .78), P(.9, .5)], fill=255, width=w)
    for k in range(3):
        d.line([P(.3 + k * .18, .35), P(.38 + k * .18, .5)], fill=255, width=w)


def _ic_pill(d, P, w):
    d.rounded_rectangle([P(.12, .36), P(.88, .64)], radius=int(P(.14, 0)[0]), outline=255, width=w)
    d.line([P(.5, .36), P(.5, .64)], fill=255, width=w)
    d.line([P(.2, .2), P(.32, .28)], fill=255, width=max(1, w // 2))


def _ic_gear(d, P, w):
    for k in range(8):
        a = k * math.pi / 4
        d.line([P(.5 + .3 * math.cos(a), .5 + .3 * math.sin(a)), P(.5 + .42 * math.cos(a), .5 + .42 * math.sin(a))], fill=255, width=w * 2)
    d.ellipse([P(.2, .2), P(.8, .8)], outline=255, width=w)
    d.ellipse([P(.4, .4), P(.6, .6)], outline=255, width=w)


def _ic_car(d, P, w):
    d.line([P(.06, .66), P(.06, .5), P(.24, .46), P(.36, .3), P(.66, .3), P(.8, .46), P(.94, .5), P(.94, .66), P(.06, .66)], fill=255, width=w)
    d.ellipse([P(.18, .58), P(.34, .74)], outline=255, width=w)
    d.ellipse([P(.66, .58), P(.82, .74)], outline=255, width=w)


def _ic_ship(d, P, w):
    d.line([P(.04, .6), P(.96, .6), P(.84, .82), P(.14, .82), P(.04, .6)], fill=255, width=w)
    for r in range(2):
        for k in range(5):
            x = .16 + k * .14
            y = .44 - r * .14
            if r == 1 and k > 2:
                continue
            d.rectangle([P(x, y), P(x + .12, y + .14)], outline=255, width=max(1, w // 2))
    d.rectangle([P(.8, .3), P(.9, .6)], outline=255, width=w)


def _ic_gavel(d, P, w):
    d.line([P(.3, .74), P(.62, .4)], fill=255, width=w * 2)
    d.polygon([P(.5, .2), P(.74, .44), P(.84, .34), P(.6, .1)], outline=255, width=w)
    d.rectangle([P(.12, .82), P(.6, .9)], outline=255, width=w)


def _ic_basket(d, P, w):
    d.polygon([P(.1, .42), P(.9, .42), P(.8, .86), P(.2, .86)], outline=255, width=w)
    d.arc([P(.25, .1), P(.75, .74)], 180, 360, fill=255, width=w)
    for k in range(4):
        d.line([P(.3 + k * .13, .48), P(.32 + k * .12, .8)], fill=255, width=max(1, w // 2))


def _ic_jar(d, P, w):
    d.rectangle([P(.3, .12), P(.7, .22)], outline=255, width=w)
    d.rounded_rectangle([P(.2, .22), P(.8, .9)], radius=int(P(.1, 0)[0]), outline=255, width=w)


def _ic_doc(d, P, w):
    d.polygon([P(.2, .08), P(.66, .08), P(.8, .22), P(.8, .92), P(.2, .92)], outline=255, width=w)
    for k in range(5):
        d.line([P(.3, .32 + k * .11), P(.7 - (k == 4) * .2, .32 + k * .11)], fill=255, width=max(1, w // 2))


def _ic_briefcase(d, P, w):
    d.rectangle([P(.1, .32), P(.9, .82)], outline=255, width=w)
    d.rectangle([P(.38, .2), P(.62, .32)], outline=255, width=w)
    d.line([P(.1, .52), P(.9, .52)], fill=255, width=w)


def _ic_chair(d, P, w):
    d.line([P(.3, .1), P(.3, .9)], fill=255, width=w)
    d.line([P(.3, .55), P(.72, .55), P(.72, .9)], fill=255, width=w)
    d.line([P(.3, .12), P(.66, .12), P(.66, .5)], fill=255, width=w)


def _ic_family(d, P, w):
    for cx, s_ in ((.28, 1.0), (.55, 1.0), (.8, .62)):
        h = .3 * s_
        d.ellipse([P(cx - .07 * s_, .88 - 2.6 * h), P(cx + .07 * s_, .88 - 2.6 * h + .14 * s_)], outline=255, width=w)
        d.arc([P(cx - .12 * s_, .88 - 1.9 * h), P(cx + .12 * s_, .88 + .2 * s_)], 180, 360, fill=255, width=w)


def _ic_globe(d, P, w):
    d.ellipse([P(.1, .1), P(.9, .9)], outline=255, width=w)
    d.ellipse([P(.32, .1), P(.68, .9)], outline=255, width=max(1, w // 2))
    d.line([P(.5, .1), P(.5, .9)], fill=255, width=max(1, w // 2))
    for y in (.3, .5, .7):
        dx = math.sqrt(max(0, .16 - (y - .5) ** 2))
        d.line([P(.5 - dx, y), P(.5 + dx, y)], fill=255, width=max(1, w // 2))


ICONS = {k[4:]: v for k, v in globals().items() if k.startswith("_ic_")}
_icc = {}


def icon(name, size, color=GOLD, width=3):
    key = (name, int(size), color, width)
    if key not in _icc:
        ss = 3
        S = int(size) * ss
        m = Image.new("L", (S, S), 0)
        ICONS[name](ImageDraw.Draw(m), lambda x, y: (x * S, y * S), max(1, width * ss))
        m = m.resize((int(size), int(size)), Image.LANCZOS)
        im = Image.new("RGBA", m.size, color + (0,))
        im.putalpha(m)
        _icc[key] = im
    return _icc[key]


def draw_icon(img, name, x, y, size, t=None, t0=None, color=GOLD, width=3, alpha=1.0, glow_c=None):
    a = alpha
    dy = 0
    if t is not None and t0 is not None:
        u = eo(seg(t, t0, t0 + 0.7))
        a *= u
        dy = 16 * (1 - u)
    if a <= 0.01:
        return
    if glow_c:
        add_glow(img, x, y + dy, size * 0.75, glow_c, a * 0.7)
    put(img, icon(name, size, color, width), x, y + dy, a, "mm")


# ---------------------------------------------------------------- archive photographs
_tp = {}


def has_photo(key):
    return os.path.exists(os.path.join(PHOTOS, key + ".jpg"))


def treated(key, warm=1.0):
    """Monochrome warm grade (charcoal shadows → cream highlights, gold mids) so photos sit in the palette."""
    k = (key, warm)
    if k not in _tp:
        im = Image.open(os.path.join(PHOTOS, key + ".jpg")).convert("L")
        im = ImageOps.autocontrast(im, cutoff=1)
        a = np.asarray(im, np.float32) / 255.0
        a = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1)
        lo, mid, hi = np.array((14, 13, 12), np.float32), np.array((120, 96, 62), np.float32), np.array((236, 226, 204), np.float32)
        u = a[..., None]
        rgb = np.where(u < 0.5, lo + (mid - lo) * (u / 0.5), mid + (hi - mid) * ((u - 0.5) / 0.5))
        _tp[k] = Image.fromarray(rgb.clip(0, 255).astype(np.uint8), "RGB")
    return _tp[k]


def credit_line(key):
    c = CREDITS.get(key)
    if not c:
        return ""
    au = c["author"].split("\n")[0].strip()[:42]
    return ("PHOTO: %s · %s" % (au, c["license"])).upper()


def full_photo(img, key, t, t0, t1, z0=1.04, z1=1.14, p0=(0.5, 0.5), p1=(0.5, 0.48), caption=None, dim=0.0):
    """Full-bleed archive photo with a Ken Burns move, crossfaded over img between t0 and t1."""
    if not has_photo(key) or t < t0 - 0.01 or t > t1 + 0.01:
        return img, 0.0
    a = sm(seg(t, t0, t0 + 0.8)) * (1 - sm(seg(t, t1 - 0.8, t1)))
    if a <= 0:
        return img, 0.0
    ph = treated(key)
    fr = cam(ph, t - t0, t1 - t0, z0, z1, p0[0], p0[1], p1[0], p1[1])
    if dim:
        fr = Image.blend(fr, Image.new("RGB", (W, H), (8, 8, 7)), dim)
    # bottom gradient for captions
    out = Image.blend(img, fr, a)
    if caption:
        text(out, caption, "sans_m", 24, 110, H - 120, CREAM, a, "lm", track=220)
    cl = credit_line(key)
    if cl:
        text(out, cl, "sans", 15, W - 60, H - 44, MUTE, a * 0.9, "rm", track=120)
    return out, a


def print_photo(img, key, t, t0, t1, cx=W / 2, cy=H / 2 - 20, max_h=620, caption=None, dim=0.6, rot=0.0):
    """Framed print held over the scene (photo_moment with the archive grade + credit)."""
    if not has_photo(key):
        return img, 0.0
    if t < t0 - 0.01 or t > t1 + 0.01:
        return img, 0.0
    a = sm(seg(t, t0, t0 + 0.8)) * (1 - sm(seg(t, t1 - 0.7, t1)))
    if a <= 0:
        return img, 0.0
    img = Image.blend(img, Image.new("RGB", (W, H), (8, 8, 7)), dim * a)
    spr = _print(key, max_h, rot)
    sc = 1.0 + 0.04 * seg(t, t0, t1)
    put(img, spr, cx, cy + 18 * (1 - eo(seg(t, t0, t0 + 1.1))), a, "mm", sc)
    if caption:
        text(img, caption, "sans_m", 22, cx, cy + spr.height * sc / 2 + 4, CREAM, a, track=240)
    cl = credit_line(key)
    if cl:
        text(img, cl, "sans", 15, W - 60, H - 44, MUTE, a * 0.9, "rm", track=120)
    return img, a


_pr = {}


def _print(key, max_h, rot):
    k = (key, max_h, rot)
    if k not in _pr:
        im = treated(key)
        s = min(max_h / im.height, 1400 / im.width)
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        b, pad = 14, 40
        w, h = im.width + 2 * b, im.height + 2 * b
        out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("L", out.size, 0)
        ImageDraw.Draw(sh).rectangle([pad + 10, pad + 16, pad + w + 10, pad + h + 16], fill=150)
        shadow = Image.new("RGBA", out.size, (0, 0, 0, 0))
        shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
        out.alpha_composite(shadow)
        card = Image.new("RGBA", (w, h), (236, 228, 210, 255))
        card.paste(im, (b, b))
        out.alpha_composite(card, (pad, pad))
        if rot:
            out = out.rotate(rot, expand=True, resample=Image.BICUBIC)
        _pr[k] = out
    return _pr[k]


# ---------------------------------------------------------------- maps
class MapView:
    """Natural Earth outlines drawn live (2x supersampled) for any lon/lat view. Equirectangular, cos(lat) corrected."""

    def __init__(s, highlight=None, fill_a=0.35):
        s.hl = highlight or {}
        s.fill_a = fill_a
        s.bb = {}
        for iso, c in WORLD.items():
            if not c["rings"]:
                s.bb[iso] = (999, 999, 999, 999)
                continue
            xs = [x for r in c["rings"] for x, _ in r]
            ys = [y for r in c["rings"] for _, y in r]
            s.bb[iso] = (min(xs), min(ys), max(xs), max(ys))

    def xy(s, lo, la, view):
        clo, cla, dpp = view  # centre lon/lat, degrees of longitude per pixel
        k = math.cos(math.radians(cla))
        return W / 2 + (lo - clo) * k / dpp, H / 2 - (la - cla) / dpp

    def draw(s, img, view, alpha=1.0, line=GOLD_D, base=CHAR, hl_alpha=None):
        clo, cla, dpp = view
        k = math.cos(math.radians(cla))
        half_lo, half_la = W / 2 * dpp / k, H / 2 * dpp
        ss = 2
        m = Image.new("L", (W * ss, H * ss), 0)
        fm = {}
        d = ImageDraw.Draw(m)
        lw = max(1, int(1.2 * ss))
        for iso, c in WORLD.items():
            x0, y0, x1, y1 = s.bb[iso]
            if x1 < clo - half_lo - 2 or x0 > clo + half_lo + 2 or y1 < cla - half_la - 2 or y0 > cla + half_la + 2:
                continue
            for r in c["rings"]:
                pts = [((W / 2 + (lo - clo) * k / dpp) * ss, (H / 2 - (la - cla) / dpp) * ss) for lo, la in r]
                if len(pts) > 2:
                    if iso in s.hl:
                        if iso not in fm:
                            fm[iso] = Image.new("L", (W * ss, H * ss), 0)
                        ImageDraw.Draw(fm[iso]).polygon(pts, fill=255)
                    d.line(pts + [pts[0]], fill=255, width=lw)
        lines = m.resize((W, H), Image.BILINEAR)
        for iso, fmask in fm.items():
            col, a = s.hl[iso] if isinstance(s.hl[iso], tuple) and len(s.hl[iso]) == 2 else (s.hl[iso], 1.0)
            ha = a * (hl_alpha if hl_alpha is not None else 1.0) * alpha
            if ha <= 0:
                continue
            fmk = fmask.resize((W, H), Image.BILINEAR)
            img.paste(Image.new("RGB", (W, H), mix(base, col, s.fill_a)), (0, 0), fmk.point(lambda v, q=ha: int(v * q)))
            edge = fmk.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
            img.paste(Image.new("RGB", (W, H), col), (0, 0), edge.point(lambda v, q=ha: int(min(255, v * 2) * q)))
        img.paste(Image.new("RGB", (W, H), line), (0, 0), lines.point(lambda v, q=alpha: int(v * q)))
        return img


def map_plate():
    return dark_plate(0.25).copy()


# ---------------------------------------------------------------- paper helpers
def paper(seed=1):
    return paper_plate(seed=seed).copy()


def ink_text(img, s, kind, size, x, y, t, t0, color=INK, anchor="mm", track=0.0, out=None):
    rise(img, s, kind, size, x, y, t, t0, color, 0.8, 12, anchor, track=track, out=out)


def bar(img, x, y, w, h, color, alpha=1.0, outline=None):
    """Rect from bottom-left (x, y) up h."""
    if h <= 0 or alpha <= 0:
        return
    d = ImageDraw.Draw(img)
    c = color if alpha >= 1 else mix(img.getpixel((int(x + w / 2), int(min(H - 1, max(0, y - h / 2))))), color, alpha)
    d.rectangle([x, y - h, x + w, y], fill=c, outline=outline)


def arrow(img, p0, p1, u, color=GOLD, w=3, head=14):
    if u <= 0:
        return
    d = ImageDraw.Draw(img)
    x = lerp(p0[0], p1[0], eo(u))
    y = lerp(p0[1], p1[1], eo(u))
    d.line([p0, (x, y)], fill=color, width=w)
    if u > 0.6:
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        hd = head * min(1, (u - 0.6) / 0.4)
        d.polygon([(x, y), (x - hd * math.cos(ang - 0.45), y - hd * math.sin(ang - 0.45)), (x - hd * math.cos(ang + 0.45), y - hd * math.sin(ang + 0.45))], fill=color)


def dashed(img, pts, color, w=2, dash=12, gap=10, u=1.0):
    d = ImageDraw.Draw(img)
    tot = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    lim = tot * u
    acc = 0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = math.dist(a, b)
        s_ = 0
        while s_ < L and acc + s_ < lim:
            e = min(L, s_ + dash, lim - acc)
            d.line([(lerp(a[0], b[0], s_ / L), lerp(a[1], b[1], s_ / L)), (lerp(a[0], b[0], e / L), lerp(a[1], b[1], e / L))], fill=color, width=w)
            s_ += dash + gap
        acc += L


def money(v):
    return "{:,}".format(int(round(v)))
