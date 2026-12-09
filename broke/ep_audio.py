"""Score, sound design and final mix for Episode 02 (What happens when a country goes broke?).
Everything is synthesized (numpy/scipy + Spotify Pedalboard), so it is free to use.
Needs out/cues.json from ep_cues.py.   python3 ep_audio.py out/mix.wav"""
import json
import math
import os
import sys
import wave
import numpy as np
from scipy import signal as sg
from pedalboard import Pedalboard, Reverb, Compressor, Limiter, HighpassFilter, HighShelfFilter, Chorus, PeakFilter
import ep_render as R

SR = 48000
items, TOTAL = R.timeline()
CUES = json.load(open(os.path.join(R.HERE, "out", "cues.json")))
N = int(SR * (TOTAL + 0.5))
rng = np.random.default_rng(2)
BUS = {k: np.zeros((2, N), np.float32) for k in ("piano", "strings", "pulse", "sfx", "amb")}
VOX = np.zeros(N, np.float32)
tt = lambda d: np.arange(int(d * SR)) / SR
midi = lambda n: 440.0 * 2 ** ((n - 69) / 12)


def add(bus, t0, x, g=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 < 0:
        x = x[-i0:]
        i0 = 0
    if i0 >= N:
        return
    b = min(len(x), N - i0)
    BUS[bus][0, i0:i0 + b] += x[:b] * g * (1 - max(0, pan))
    BUS[bus][1, i0:i0 + b] += x[:b] * g * (1 + min(0, pan))


def lp(x, fc, o=2):
    return sg.sosfilt(sg.butter(o, min(fc, SR / 2 - 100) / (SR / 2), "low", output="sos"), x)


def hp(x, fc, o=2):
    return sg.sosfilt(sg.butter(o, fc / (SR / 2), "high", output="sos"), x)


def bp(x, a, b, o=2):
    return sg.sosfilt(sg.butter(o, [a / (SR / 2), min(b, SR / 2 - 100) / (SR / 2)], "band", output="sos"), x)


def fade(x, a=0.01, r=0.05):
    t = np.arange(len(x)) / SR
    d = len(x) / SR
    return x * np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, np.maximum(0, d - t) / max(r, 1e-4))


# ------------------------------------------------------------------ instruments
def piano(n, d=4.0, v=0.7):
    f = midi(n)
    t = tt(d)
    B = 0.0004
    x = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * math.sqrt(1 + B * k * k)
        if fk > 16000:
            break
        dec = 1.2 + 0.9 * k * (1 + (n - 60) / 40)
        x += (v ** (0.6 + k * 0.15)) / k ** 1.1 * np.sin(2 * np.pi * fk * t + rng.random()) * np.exp(-t * dec / (1 + 0.4 * (72 - n) / 24))
    x += 0.3 * np.sin(2 * np.pi * f * 1.0012 * t) * np.exp(-t * 1.6)
    ham = lp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 90) * 0.08 * v
    env = np.minimum(1, t / 0.004) * np.minimum(1, np.maximum(0, d - t) / 0.25)
    return (x * 0.18 + ham) * env * v


def strings(notes, d, g=1.0, bright=1800, att=1.8, rel=2.2):
    t = tt(d)
    x = np.zeros_like(t)
    for n in notes:
        for k in range(5):
            det = 1 + 0.0045 * (k - 2)
            x += 2 * ((midi(n) * det * t + rng.random()) % 1.0) - 1
    x /= 5 * len(notes)
    x = lp(x, bright, 2)
    env = np.minimum(1, t / att) ** 1.5 * np.minimum(1, np.maximum(0, d - t) / rel)
    return x * env * g * 0.9


def cello(n, d, g=1.0):
    return strings([n], d, g, 900, 1.2, 1.8)


def drone(n, d, g=1.0):
    t = tt(d)
    x = sum(np.sin(2 * np.pi * midi(n) * h * t + rng.random()) / h ** 1.5 for h in (1, 2, 3))
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t)
    return x * np.minimum(1, t / 3) * np.minimum(1, np.maximum(0, d - t) / 3) * g * 0.35


def kick(g=1.0):
    t = tt(0.5)
    f = 46 + 60 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g


def tick(g=1.0, f=5000):
    t = tt(0.04)
    return hp(rng.standard_normal(len(t)), f) * np.exp(-t * 160) * g


