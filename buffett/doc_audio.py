"""Score, sound design and final mix for the Buffett documentary.
Everything here is synthesized (numpy/scipy + Spotify Pedalboard), so it is free to use.
python3 doc_audio.py out/mix.wav"""
import math
import os
import sys
import wave
import numpy as np
from scipy import signal as sg
from pedalboard import Pedalboard, Reverb, Compressor, Limiter, HighpassFilter, LowpassFilter, LowShelfFilter, HighShelfFilter, Chorus, Delay, PeakFilter
import doc_render as R

SR = 48000
items, TOTAL = R.timeline()
N = int(SR * (TOTAL + 0.5))
rng = np.random.default_rng(1)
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
    # second string slightly detuned (beating) + hammer noise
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
            ph = rng.random()
            x += 2 * ((midi(n) * det * t + ph) % 1.0) - 1
    x /= 5 * len(notes)
    # vibrato via slow amplitude shimmer + filter
    x = lp(x, bright, 2)
    env = np.minimum(1, t / att) ** 1.5 * np.minimum(1, np.maximum(0, d - t) / rel)
    return x * env * g * 0.9


def cello(n, d, g=1.0):
    return strings([n], d, g, 900, 1.2, 1.8)


def kick(g=1.0):
    t = tt(0.5)
    f = 48 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g


def tick(g=1.0, f=6000):
    t = tt(0.04)
    return hp(rng.standard_normal(len(t)), f) * np.exp(-t * 160) * g


def pluck(n, g=1.0):
    t = tt(0.6)
    x = sum(np.sin(2 * np.pi * midi(n) * k * t) / k for k in (1, 2, 3)) * np.exp(-t * 9)
    return x * g * 0.4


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
    f = 32 + 40 * np.exp(-t * 5)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5) + lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 3) * 0.3) * g


def click_sfx(g=1.0):
    t = tt(0.08)
    return (bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 120) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 200) * 0.4) * g


def page(g=1.0, d=0.55):
    t = tt(d)
    n = rng.standard_normal(len(t))
    e = np.sin(np.pi * t / d) ** 0.7 * (0.6 + 0.4 * np.abs(np.sin(t * 50)))
    return bp(n, 900, 7000) * e * g * 0.5


def typewriter_key(g=1.0):
    t = tt(0.05)
    return (bp(rng.standard_normal(len(t)), 2000, 8000) * np.exp(-t * 180) + np.sin(2 * np.pi * 220 * t) * np.exp(-t * 120) * 0.3) * g


def crowd(d, g=1.0):
    t = tt(d)
    x = bp(rng.standard_normal(len(t)), 250, 2200)
    m = lp(np.abs(rng.standard_normal(len(t))), 3)
    return x * (0.5 + m / m.max()) * np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 1.5) * g * 0.25


def room(d, g=1.0, fc=600):
    t = tt(d)
    return lp(rng.standard_normal(len(t)), fc) * np.minimum(1, t / 2) * np.minimum(1, (d - t) / 2) * g * 0.12


def crickets(d, g=1.0):
    t = tt(d)
    x = np.zeros_like(t)
    for k in range(3):
        f = 4200 + 300 * k
        gate = (np.sin(2 * np.pi * (2.3 + k * 0.4) * t + k) > 0.6).astype(np.float32)
        gate = lp(gate, 30)
        x += np.sin(2 * np.pi * f * t) * gate * (np.sin(2 * np.pi * 28 * t) > 0) * 0.3
    return x * np.minimum(1, t / 2) * np.minimum(1, (d - t) / 2) * g * 0.15


