"""Score v2 for the master commercial: open-source DSP (numpy/scipy/Spotify Pedalboard).
Separate buses, sidechain pump, sub bass, supersaw pads, drums, FM bells, mastering chain."""
import sys, math, wave
import numpy as np
from scipy import signal as sg
from pedalboard import (Pedalboard, Reverb, Compressor, Limiter, HighpassFilter, LowpassFilter,
                        LowShelfFilter, HighShelfFilter, Delay, Gain, PeakFilter)

SR = 44100
TOTAL = 60.0
N = int(SR * TOTAL)
rng = np.random.default_rng(7)
BUS = {k: np.zeros((2, N), np.float32) for k in ("drums", "bass", "pad", "lead", "fx", "bell")}
midi = lambda n: 440.0 * 2 ** ((n - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR


def add(bus, t0, x, g=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 < 0: x = x[-i0:]; i0 = 0
    if i0 >= N: return
    b = min(len(x), N - i0)
    BUS[bus][0, i0:i0 + b] += x[:b] * g * (1 - max(0, pan))
    BUS[bus][1, i0:i0 + b] += x[:b] * g * (1 + min(0, pan))


def lp(x, fc, o=2):
    return sg.sosfilt(sg.butter(o, min(fc, 20000) / (SR / 2), "low", output="sos"), x)


def hpf(x, fc, o=2):
    return sg.sosfilt(sg.butter(o, fc / (SR / 2), "high", output="sos"), x)


def bp(x, f0, f1, o=2):
    return sg.sosfilt(sg.butter(o, [f0 / (SR / 2), min(f1, 20000) / (SR / 2)], "band", output="sos"), x)


def saw(f, d, ph=0.0):
    t = tt(d)
    return 2 * ((f * t + ph) % 1.0) - 1


def env(d, a=0.01, r=0.2, curve=3.0):
    t = tt(d)
    e = np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, np.maximum(0, d - t) / max(r, 1e-4)) ** 1.0
    return e


def supersaw(f, d, det=0.012, n=5):
    x = 0
    for k in range(n):
        x = x + saw(f * (1 + det * (k - n // 2) / (n // 2)), d, rng.random())
    return x / n


def pad_note(n, d, bright=2400, g=1.0):
    x = supersaw(midi(n), d, 0.014) + 0.5 * supersaw(midi(n) * 2, d, 0.01, 3)
    t = tt(d)
    sweep = lp(x, bright)
    return sweep * env(d, 1.2, 1.6) * g * 0.25


def kick_s(g=1.0):
    t = tt(0.55)
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 7) * 1.1
    x += 0.35 * rng.standard_normal(len(t)) * np.exp(-t * 90)
    return np.tanh(x * 1.6) * g


def clap(g=1.0):
    t = tt(0.4)
    n = bp(rng.standard_normal(len(t)), 900, 3800)
    e = sum(np.exp(-np.maximum(t - o, 0) * 60) * (t >= o) for o in (0, 0.011, 0.022)) * 0.5 + np.exp(-t * 14) * 0.3 * (t >= 0.03)
    return n * e * g * 1.4


def hat(g=1.0, open_=False):
    d = 0.25 if open_ else 0.06
    t = tt(d)
    return hpf(rng.standard_normal(len(t)), 7000) * np.exp(-t * (18 if open_ else 70)) * g


def sub(n, d, g=1.0):
    t = tt(d)
    x = np.sin(2 * np.pi * midi(n) * t) + 0.25 * np.sin(4 * np.pi * midi(n) * t)
    return np.tanh(x * 1.2) * env(d, 0.015, 0.08) * g * 0.8


def pluck(n, d=0.35, g=1.0, bright=5000):
    x = supersaw(midi(n), d, 0.006, 3)
    t = tt(d)
    y = lp(x, bright) * np.exp(-t * 11)
    return y * g * 0.5


def bell_fm(n, d=3.5, g=1.0):
    t = tt(d)
    f = midi(n)
    idx = 2.4 * np.exp(-t * 2.2)
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 3.5 * t))
    x += 0.35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3)
    return x * np.exp(-t * 1.3) * np.minimum(1, t / 0.003) * g * 0.5


def noise_riser(d, f0=300, f1=9000, g=1.0):
    t = tt(d)
    x = rng.standard_normal(len(t))
    out = np.zeros_like(x)
    blocks = 40
    L = len(t) // blocks
    for b in range(blocks):
        fc = f0 * (f1 / f0) ** ((b / blocks) ** 1.5)
        seg = x[b * L:(b + 1) * L if b < blocks - 1 else None]
        out[b * L:b * L + len(seg)] = bp(seg, fc * 0.6, fc * 1.4, 1)
    return out * (t / d) ** 2.2 * g * 2.0


def tone_riser(d, n0, n1, g=1.0):
    t = tt(d)
    f = midi(n0) * (midi(n1) / midi(n0)) ** (t / d) ** 1.4
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sign(np.sin(ph * 1.003))) / 1.8
    return lp(x, 7000) * (t / d) ** 2 * g * 0.6