def clock_tick(g=1.0, hi=True):
    t = tt(0.06)
    x = bp(rng.standard_normal(len(t)), 2500 if hi else 1800, 7000) * np.exp(-t * 200)
    x += np.sin(2 * np.pi * (1900 if hi else 1500) * t) * np.exp(-t * 260) * 0.5
    return x * g


def pluck(n, g=1.0):
    t = tt(0.6)
    return sum(np.sin(2 * np.pi * midi(n) * k * t) / k for k in (1, 2, 3)) * np.exp(-t * 9) * g * 0.4


def swell(d, g=1.0, f0=200, f1=2500):
    t = tt(d)
    x = rng.standard_normal(len(t))
    out = np.zeros_like(x)
    L = len(t) // 24
    for b in range(24):
        fc = f0 * (f1 / f0) ** (b / 24)
        s_ = x[b * L:(b + 1) * L if b < 23 else None]
        out[b * L:b * L + len(s_)] = bp(s_, fc * 0.7, fc * 1.4, 1)
    return out * np.sin(np.pi * t / d) ** 2 * g


def boom(g=1.0):
    t = tt(3.0)
    f = 30 + 38 * np.exp(-t * 5)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5) + lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 3) * 0.3) * g


def thud(g=1.0):
    """rubber stamp hitting paper"""
    t = tt(0.35)
    body = np.sin(2 * np.pi * (90 + 80 * np.exp(-t * 40)) * t) * np.exp(-t * 22)
    slap = bp(rng.standard_normal(len(t)), 400, 4000) * np.exp(-t * 70) * 0.6
    return (body + slap) * g


def card_flick(g=1.0):
    t = tt(0.25)
    n = bp(rng.standard_normal(len(t)), 1800, 9000)
    return n * np.sin(np.pi * np.minimum(1, t / 0.25)) ** 3 * np.exp(-t * 6) * g * 0.6


def page(g=1.0, d=0.55):
    t = tt(d)
    e = np.sin(np.pi * t / d) ** 0.7 * (0.6 + 0.4 * np.abs(np.sin(t * 50)))
    return bp(rng.standard_normal(len(t)), 900, 7000) * e * g * 0.5


def crowd(d, g=1.0):
    t = tt(d)
    x = bp(rng.standard_normal(len(t)), 250, 2200)
    m = lp(np.abs(rng.standard_normal(len(t))), 3)
    return x * (0.5 + m / m.max()) * np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, d - t) / 1.5) * g * 0.25


def engines(d, g=1.0):
    t = tt(d)
    x = np.zeros_like(t)
    for k, f in enumerate((31, 37, 44)):
        x += np.sin(2 * np.pi * f * t + k) * (0.7 + 0.3 * np.sin(2 * np.pi * (0.3 + 0.1 * k) * t))
    x += lp(rng.standard_normal(len(t)), 180) * 0.6
    return x * np.minimum(1, t / 2) * np.minimum(1, np.maximum(0, d - t) / 2) * g * 0.18


def room(d, g=1.0, fc=600):
    t = tt(d)
    return lp(rng.standard_normal(len(t)), fc) * np.minimum(1, t / 2) * np.minimum(1, np.maximum(0, d - t) / 2) * g * 0.12


def stones(g=1.0):
    """a few hard knocks (thrown stones / debris) for the riot photograph"""
    x = np.zeros(int(1.6 * SR))
    for k in range(4):
        t = tt(0.12)
        hit = bp(rng.standard_normal(len(t)), 600, 5000) * np.exp(-t * 60) * rng.uniform(0.4, 1)
        i = int(rng.uniform(0, 1.4) * SR)
        x[i:i + len(hit)] += hit
    return x * g


def coin(g=1.0):
    t = tt(1.2)
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dk) for f, dk in ((3150, 4), (4720, 6), (6830, 9)))
    return x * g * 0.12


# ------------------------------------------------------------------ harmony: D minor, darker than the Buffett film
Dm = [38, 50, 53, 57, 62]
Bb = [34, 50, 53, 58, 62]
F = [41, 53, 57, 60, 65]
C = [36, 52, 55, 60, 64]
Gm = [43, 50, 55, 58, 62]
A = [45, 52, 57, 61, 64]
Am = [45, 52, 57, 60, 64]
CH = {0: [Dm, Bb, Gm, A], 1: [Dm, Bb, F, C], 2: [Dm, Gm, Bb, A], 3: [Dm, Bb, Gm, A], 4: [Dm, C, Bb, A],
      5: [F, C, Dm, Bb], 6: [Bb, F, Dm, C], 7: [Bb, C, F, Dm], 8: [Bb, F, Gm, C]}
