"""Warm, minimal score for the Apple-style Claude film. Locked to scene starts."""
import math
import sys
import wave
import numpy as np

SR = 44100
DUR = [7, 7, 9, 11, 10, 8, 8]
ST = [sum(DUR[:i]) for i in range(len(DUR))]
TOTAL = sum(DUR)
N = int(SR * TOTAL)
rng = np.random.default_rng(3)
L = np.zeros(N, np.float32)
R = np.zeros(N, np.float32)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def tt(d):
    return np.arange(int(d * SR)) / SR


def add(t0, sig, g=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    if i0 >= N:
        return
    b = min(len(sig), N - i0)
    L[i0:i0 + b] += sig[:b] * g * (1 - max(0, pan))
    R[i0:i0 + b] += sig[:b] * g * (1 + min(0, pan))


def hp(x):
    return np.concatenate([[0], np.diff(x)])


def bell(f, d=2.6, g=1.0):
    t = tt(d)
    s = np.zeros(len(t))
    for h, a, dec in ((1, 1.0, 1.6), (2, .45, 2.4), (3, .2, 3.2), (4.01, .12, 4.5), (5.4, .06, 6)):
        s += np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * dec)
    s *= np.minimum(1, t / 0.004)
    return s * g


def pad(notes, d, g=1.0):
    t = tt(d)
    env = np.minimum(1, t / 1.4) * np.minimum(1, (d - t) / 1.6)
    o = np.zeros(len(t))
    for n in notes:
        f = midi(n)
        for det in (-0.06, 0.0, 0.07):
            ff = f * 2 ** (det / 12)
            for h, a in ((1, 1.0), (2, .4), (3, .15), (4, .06)):
                o += np.sin(2 * np.pi * ff * h * t + rng.random() * 6.28) * a / 3
    return o * env * g * 0.15


def kick(g=1.0):
    t = tt(0.5)
    f = 42 + 90 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 8) * g


def boom(d=3.0, g=1.0):
    t = tt(d)
    f = 34 + 70 * np.exp(-t * 7)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 1.0) + hp(rng.standard_normal(len(t))) * np.exp(-t * 3.5) * 0.18) * g


def riser(d, g=1.0, f0=300, f1=3000):
    t = tt(d)
    p = t / d
    amp = p ** 2.2
    n = hp(rng.standard_normal(len(t))) * amp * 0.35
    f = f0 * (f1 / f0) ** p
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (n + np.sin(ph) * amp * 0.18) * g


def shimmer(d, g=1.0):
    t = tt(d)
    p = t / d
    f = 600 * (6.0 ** p)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.5 * np.sin(ph * 2.01)) * np.sin(np.pi * p) ** 1.5 * g * 0.18


def click(g=1.0, f=2600):
    t = tt(0.016)
    return (hp(rng.standard_normal(len(t))) * 0.5 + np.sin(2 * np.pi * f * t)) * np.exp(-t * 300) * g


def blip(f, g=1.0, d=0.12):
    t = tt(d)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 26) * g



def whoosh(d, g=1.0, f0=400, f1=4000):
    return riser(d, g, f0, f1)
def hit(t, g=1.0):
    add(t, boom(2.4, g), 1.0); add(t, kick(g), 0.9)
def bar(t0, n, step, f=None):
    for i in range(n):
        add(t0 + i * step, click(0.5, 2200 + 300 * (i % 4)), 0.5)
# S1 hook
add(0.2, pad([38, 45], 4.2, 0.5), 0.6)
for i in range(18):
    add(0.5 + i * 0.17, blip(1200 + 90 * i, 0.5, 0.08), 0.35, pan=math.sin(i))
add(0.6, riser(3.4, 0.9, 200, 4500), 0.8)
hit(4.0, 1.3)
add(4.0, shimmer(2.5, 0.7), 0.5)
hit(5.0, 0.8); hit(5.4, 0.8); hit(5.9, 1.0)
add(6.1, whoosh(0.9, 0.9, 800, 6000), 0.7)
# S2 reveal  (7)
add(7.0, pad([45, 52, 57, 64], 7, 0.9), 0.6)
add(7.2, riser(2.6, 1.0, 150, 3500), 0.8)
hit(9.8, 1.5)
for k, n in enumerate([76, 81, 84, 88, 91]):
    add(9.9 + k * 0.28, bell(midi(n), 3.0, 0.7), 0.6, pan=(k - 2) * 0.3)