def reverse_swell(d, g=1.0):
    t = tt(d)
    x = hpf(rng.standard_normal(len(t)), 3000) * (t / d) ** 3
    return x * g * 0.8


def impact(g=1.0):
    d = 3.2
    t = tt(d)
    f = 34 + 90 * np.exp(-t * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 1.4)
    n = lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 3.2) * 0.5
    return np.tanh((x + n) * 1.5) * g


def whoosh(d, g=1.0, f0=300, f1=6000, up=True):
    r = noise_riser(d, f0, f1, g)
    t = tt(d)
    return (r if up else r[::-1]) * np.sin(np.pi * np.minimum(1, t / d)) ** 0.5


def blip(f, d=0.1, g=1.0):
    t = tt(d)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 40) * g * 0.5


def click(g=1.0, f=3000):
    t = tt(0.03)
    return hpf(rng.standard_normal(len(t)), f * 0.5) * np.exp(-t * 220) * g


kick_times = []


def K(t, g=1.0):
    kick_times.append(t)
    add("drums", t, kick_s(g), 0.9)


def HIT(t, g=1.0):
    add("fx", t, impact(g), 1.0)
    K(t, 1.0)
    add("fx", t - 0.9, reverse_swell(0.9, 0.6), 0.5)


BPM = 125
Q = 60 / BPM
BAR = 4 * Q
CH = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]  # Am F C G


def chords(t0, t1, bright=2600, g=1.0, bass_g=1.0, bass=True, pump=True):
    t = t0; i = 0
    while t < t1 - 0.01:
        root, notes = CH[i % 4]
        d = min(BAR, t1 - t) + 0.4
        for k, n in enumerate(notes):
            add("pad", t, pad_note(n, d, bright, g), 1.0, pan=(k - 1.5) * 0.35)
        if bass:
            for s in range(8):
                add("bass", t + s * Q / 2, sub(root - 12 if s % 4 != 3 else root, Q / 2 * 0.9, bass_g), 1.0)
        t += BAR; i += 1