BPM = {0: 58, 1: 62, 2: 66, 3: 84, 4: 80, 5: 60, 6: 64, 7: 66, 8: 60}


def sections():
    out = []
    cur = 0
    for it in items:
        if it["kind"] == "chapter":
            cur = it["n"]
        st = it["f0"] / R.FPS
        out.append((cur, st, st + it["nf"] / R.FPS, it))
    return out


def piano_part(t0, t1, ch, dens=1.0, v=0.55, arp=False, oct_=0):
    q = 60 / BPM[ch]
    bar = 4 * q
    t = t0
    i = 0
    while t < t1 - 1.0:
        c = CH[ch][i % 4]
        d = min(bar * 2, t1 - t) + 2.5
        add("piano", t, piano(c[0] + oct_, d, v * 0.8), 1.0, -0.2)
        if arp:
            for k in range(8):
                if t + k * q / 2 > t1 - 0.5:
                    break
                n = c[1 + (k * 3) % 4] + 12 + oct_
                add("piano", t + k * q / 2, piano(n, 2.4, v * (0.5 + 0.1 * (k % 2 == 0))), 1.0, 0.25 * math.sin(k))
        else:
            mel = [c[-1] + 12, c[-2] + 12, c[-3] + 12]
            for k, n in enumerate(mel[: max(1, int(round(3 * dens)))]):
                tk = t + k * q * 1.5 + q * 0.5
                if tk < t1 - 1:
                    add("piano", tk, piano(n + oct_, 3.5, v * 0.7), 1.0, 0.3 * (k - 1))
        t += bar * (1 if arp else 2)
        i += 1


def strings_part(t0, t1, ch, g=1.0, bright=1600, low=False):
    q = 60 / BPM[ch]
    bar = 8 * q
    t = t0
    i = 0
    while t < t1 - 0.5:
        c = CH[ch][i % 4]
        d = min(bar, t1 - t) + 2.0
        if not low:
            add("strings", t, strings(c[1:], d, g, bright), 1.0, 0)
        else:
            add("strings", t, strings(c[1:3], d, g * 0.8, bright * 0.7), 1.0, 0)
        add("strings", t, cello(c[0], d, g * 0.8), 1.0, 0)
        t += bar
        i += 1