add(10.6, shimmer(3.0, 1.0), 0.6)
add(12.9, whoosh(1.0, 0.9, 500, 5000), 0.7)
# S3 thinking (14)
add(14.0, pad([50, 57, 62, 65], 9, 0.8), 0.5)
for i in range(30):
    add(14.7 + i * 0.07, click(0.4, 2800), 0.4)
add(17.0, riser(2.2, 0.8, 300, 3500), 0.6)
for i, n in enumerate([74, 77, 81, 86, 89, 93]):
    add(17.5 + i * 0.4, bell(midi(n), 1.8, 0.45), 0.5, pan=math.sin(i * 2))
hit(20.0, 0.9); hit(21.4, 0.9)
add(22.3, whoosh(0.8, 0.8, 600, 5000), 0.7)
# S4 create (23)
add(23.0, pad([45, 52, 57, 60], 11, 0.8), 0.5)
for i in range(11):
    t = 23.5 + i * 0.5 * 1.0
    add(t, kick(0.7), 0.7)
    add(t + 0.25, click(0.6, 3400), 0.5)
for t in (25.0, 27.5, 30.0, 32.0):
    add(t, blip(900, 0.8, 0.2), 0.5); add(t - 0.3, whoosh(0.5, 0.7, 500, 4000), 0.5)
hit(28.0, 0.7); hit(32.5, 0.8)
add(32.4, riser(1.6, 0.9, 300, 4500), 0.7)
# S5 build (34): driving 125bpm
q = 60 / 125
for i in range(int(10 / q)):
    t = 34 + i * q
    add(t, kick(1.0), 0.9)
    add(t + q / 2, click(0.5, 5200), 0.35)
    if i % 2 == 1: add(t, click(1.0, 1800), 0.5)
add(34.0, pad([38, 45, 50, 53], 10, 1.0), 0.6)
hit(34.4, 1.2); hit(35.5, 1.1)
add(36.0, riser(4.0, 1.1, 200, 6000), 0.7)
for i in range(40):
    add(36 + i * 0.1, click(0.3, 3000 + 100 * (i % 8)), 0.3)
hit(40.2, 1.4)
add(41.5, shimmer(2.0, 0.8), 0.5)
add(43.0, whoosh(1.0, 1.0, 400, 7000), 0.8)
# S6 payoff (44): climax
add(44.0, pad([45, 52, 57, 64, 69], 8, 1.3), 0.7)
q = 60 / 125
for i in range(int(7.6 / q)):
    t = 44 + i * q
    add(t, kick(1.1), 0.95); add(t + q / 2, click(0.7, 4800), 0.4)
add(44.0, riser(5.0, 1.3, 200, 7000), 0.9)
hit(44.5, 1.5); hit(46.0, 1.2); hit(47.5, 1.2)
for k, n in enumerate([81, 84, 88, 93, 96, 93, 88, 84]):
    add(46.5 + k * 0.45, bell(midi(n), 2.2, 0.7), 0.6, pan=math.sin(k))
add(49.0, riser(2.6, 1.4, 300, 9000), 1.0)
hit(51.6, 1.8)
# silence cut then S7
m0 = int(51.75 * SR); m1 = int(52.5 * SR)
for X in (L, R):
    X[m0:m1] *= np.linspace(0.12, 0.0, m1 - m0) ** 1
# S7 final: audio signature (rising 4-note motif + warm chord)
for k, n in enumerate([72, 76, 79, 84]):
    add(53.0 + k * 0.2, bell(midi(n), 4.0, 0.9), 0.8, pan=0)
add(53.8, pad([48, 55, 60, 64, 67], 6, 1.0), 0.6)
add(53.8, bell(midi(96), 5.0, 0.8), 0.6)
add(55.2, shimmer(4, 0.9), 0.4)



def reverb(x, rt=2.6, mix=0.35):
    n = int(rt * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (6.9 / rt))
    nfft = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    y = y / (np.abs(y).max() + 1e-9) * np.abs(x).max() * 0.9
    return x * (1 - mix) + y * mix


L2, R2 = reverb(L, 2.8, 0.38), reverb(R, 3.1, 0.38)
m = np.stack([L2, R2], -1)
tg = np.arange(N) / SR
m *= (np.minimum(1, tg / 0.6) * np.minimum(1, np.maximum(0, TOTAL - tg) / 1.6))[:, None]
m = np.tanh(m * 1.3) / np.tanh(1.5)
m = m / np.abs(m).max() * 0.88
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((m * 32767).astype(np.int16).tobytes())
print("audio", TOTAL)