def arp(t0, t1, g=0.8, step=Q / 4, oct_=12):
    t = t0; i = 0
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    while t < t1 - 0.01:
        bi = int((t - t0) // BAR) % 4
        notes = CH[bi][1]
        add("lead", t, pluck(notes[pat[i % 8] % 4] + oct_, 0.3, g), 1.0, pan=math.sin(i * 0.7) * 0.5)
        t += step; i += 1


def drums(t0, t1, hats=True, clap_=True, full=True):
    t = t0
    while t < t1 - 0.01:
        for b in range(4):
            tb = t + b * Q
            if tb >= t1: break
            K(tb, 1.0)
            if clap_ and b in (1, 3): add("drums", tb, clap(0.8), 0.7)
            if hats:
                add("drums", tb + Q / 2, hat(0.6, True), 0.5)
                if full:
                    add("drums", tb + Q / 4, hat(0.35), 0.4); add("drums", tb + 3 * Q / 4, hat(0.35), 0.4)
        t += BAR


# ============ timeline ============
# S1 hook 0-7
add("pad", 0.0, sub(33, 4.2, 1.0) * np.linspace(0.1, 1, int(4.2 * SR)), 1.0)
for i in range(22):
    add("lead", 0.4 + i * 0.15 * (1 - i / 60), blip(900 * 1.06 ** i, 0.09, 0.5), 1.0, pan=math.sin(i * 1.3) * 0.7)
add("fx", 0.5, noise_riser(3.5, 200, 8000, 0.9), 1.0)
add("fx", 0.5, tone_riser(3.5, 45, 81, 0.9), 0.8)
HIT(4.0, 1.4)
add("bell", 4.05, bell_fm(81, 3.0, 0.8), 0.8)
for t in (5.0, 5.4, 5.9):
    add("fx", t, impact(0.7), 0.8); K(t, 0.9)
add("fx", 6.0, whoosh(1.0, 0.9, 500, 7000), 0.9)
# S2 reveal 7-14
chords(7, 14, 2000, 0.9, 0.9)
add("fx", 7.0, noise_riser(2.8, 200, 7000, 0.8), 0.9)
add("fx", 7.0, tone_riser(2.8, 52, 88, 0.8), 0.8)
HIT(9.8, 1.6)
for k, n in enumerate([76, 81, 84, 88, 91, 93]):
    add("bell", 9.9 + k * 0.26, bell_fm(n, 3.5, 0.85), 0.9, pan=(k - 2.5) * 0.28)
add("fx", 12.9, whoosh(1.1, 0.9, 400, 6000), 0.9)
# S3 thinking 14-23
chords(14, 23, 3000, 0.8, 0.7)
arp(15.0, 23, 0.7, Q / 2)
for i in range(26):
    add("lead", 14.7 + i * 0.075, click(0.5, 3200), 0.5)
add("fx", 17.0, noise_riser(2.5, 400, 8000, 0.7), 0.9)
for i, n in enumerate([81, 84, 88, 93, 96, 100]):
    add("bell", 17.6 + i * 0.4, bell_fm(n, 2.4, 0.6), 0.8, pan=math.sin(i * 2) * 0.6)
for t in (20.0, 21.4):
    HIT(t, 1.0)
drums(20.5, 22.2, True, False, False)
add("fx", 22.3, whoosh(0.8, 0.9, 500, 7000), 0.9)
# S4 create 23-34
chords(23, 34, 3600, 1.0, 1.0)
drums(23.0, 34.0, True, False, False)
arp(23.0, 34.0, 0.8, Q / 4)
for t in (25.0, 27.5, 30.0, 32.0):
    add("fx", t - 0.5, whoosh(0.5, 0.8, 600, 5000), 0.8); add("lead", t, blip(1400, 0.2, 0.7), 0.8)
HIT(28.0, 0.8); HIT(32.5, 0.9)
add("fx", 31.5, noise_riser(2.5, 300, 9000, 0.9), 1.0)
# S5 build 34-44
chords(34, 44, 5000, 1.1, 1.2)
drums(34.0, 44.0, True, True, True)
arp(34.0, 44.0, 0.9, Q / 4)
HIT(34.4, 1.2); HIT(35.5, 1.1)
add("fx", 36.0, noise_riser(4.0, 300, 10000, 1.0), 1.0)
add("fx", 36.0, tone_riser(4.0, 52, 91, 0.8), 0.8)
HIT(40.2, 1.5)
add("bell", 40.3, bell_fm(88, 3.0, 0.8), 0.8)
add("fx", 43.0, whoosh(1.0, 1.0, 400, 8000), 0.9)
# S6 payoff 44-51.6
chords(44, 51.6, 6500, 1.4, 1.3)
drums(44.0, 51.5, True, True, True)
arp(44.0, 51.5, 1.0, Q / 4, 12)
arp(44.0, 51.5, 0.5, Q / 2, 24)
HIT(44.5, 1.5); HIT(46.0, 1.2); HIT(47.5, 1.3)
for k, n in enumerate([81, 84, 88, 93, 96, 93, 88, 84]):
    add("bell", 46.5 + k * 0.45, bell_fm(n, 2.6, 0.9), 0.8, pan=math.sin(k) * 0.6)
add("fx", 44.0, noise_riser(5.0, 200, 10000, 1.2), 1.0)
add("fx", 49.0, noise_riser(2.6, 500, 12000, 1.3), 1.0)
add("fx", 49.0, tone_riser(2.6, 64, 100, 1.0), 0.9)
HIT(51.5, 2.0)
# S7 final signature 52-60
for k, n in enumerate([72, 76, 79, 84]):
    add("bell", 53.0 + k * 0.2, bell_fm(n, 5.0, 1.0), 1.0)
add("bell", 53.9, bell_fm(96, 6.0, 0.9), 0.8)
for k, n in enumerate([48, 55, 60, 64, 67]):
    add("pad", 53.8, pad_note(n, 6.2, 2200, 1.1), 1.0, pan=(k - 2) * 0.3)
add("bass", 53.8, sub(36, 5.0, 1.0), 1.0)
add("fx", 55.5, noise_riser(2.5, 2000, 12000, 0.2) * 0.3, 0.5)

# ============ mix ============
# sidechain pump from kicks
sc = np.ones(N, np.float32)
for t in kick_times:
    i = int(t * SR)
    L = int(0.28 * SR)
    seg = 1 - 0.65 * np.exp(-np.arange(min(L, N - i)) / (0.07 * SR))
    sc[i:i + len(seg)] = np.minimum(sc[i:i + len(seg)], seg)
# silence hole before final reveal (51.75-52.9) except decays: hard dip
dip = np.ones(N, np.float32)
a, b = int(51.8 * SR), int(52.8 * SR)
dip[a:b] = np.linspace(0.05, 0.0, b - a)
dip[b:b + int(0.3 * SR)] = 0
for k in BUS:
    pass
for k in ("pad", "bass"):
    BUS[k] *= sc
for k in ("pad", "bass", "drums", "lead", "fx", "bell"):
    pass


def proc(x, chain): return chain(x, SR)


chains = {
    "drums": Pedalboard([HighpassFilter(30), Compressor(-14, 3), Reverb(room_size=0.15, wet_level=0.08)]),
    "bass": Pedalboard([HighpassFilter(28), LowpassFilter(400), Compressor(-16, 3)]),
    "pad": Pedalboard([HighpassFilter(120), Reverb(room_size=0.8, damping=0.5, wet_level=0.35), Delay(0.36, 0.25, 0.15)]),
    "lead": Pedalboard([HighpassFilter(250), Delay(Q * 0.75, 0.3, 0.22), Reverb(room_size=0.5, wet_level=0.22)]),
    "fx": Pedalboard([Reverb(room_size=0.9, damping=0.4, wet_level=0.3)]),
    "bell": Pedalboard([Reverb(room_size=0.85, damping=0.35, wet_level=0.4), Delay(Q * 0.75, 0.3, 0.2)]),
}
gains = {"drums": 1.0, "bass": 1.15, "pad": 0.85, "lead": 0.6, "fx": 0.85, "bell": 0.7}
mix = np.zeros((2, N), np.float32)
for k, x in BUS.items():
    mix += chains[k](x, SR) * gains[k]
mix *= dip
master = Pedalboard([HighpassFilter(25), LowShelfFilter(90, 1.5), PeakFilter(3500, 1.0, 0.8), HighShelfFilter(9000, 1.0),
                     Compressor(-12, 2.5, 20, 200), Limiter(-1.0)])
mix = master(mix, SR)
tg = np.arange(N) / SR
mix *= np.minimum(1, tg / 0.3) * np.minimum(1, np.maximum(0, TOTAL - tg) / 1.5)
mix = mix / np.abs(mix).max() * 0.89
pcm = (mix.T * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("audio ok", TOTAL, "peak", float(np.abs(mix).max()))