def pulse_part(t0, t1, ch, g=1.0):
    """ticking clock-like pulse with soft kicks"""
    q = 60 / BPM[ch]
    t = t0
    i = 0
    while t < t1 - 0.3:
        c = CH[ch][(i // 8) % 4]
        if i % 4 == 0:
            add("pulse", t, kick(0.45 * g), 1.0)
        add("pulse", t, clock_tick(0.22 * g, i % 2 == 0), 1.0, 0.35 * (1 if i % 2 else -1))
        if i % 2 == 0:
            add("pulse", t, pluck(c[0] + 12, 0.35 * g), 1.0, -0.2)
        t += q
        i += 1


# ------------------------------------------------------------------ score by section
secs = sections()
groups = []
for ch, a, b, it in secs:
    k = it["kind"]
    if groups and groups[-1][0] == ch and k == "seg" and groups[-1][3] == "seg":
        groups[-1][2] = b
    else:
        groups.append([ch, a, b, k])

for ch, a, b, kind in groups:
    if kind == "chapter":
        add("sfx", a + 0.2, swell(2.6, 0.45, 250, 2800), 1.0)
        add("piano", a + 0.6, piano(CH[ch][0][-1] + 12, 4.5, 0.5), 0.9, 0.2)
        add("strings", a + 0.3, cello(CH[ch][0][0] - 12 + 12, 5.5, 0.5), 1.0)
        continue
    if kind != "seg":
        continue
    if ch == 0:   # intro: a low drone, sparse high piano, ticking clock in the first scene
        add("strings", a, drone(26, b - a + 1, 0.9), 1.0)
        piano_part(a + 2.0, b - 0.5, 0, 0.35, 0.42)
        strings_part(a + 30, b, 0, 0.35, 1000, low=True)
    elif ch in (1, 2):   # sparse piano, explanation
        piano_part(a + 0.5, b - 0.3, ch, 0.7 if ch == 1 else 1.0, 0.45, arp=(ch == 2))
        strings_part(a + 10, b, ch, 0.3 if ch == 1 else 0.38, 1100, low=True)
    elif ch in (3, 4):   # ticking pulse + low strings: the crisis
        pulse_part(a, b - 0.5, ch, 0.8 if ch == 3 else 0.65)
        strings_part(a, b, ch, 0.45, 1300, low=True)
        piano_part(a + 4, b, ch, 0.35, 0.3)
    elif ch == 5:        # intimate piano: who pays
        piano_part(a, b, 5, 0.9, 0.48, arp=True)
        strings_part(a + 20, b, 5, 0.3, 1100)
    elif ch in (6, 7):   # lifting strings: rescue and recovery
        strings_part(a, b, ch, 0.55, 1700 + 200 * (ch - 6))
        piano_part(a + 4, b, ch, 0.6, 0.4)
    elif ch == 8:        # warm resolve
        piano_part(a, b - 6, 8, 0.9, 0.48)
        strings_part(a + 6, b - 4, 8, 0.6, 1900)

for ch, a, b, it in secs:
    k = it["kind"]
    if k == "title":
        add("sfx", a + 0.1, boom(0.9), 1.0)
        add("strings", a + 0.2, strings([50, 53, 57, 62, 65], it["dur"] + 3, 0.8, 2000, 1.0, 3.0), 1.0)
        add("strings", a + 0.2, cello(26, it["dur"] + 3, 0.6), 1.0)
    if k == "seg" and it["key"] == "end":
        for n, v, p in ((41, 0.6, -0.2), (53, 0.5, 0.0), (57, 0.45, 0.2), (65, 0.4, 0.35)):
            add("piano", a + 0.4, piano(n, 8, v), 1.0, p)
        add("strings", a, strings([53, 57, 60, 65], it["dur"] + 3, 0.65, 1500, 2.0, 3.5), 1.0)
    if k == "credits":
        add("piano", a + 0.5, piano(65, 6, 0.35), 1.0)
        add("piano", a + 2.5, piano(62, 6, 0.3), 1.0, 0.2)

# ------------------------------------------------------------------ sound design
CUE_SFX = {"red": lambda: thud(0.9), "redlabel": lambda: thud(0.45), "card": lambda: card_flick(0.7), "question": lambda: swell(1.6, 0.25, 300, 2200)}
for i, (ch, a, b, it) in enumerate(secs):
    for kind, t0 in CUES[i]:
        x = CUE_SFX[kind]()
        add("sfx", a + t0 - (0.8 if kind == "question" else 0.0) + (0.05 if kind.startswith("red") else 0.0), x, 1.0, 0.1)
    if it["kind"] != "seg":
        continue
    key = it["key"]
    sc = R.make(it)
    P = lambda ph: a + sc.P(ph)
    if key == "i1":
        add("amb", a, room(it["dur"], 0.8), 1.0)
        for j in range(int(P("Investors") - a)):
            add("sfx", a + 0.6 + j, clock_tick(0.32, j % 2 == 0), 1.0, 0.5)
        add("sfx", P("can no longer afford") + 0.1, page(0.5, 0.35), 1.0, -0.4)
    if key == "c1d":
        add("sfx", P("issuing bonds") - 0.2, page(0.7), 1.0, 0.2)
    if key == "c3d":
        add("sfx", P("bankruptcy court") + 0.1, thud(0.4), 1.0)
    if key == "c4b":
        add("amb", a, crowd(it["dur"] + 1, 1.1), 1.0)
        add("sfx", a + 1.0, stones(0.35), 1.0, -0.3)
    if key == "c4c":
        add("amb", a + 3, crowd(it["dur"] - 6, 0.6), 1.0)
        add("sfx", P("The crisis showed") + 0.6, coin(0.6), 1.0)
    if key == "c4e":
        add("amb", P("Fuel became") - 0.5, engines(it["dur"] - (P("Fuel became") - a) + 0.5, 1.0), 1.0)
        add("amb", P("widespread public") - 1.0, crowd(5, 0.8), 1.0)
    if key == "c6b":
        add("sfx", P("The country must work") + 0.2, page(0.7), 1.0)
    if key == "c6d":
        tl = P("take a long time")
        for j in range(int((P("Which brings us") - tl) * 2.2)):
            add("sfx", tl + j / 2.2, page(0.22, 0.28), 1.0, 0.3)
    if key == "c7b":
        add("amb", P("received international") - 0.3, crowd(P("And the costs") - P("received international") + 4, 0.7), 1.0)
    if key == "c8a":
        add("sfx", P("billions") - 0.1, coin(0.4), 1.0, -0.2)

# ------------------------------------------------------------------ narration
for ch, a, b, it in secs:
    if it["kind"] != "seg":
        continue
    with wave.open(os.path.join(R.VO, it["key"] + ".wav")) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    i0 = int((a + it["lead"]) * SR)
    b_ = min(len(x), N - i0)
    VOX[i0:i0 + b_] += fade(x[:b_], 0.005, 0.03)

# ------------------------------------------------------------------ mix
chains = {
    "piano": Pedalboard([HighpassFilter(60), Reverb(room_size=0.78, damping=0.6, wet_level=0.35, dry_level=0.8), Compressor(-20, 2)]),
    "strings": Pedalboard([HighpassFilter(40), Chorus(rate_hz=0.3, depth=0.2, mix=0.4), Reverb(room_size=0.88, damping=0.55, wet_level=0.38, dry_level=0.72)]),
    "pulse": Pedalboard([HighpassFilter(35), Compressor(-18, 3), Reverb(room_size=0.35, wet_level=0.14)]),
    "sfx": Pedalboard([Reverb(room_size=0.4, wet_level=0.15, dry_level=0.95)]),
    "amb": Pedalboard([HighpassFilter(50), Reverb(room_size=0.7, wet_level=0.3)]),
}
gains = {"piano": 0.55, "strings": 0.45, "pulse": 0.42, "sfx": 0.6, "amb": 0.45}
music = np.zeros((2, N), np.float32)
for k in ("piano", "strings", "pulse"):
    music += chains[k](BUS[k], SR) * gains[k]
fx = chains["sfx"](BUS["sfx"], SR) * gains["sfx"] + chains["amb"](BUS["amb"], SR) * gains["amb"]

vo = Pedalboard([HighpassFilter(70), PeakFilter(200, -2.0, 1.0), PeakFilter(3200, 2.0, 1.0), Compressor(-22, 3, 5, 120),
                 Reverb(room_size=0.12, wet_level=0.04, dry_level=1.0)])(VOX[None], SR)[0]
vo = vo / (np.abs(vo).max() + 1e-9) * 0.7


def movavg(x, w):
    c = np.cumsum(np.concatenate([[0.0], x.astype(np.float64)]))
    y = (c[w:] - c[:-w]) / w
    pad = len(x) - len(y)
    return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])]).astype(np.float32)