# ------------------------------------------------------------------ chords (D major / B minor)
Bm = [47, 54, 59, 62, 66]
G = [43, 50, 55, 59, 62]
D = [38, 50, 54, 57, 62]
A = [45, 52, 57, 61, 64]
Em = [40, 52, 55, 59, 64]
FsM = [42, 54, 57, 62]  # D/F#
CH = {1: [Bm, G, D, A], 2: [D, A, Bm, G], 3: [Bm, G, D, A], 4: [G, FsM, Em, D], 5: [D, Bm, G, A], 6: [Bm, G, Bm, A], 7: [G, A, Bm, D]}
BPM = {1: 60, 2: 72, 3: 92, 4: 66, 5: 70, 6: 56, 7: 60}


def chapter_of(it, cur):
    return it["n"] if it["kind"] == "chapter" else cur


def sections():
    out = []
    cur = 1
    for it in items:
        if it["kind"] == "chapter":
            cur = it["n"]
        st = it["f0"] / R.FPS
        out.append((cur, st, st + it["nf"] / R.FPS, it))
    return out


def piano_part(t0, t1, ch, dens=1.0, v=0.55, arp=False):
    q = 60 / BPM[ch]
    bar = 4 * q
    t = t0
    i = 0
    while t < t1 - 1.0:
        c = CH[ch][i % 4]
        d = min(bar * 2, t1 - t) + 2.5
        add("piano", t, piano(c[0] - 12 + 12, d, v * 0.8), 1.0, -0.2)
        if arp:
            for k in range(8):
                if t + k * q / 2 > t1 - 0.5:
                    break
                n = c[1 + (k * 3) % 4] + 12
                add("piano", t + k * q / 2, piano(n, 2.4, v * (0.55 + 0.1 * (k % 2 == 0))), 1.0, 0.25 * math.sin(k))
        else:
            mel = [c[-1] + 12, c[-2] + 12, c[-3] + 12]
            for k, n in enumerate(mel[: max(1, int(3 * dens))]):
                tk = t + k * q * 1.5 + q * 0.5
                if tk < t1 - 1:
                    add("piano", tk, piano(n, 3.5, v * 0.7), 1.0, 0.3 * (k - 1))
        t += bar * (1 if arp else 2)
        i += 1


def strings_part(t0, t1, ch, g=1.0, bright=1600):
    q = 60 / BPM[ch]
    bar = 8 * q
    t = t0
    i = 0
    while t < t1 - 0.5:
        c = CH[ch][i % 4]
        d = min(bar, t1 - t) + 2.0
        add("strings", t, strings(c[1:], d, g, bright), 1.0, 0)
        add("strings", t, cello(c[0], d, g * 0.8), 1.0, 0)
        t += bar
        i += 1


