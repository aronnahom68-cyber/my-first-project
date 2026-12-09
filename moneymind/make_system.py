"""Banner, thumbnail mockups, Shorts cover and brand sheet for MoneyMind."""
from brandkit import *
from doc_core import silhouette


def grainify(img, k=4.0, seed=11):
    rng = np.random.default_rng(seed)
    w, h = img.size
    a = np.asarray(img, np.float32) + rng.standard_normal((h, w, 1)) * k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def rings(img, cx, cy, r0, n, step, color=GOLD, alpha=0.10, width=2):
    """Faint concentric rings: the avatar's ring, rippling outward (an idea spreading)."""
    w, h = img.size
    ss = 2
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    for i in range(n):
        r = (r0 + i * step) * ss
        a = int(255 * (1 - i / n) ** 1.5)
        d.ellipse([cx * ss - r, cy * ss - r, cx * ss + r, cy * ss + r], outline=a, width=width * ss)
    m = m.resize((w, h), Image.LANCZOS)
    ma = (np.asarray(m, np.float32) / 255 * alpha)[..., None]
    return comp(img, np.ones((h, w, 3), np.float32) * np.array(color, np.float32), ma)


def wordmark(d, x, y, size, color=GOLD_L, anchor="lm", sub=None):
    f = font("disp", size)
    tw = tracked(d, (x, y), "MONEYMIND", f, color, track=140, anchor=anchor)
    return tw


def corner_mark(img, x, y, s=44):
    """Small brand signature used on every thumbnail: the aperture + a hairline."""
    return draw_mark(img, x, y, s, spill=False)


# ------------------------------------------------------------------ banner 2560x1440
def banner():
    W, H = 2560, 1440
    img = dark(W, H, cx=0.40, cy=0.47, warm=1.0, grain=0)
    cx, cy = 1280 - 520, 720
    img = rings(img, cx, cy, 150, 14, 120, alpha=0.11)
    img = glow(img, cx - 40, cy - 60, 520, (120, 92, 50), 0.35, 2.2)
    img = draw_mark(img, cx, cy - 6, 190, ring=150, ring_w=3.2)
    d = ImageDraw.Draw(img)
    x0 = cx + 230
    tw = tracked(d, (x0, cy - 34), "MONEYMIND", font("disp", 118), GOLD_L, track=120, anchor="lm")
    d.line([(x0 + 4, cy + 46), (x0 + 4 + 240, cy + 46)], fill=GOLD_D, width=2)
    tracked(d, (x0 + 4, cy + 92), "HOW THE WORLD REALLY WORKS", font("sans_m", 25), CREAM, track=320, anchor="lm")
    d.text((x0 + 4, cy + 142), "The people, systems and ideas behind money, power and progress.", font=font("corm_i", 34), fill=MUTE, anchor="lm")
    img = vignette(img, 0.22)
    img = grainify(img, 4.0)
    img.save(os.path.join(OUT, "moneymind_banner_2560x1440.png"))
    # preview with YouTube safe zones
    p = img.copy()
    dd = ImageDraw.Draw(p)
    sx, sy = (W - 1546) // 2, (H - 423) // 2
    dd.rectangle([sx, sy, sx + 1546, sy + 423], outline=(90, 200, 255), width=4)
    dd.rectangle([(W - 2560) // 2, (H - 423) // 2, W, (H + 423) // 2], outline=(255, 120, 90), width=3)
    dd.text((sx + 10, sy + 10), "safe on all devices (1546x423)", font=font("sans_m", 26), fill=(90, 200, 255))
    dd.text((14, (H - 423) // 2 + 10), "desktop (2560x423)", font=font("sans_m", 26), fill=(255, 120, 90))
    p.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, "_banner_safezones.png"))


# ------------------------------------------------------------------ thumbnails 1280x720
def thumb_story():
    """STORY / documentary mode: one figure, one light, three words."""
    W, H = 1280, 720
    img = dark(W, H, cx=0.62, cy=0.36, grain=0)
    img = glow(img, 830, 250, 300, (255, 214, 150), 0.55, 2.4)
    rgba = img.convert("RGBA")
    sil = silhouette(640)
    rgba.alpha_composite(sil, (W - sil.width + 40, H - sil.height + 70))
    img = rgba.convert("RGB")
    d = ImageDraw.Draw(img)
    tracked(d, (70, 210), "WARREN BUFFETT", font("sans_b", 30), GOLD, track=260, anchor="lm")
    d.text((64, 310), "The Man", font=font("disp", 112), fill=CREAM, anchor="lm")
    d.text((64, 430), "Behind the", font=font("disp", 112), fill=CREAM, anchor="lm")
    d.text((64, 550), "Billions", font=font("disp_i", 120), fill=GOLD_L, anchor="lm")
    img = corner_mark(img, 54, 662, 40)
    return grainify(vignette(img, 0.25), 4.0)


def thumb_explainer():
    """EXPLAIN mode: cream paper, ink line diagram, one gold idea. Bright = stands out in the feed."""
    W, H = 1280, 720
    img = paper(W, H, seed=4)
    d = ImageDraw.Draw(img)
    # line diagram: one coin becomes many (a loan becoming deposits) - pure geometry, no currency symbol
    cx, cy = 900, 360
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], outline=INK, width=6)
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], outline=INK, width=3)
    for i, (dx, dy) in enumerate([(-260, -190), (240, -200), (-250, 200), (250, 190), (0, -270), (0, 270)]):
        x, y = cx + dx, cy + dy
        col = GOLD_D if i < 2 else INK
        d.line([(cx + dx * 0.32, cy + dy * 0.32), (x - dx * 0.17, y - dy * 0.17)], fill=col, width=4)
        d.ellipse([x - 38, y - 38, x + 38, y + 38], outline=col, width=5)
    d.text((70, 250), "WHERE DOES", font=font("sans_b", 92), fill=INK, anchor="lm")
    d.text((70, 360), "MONEY", font=font("sans_b", 150), fill=INK, anchor="lm")
    d.text((70, 480), "come from?", font=font("disp_i", 96), fill=GOLD_D, anchor="lm")
    d.line([(74, 560), (330, 560)], fill=RED, width=6)
    img = draw_mark(img, 54, 662, 40, spill=False, flat=INK)
    return grainify(img, 2.5)