env = movavg(np.abs(VOX), int(0.25 * SR))
env = np.clip(env / (env.max() * 0.15 + 1e-9), 0, 1)
env = movavg(env, int(0.4 * SR))
duck = 1 - 0.55 * np.clip(env, 0, 1)
music = music / (np.abs(music).max() + 1e-9) * 0.42
fx = fx / (np.abs(fx).max() + 1e-9) * 0.33
fx = fx * (1 - 0.3 * np.clip(env, 0, 1))[None]
mix = music * duck[None] + fx + np.stack([vo, vo])
_v = np.abs(vo) > 0.02
_r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
print("voice %.1f dB | music under voice %.1f dB | music alone %.1f dB" % (_r(vo[_v]), _r((music * duck[None])[0][_v]), _r(music[0][~_v])))
mix = Pedalboard([HighShelfFilter(10000, -1.0), Compressor(-14, 2.0, 15, 200), Limiter(-1.5)])(mix.astype(np.float32), SR)
tg = np.arange(N) / SR
mix *= 0.79 * np.minimum(1, tg / 0.4) * np.minimum(1, np.maximum(0, TOTAL - tg) / 2.0)
pcm = (np.clip(mix, -1, 1).T * 32767).astype(np.int16)
out = sys.argv[1]
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("mix", out, "%.1f s" % TOTAL)