def pulse_part(t0, t1, ch, g=1.0):
    q = 60 / BPM[ch]
    t = t0
    i = 0
    while t < t1 - 0.3:
        c = CH[ch][(i // 8) % 4]
        if i % 2 == 0:
            add("pulse", t, kick(0.5 * g), 1.0)
        add("pulse", t + q / 2, tick(0.25 * g), 1.0, 0.3)
        add("pulse", t, pluck(c[0] + 12, 0.5 * g), 1.0, -0.2)
        if i % 4 == 2:
            add("pulse", t + q / 4, pluck(c[2] + 12, 0.35 * g), 1.0, 0.3)
        t += q
        i += 1


# ------------------------------------------------------------------ score by section
secs = sections()
# group consecutive items by chapter
groups = []
for ch, a, b, it in secs:
    if groups and groups[-1][0] == ch and it["kind"] not in ("chapter", "cold") and groups[-1][3] not in ("chapter", "cold"):
        groups[-1][2] = b
    else:
        groups.append([ch, a, b, it["kind"]])

for ch, a, b, kind in groups:
    if kind == "cold":
        # cold open: hit on frame one, a dark held chord, a riser into the hard cut
        add("sfx", a + 0.0, boom(0.55), 1.0)
        add("strings", a + 0.0, strings([47, 54, 59, 62], b - a + 0.4, 0.55, 1100, 0.15, 0.5), 1.0)
        add("strings", a + 0.0, cello(35, b - a + 0.4, 0.5), 1.0)
        add("piano", a + 1.15, piano(71, 3.0, 0.45), 1.0, 0.2)
        add("sfx", a + 1.05, page(0.35, 0.3), 1.0, -0.3)
        add("sfx", b - 2.1, swell(2.0, 0.45, 200, 3200), 1.0)
        add("sfx", b - 0.08, boom(0.5), 1.0)
        continue
    if kind == "chapter":
        add("sfx", a + 0.2, swell(2.6, 0.5, 300, 3000), 1.0)
        add("piano", a + 0.6, piano(CH[ch][0][-1] + 12, 4.5, 0.5), 0.9, 0.2)
        continue
    if ch == 1:
        piano_part(a + 1.0, b - 0.5, 1, 0.7, 0.5)
        strings_part(a + 12, b, 1, 0.5, 1200)
    elif ch == 2:
        piano_part(a, b, 2, 1, 0.45, arp=True)
        strings_part(a, b, 2, 0.35, 1400)
    elif ch == 3:
        pulse_part(a, b - 0.5, 3, 0.8)
        strings_part(a, b, 3, 0.35, 1600)
        piano_part(a, b, 3, 0.6, 0.35)
    elif ch == 4:
        strings_part(a, b, 4, 0.8, 1900)
        piano_part(a, b, 4, 0.8, 0.45)
    elif ch == 5:
        piano_part(a, b, 5, 0.8, 0.45, arp=True)
        strings_part(a + 8, b, 5, 0.5, 1700)
    elif ch == 6:
        strings_part(a, b, 6, 0.55, 1200)
        piano_part(a + 4, b, 6, 0.4, 0.4)
    elif ch == 7:
        piano_part(a, b - 8, 7, 0.9, 0.5)
        strings_part(a + 6, b - 6, 7, 0.6, 1800)

# title + ending accents
for ch, a, b, it in secs:
    k = it["kind"]
    if k == "title":
        add("sfx", a + 0.1, boom(0.9), 1.0)
        add("strings", a + 0.2, strings([50, 57, 62, 66, 69], it["dur"] + 3, 0.9, 2200, 1.0, 3.0), 1.0)
    if k == "end":
        add("piano", a + 0.8, piano(50, 7, 0.6), 1.0, -0.2)
        add("piano", a + 0.8, piano(57, 7, 0.5), 1.0, 0.1)
        add("piano", a + 0.8, piano(66, 7, 0.45), 1.0, 0.3)
        add("strings", a, strings([50, 57, 62, 66], it["dur"] + 2, 0.7, 1500, 2.0, 3.5), 1.0)
    if k == "credits":
        add("piano", a + 0.5, piano(62, 6, 0.4), 1.0)

# ------------------------------------------------------------------ sound design tied to scenes
def scene_obj(it):
    return R.make(it)


for ch, a, b, it in secs:
    if it["kind"] != "seg":
        continue
    i = it["idx"]
    sc = scene_obj(it)
    if i == 0:
        add("sfx", a + 0.2, room(it["dur"], 0.8), 1.0)
        tl = sc.P("They waited", 0.4) if "They waited" in sc.txt else sc.P("they waited")
        add("sfx", a + tl + 0.6, click_sfx(0.9), 1.0, -0.2)
        add("amb", a + 1.0, crowd(tl - 0.5, 0.35), 1.0)  # distant market/TV chatter, fades before the lamp
    if i in (4, 6, 15, 16, 20):  # paper scenes: page turn on entry
        add("sfx", a + 0.1, page(0.8), 1.0, 0.2)
    if i == 3:
        add("sfx", a + sc.P("Warren was the kind") - 0.4, page(0.8), 1.0, -0.2)
    if i == 6:
        for k, ph in enumerate(["with money from", "His own contribution"]):
            t0 = sc.P(ph)
            n = 18
            for j in range(n):
                add("sfx", a + t0 + j / 22.0, typewriter_key(0.5), 1.0, 0.3)
    if i == 7:
        add("amb", a, room(it["dur"], 1.2, 300), 1.0)
    if i == 13:
        add("amb", a, crowd(sc.P("Charlie Munger died") + 0.5, 0.9), 1.0)
    if i == 14:
        add("amb", a, crickets(sc.P("He wrote his shareholder") + 0.5, 0.8), 1.0)
        add("sfx", a + sc.P("He wrote his shareholder") - 0.4, page(0.8), 1.0)
        add("sfx", a + sc.P("Dexter Shoe") + 1.0, boom(0.25), 1.0)
    if i == 15:
        for ph in ["Lose money", "Lose a shred", "and I will be ruthless"]:
            t0 = sc.P(ph)
            for j in range(14):
                add("sfx", a + t0 + j / 18.0, typewriter_key(0.4), 1.0, -0.2)
        add("sfx", a + sc.P("That's the reputation") - 0.4, page(0.8), 1.0)
    if i == 16:
        add("sfx", a + sc.P("In his last Thanksgiving") - 0.4, page(0.8), 1.0)
    if i == 17:
        for ph in [p[3] for p in R.S.Calendar.PAGES]:
            add("sfx", a + sc.P(ph) - 0.45, page(0.9, 0.45), 1.0, 0.3)
    if i == 19:
        add("sfx", a + 0.2, room(it["dur"], 0.8), 1.0)
    if i == 9:
        add("sfx", a + sc.P("he wrote an op-ed") - 0.5, page(0.9), 1.0)

# ------------------------------------------------------------------ narration
for ch, a, b, it in secs:
    if it["kind"] == "cold" or (it["kind"] == "seg" and it.get("real")):
        p = os.path.join(R.VO, "cold.wav" if it["kind"] == "cold" else "s%02d.wav" % it["idx"])
        with wave.open(p) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            assert w.getframerate() == SR
        i0 = int((a + it["lead"]) * SR)
        b_ = min(len(x), N - i0)
        VOX[i0:i0 + b_] += x[:b_]

# ------------------------------------------------------------------ mix
chains = {
    "piano": Pedalboard([HighpassFilter(60), Reverb(room_size=0.75, damping=0.55, wet_level=0.33, dry_level=0.8), Compressor(-20, 2)]),
    "strings": Pedalboard([HighpassFilter(50), Chorus(rate_hz=0.3, depth=0.2, mix=0.4), Reverb(room_size=0.85, damping=0.5, wet_level=0.35, dry_level=0.75)]),
    "pulse": Pedalboard([HighpassFilter(35), Compressor(-18, 3), Reverb(room_size=0.3, wet_level=0.12)]),
    "sfx": Pedalboard([Reverb(room_size=0.4, wet_level=0.15, dry_level=0.95)]),
    "amb": Pedalboard([HighpassFilter(80), Reverb(room_size=0.7, wet_level=0.3)]),
}
gains = {"piano": 0.55, "strings": 0.45, "pulse": 0.45, "sfx": 0.55, "amb": 0.5}
music = np.zeros((2, N), np.float32)
for k in ("piano", "strings", "pulse"):
    music += chains[k](BUS[k], SR) * gains[k]
fx = chains["sfx"](BUS["sfx"], SR) * gains["sfx"] + chains["amb"](BUS["amb"], SR) * gains["amb"]

# voice chain
vo = Pedalboard([HighpassFilter(70), PeakFilter(200, -2.0, 1.0), PeakFilter(3200, 2.0, 1.0), Compressor(-22, 3, 5, 120), Reverb(room_size=0.12, wet_level=0.04, dry_level=1.0)])(VOX[None], SR)[0]
vpk = np.abs(vo).max() + 1e-9
vo = vo / vpk * 0.7

# sidechain: duck music under narration (smooth envelope)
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
fx = fx / (np.abs(fx).max() + 1e-9) * 0.35
mix = music * duck[None] + fx + np.stack([vo, vo]) * 1.0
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