def thumb_investigation():
    """INVESTIGATE mode: evidence on the table, a red mark, a question left open."""
    W, H = 1280, 720
    img = dark(W, H, cx=0.70, cy=0.55, grain=0)
    img = glow(img, 900, 380, 420, (255, 214, 150), 0.30, 2.0)
    # a document under the lamp
    doc = paper(420, 540, seed=9).convert("RGBA")
    dd = ImageDraw.Draw(doc)
    for i in range(14):
        y = 120 + i * 28
        dd.line([(40, y), (40 + (330 if i % 4 else 220), y)], fill=(120, 108, 90, 255), width=5)
    dd.text((40, 60), "ANNUAL REPORT", font=font("sans_b", 30), fill=INK)
    dd.rectangle([30, 288, 390, 330], outline=RED + (255,), width=5)
    doc = doc.rotate(-7, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", doc.size, (0, 0, 0, 0))
    sh.putalpha(doc.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.6)))
    rgba = img.convert("RGBA")
    rgba.alpha_composite(sh, (760, 120))
    rgba.alpha_composite(doc, (735, 95))
    img = rgba.convert("RGB")
    d = ImageDraw.Draw(img)
    tracked(d, (70, 200), "INVESTIGATION", font("sans_b", 28), RED[:1] + (60, 52) if False else (196, 70, 58), track=300, anchor="lm")
    d.text((64, 300), "THE COMPANY", font=font("sans_b", 92), fill=CREAM, anchor="lm")
    d.text((64, 400), "NOBODY", font=font("sans_b", 92), fill=CREAM, anchor="lm")
    d.text((64, 505), "noticed.", font=font("disp_i", 100), fill=GOLD_L, anchor="lm")
    img = corner_mark(img, 54, 662, 40)
    return grainify(vignette(img, 0.25), 4.0)


def shorts_cover():
    W, H = 1080, 1920
    img = dark(W, H, cx=0.5, cy=0.30, grain=0)
    img = rings(img, 540, 560, 120, 8, 95, alpha=0.10)
    img = draw_mark(img, 540, 560, 230, ring=190, ring_w=3)
    d = ImageDraw.Draw(img)
    tracked(d, (540, 900), "60-SECOND IDEA", font("sans_b", 34), GOLD, track=300)
    d.text((540, 1040), "Why is a", font=font("disp", 110), fill=CREAM, anchor="mm")
    d.text((540, 1170), "diamond", font=font("disp", 110), fill=CREAM, anchor="mm")
    d.text((540, 1300), "worth more", font=font("disp", 110), fill=CREAM, anchor="mm")
    d.text((540, 1430), "than water?", font=font("disp_i", 116), fill=GOLD_L, anchor="mm")
    return grainify(vignette(img, 0.25), 4.0)


