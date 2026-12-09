from brandkit import *

S = 1600
img = dark(S, S, cx=0.5, cy=0.42, warm=1.0, grain=0)
img = draw_mark(img, S * 0.5, S * 0.475, S * 0.44, ring=S * 0.355, ring_w=S * 0.0065)
img = vignette(img, 0.30)
rng = np.random.default_rng(7)
arr = np.asarray(img, np.float32) + rng.standard_normal((S, S, 1)) * 3.0
img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
av = img.resize((800, 800), Image.LANCZOS)
av.save(os.path.join(OUT, "moneymind_profile_800.png"))
img.save(os.path.join(OUT, "moneymind_profile_1600.png"))

# small-size test: circle-cropped at YouTube's real display sizes, on dark and light UI
def circ(im, n):
    t = im.resize((n * 4, n * 4), Image.LANCZOS)
    m = Image.new("L", t.size, 0); ImageDraw.Draw(m).ellipse([0, 0, t.width - 1, t.height - 1], fill=255)
    t.putalpha(m)
    return t.resize((n, n), Image.LANCZOS)
sheet = Image.new("RGB", (900, 420), (15, 15, 15))
light = Image.new("RGB", (900, 200), (255, 255, 255))
x = 30
for n in (176, 98, 48, 36, 24):
    c = circ(av, n)
    sheet.paste(c, (x, 40), c); light.paste(c, (x, 10), c)
    x += n + 40
sheet.paste(light, (0, 220))
sheet.save(os.path.join(OUT, "_avatar_size_test.png"))