def sheet():
    W, H = 2400, 1500
    img = dark(W, H, cx=0.3, cy=0.3, grain=0)
    d = ImageDraw.Draw(img)
    tracked(d, (120, 110), "MONEYMIND · BRAND SYSTEM", font("sans_b", 30), GOLD, track=300, anchor="lm")
    d.text((120, 170), "How the world really works.", font=font("corm_i", 46), fill=MUTE, anchor="lm")
    # marks
    img = draw_mark(img, 300, 470, 260, ring=210, ring_w=3.5)
    pap = paper(420, 420, seed=2)
    pap = draw_mark(pap, 210, 210, 230, spill=False, flat=INK, ring=180, ring_color=INK, ring_w=4)
    img.paste(pap, (560, 260))
    blk = Image.new("RGB", (420, 420), (12, 12, 11))
    blk = draw_mark(blk, 210, 210, 230, spill=False, flat=CREAM, ring=180, ring_color=CREAM, ring_w=4)
    img.paste(blk, (1020, 260))
    d = ImageDraw.Draw(img)
    for x, t in ((300, "PRIMARY · light through the aperture"), (770, "ONE-COLOUR · ink on paper"), (1230, "ONE-COLOUR · cream on black")):
        tracked(d, (x, 720), t, font("sans_m", 19), MUTE, track=200)
    # wordmark lockup
    tracked(d, (1560, 380), "MONEYMIND", font("disp", 92), GOLD_L, track=120, anchor="lm")
    d.line([(1564, 450), (1760, 450)], fill=GOLD_D, width=2)
    tracked(d, (1564, 494), "HOW THE WORLD REALLY WORKS", font("sans_m", 21), CREAM, track=320, anchor="lm")
    # palette
    pal = [("CHARCOAL", (22, 21, 19), "#161513"), ("SHADOW", (34, 32, 29), "#22201D"), ("VINTAGE GOLD", GOLD, "#C9A34E"),
           ("PALE GOLD", GOLD_L, "#E2C480"), ("CREAM", CREAM, "#EEE5D1"), ("PAPER", PAPER, "#E7DCC4"),
           ("INK", INK, "#2C261F"), ("ARCHIVE RED", RED, "#8A1E1E"), ("ASH", MUTE, "#928A7C")]
    for i, (n, c, hx) in enumerate(pal):
        x = 120 + i * 240
        d.rectangle([x, 820, x + 200, 960], fill=c, outline=(70, 64, 56), width=1)
        tracked(d, (x, 990), n, font("sans_b", 17), CREAM, track=200, anchor="lm")
        d.text((x, 1020), hx, font=font("mono", 20), fill=MUTE, anchor="lm")
    # type
    d.text((120, 1150), "Playfair Display", font=font("disp", 60), fill=CREAM, anchor="lm")
    d.text((120, 1210), "Titles, wordmark, the big statement", font=font("sans", 22), fill=MUTE, anchor="lm")
    d.text((880, 1150), "Cormorant Garamond Italic", font=font("corm_i", 60), fill=GOLD_L, anchor="lm")
    d.text((880, 1210), "Questions, quotes, the human voice", font=font("sans", 22), fill=MUTE, anchor="lm")
    tracked(d, (1700, 1150), "INTER DISPLAY", font("sans_b", 46), CREAM, track=200, anchor="lm")
    d.text((1700, 1210), "Labels, dates, data, Shorts captions", font=font("sans", 22), fill=MUTE, anchor="lm")
    d.text((120, 1390), "Rule of one: one light source, one gold idea, one question per frame.", font=font("corm_i", 40), fill=MUTE, anchor="lm")
    img = grainify(vignette(img, 0.2), 3.5)
    img.save(os.path.join(OUT, "_brand_sheet.png"))


if __name__ == "__main__":
    banner()
    ts = [thumb_story(), thumb_explainer(), thumb_investigation()]
    for n, t in zip(("story", "explain", "investigate"), ts):
        t.save(os.path.join(OUT, f"thumb_{n}.png"))
    g = Image.new("RGB", (1280 * 3 + 80, 720 + 40), (10, 10, 9))
    for i, t in enumerate(ts):
        g.paste(t, (20 + i * 1300, 20))
    g.resize((g.width // 2, g.height // 2), Image.LANCZOS).save(os.path.join(OUT, "_thumbnail_modes.png"))
    shorts_cover().save(os.path.join(OUT, "shorts_cover_example.png"))
    sheet()
    print("done")
