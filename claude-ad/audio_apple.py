"""Warm, minimal score for the Apple-style Claude film. Locked to scene starts."""
import math
import sys
import wave
import numpy as np

SR = 44100
DUR = [3.8, 3.4, 6.4, 9.4, 6.6, 6.4, 6.6, 6.4, 6.6]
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


# ---- pads: Cmaj7 / Am7 / Fmaj7 / G6, 3.6 s each
CH = [(48, 55, 59, 64), (45, 55, 60, 64), (41, 57, 60, 64), (43, 59, 62, 64)]
k = 0
t = -0.4
while t < TOTAL:
    lvl = 0.5 + 0.5 * min(1, t / 12)
    add(t, pad(CH[k % 4], 4.6, lvl), 1.0, -0.15)
    add(t, pad([n + 12 for n in CH[k % 4]], 4.6, 0.45 * lvl), 1.0, 0.2)
    k += 1
    t += 3.6
add(0, (np.sin(2 * np.pi * 48.9 * tt(TOTAL)) * 0.07 * np.minimum(1, tt(TOTAL) / 4)).astype(np.float32))

# ---- bell melody (sparse, pentatonic, from the tagline on)
scale = [72, 74, 76, 79, 81, 84, 79, 76]
t = ST[1] + 0.2
step = 0
while t < ST[8] + 3.5:
    dens = 1.2 if t < ST[3] else (0.9 if t < ST[4] else 0.6)
    note = scale[(step * 3 + step // 4) % len(scale)] - (12 if step % 5 == 4 else 0)
    add(t, bell(midi(note), 3.0, 0.20 if t < ST[4] else 0.17), 1.0, math.sin(step) * 0.5)
    t += dens
    step += 1

# ---- title shimmer / hits
add(0.2, shimmer(1.9, 1.0), 1.0)
add(1.9, bell(midi(84), 3.2, 0.5), 1.0)
for i_, s_ in enumerate(ST[1:], 1):
    add(s_ - 0.05, boom(2.4, 0.25 if i_ not in (2, 8) else 0.6), 1.0)
for i_ in (2, 4, 5, 6, 7, 8):
    add(ST[i_] - 1.3, riser(1.3, 0.45), 1.0)
# logo hero
add(ST[2] + 0.2, boom(5.0, 0.7), 1.0)
add(ST[2] + 2.6, riser(1.3, 0.8, 200, 4000), 1.0)
add(ST[2] + 3.7, boom(3.0, 0.9), 1.0)
add(ST[2] + 3.7, bell(midi(96), 3.5, 0.45), 1.0)
for b in range(8):                                         # heartbeat during macro
    add(ST[2] + 3.0 + b * 0.6, kick(0.4), 1.0)

# ---- chat typing foley (scene D)
for k_ in range(int(2.2 / 0.05)):
    add(ST[3] + 1.2 + k_ * 0.05, click(0.35, 2100 + 600 * (k_ % 3)), 1.0, math.sin(k_) * 0.3)
add(ST[3] + 3.8, blip(880, 0.5), 1.0)
add(ST[3] + 3.92, blip(1320, 0.5), 1.0)
for k_ in range(int(4.5 / 0.03)):
    add(ST[3] + 4.7 + k_ * 0.03, click(0.10, 3400), 1.0, 0.3)
# montage
for j in range(3):
    s0 = ST[4] + j * 2.2
    add(s0, boom(1.4, 0.35), 1.0)
    for k_ in range(14):
        add(s0 + 0.15 + k_ * 0.05, click(0.3, 2200 + 500 * (k_ % 3)), 1.0)
    add(s0 + 0.95, blip(990, 0.45), 1.0)
    add(s0 + 0.95, bell(midi(79 + 2 * j), 1.8, 0.35), 1.0)
# rhythm from montage on (100 bpm)
t = ST[4]
while t < ST[8] + 0.2:
    add(t, kick(0.55), 1.0)
    for e in (0.3,):
        add(t + e, click(0.12, 5000), 1.0, 0.4)
    t += 0.6
# artifacts pops
for k_, tm in enumerate((2.1, 2.28, 2.46)):
    add(ST[5] + tm, blip(660 + 220 * k_, 0.5), 1.0)
for k_ in range(40):
    add(ST[5] + 2.6 + k_ * 0.045, blip(420 + k_ * 14, 0.16, 0.06), 1.0)
# code typing
for k_ in range(int(1.2 / 0.04)):
    add(ST[6] + 0.7 + k_ * 0.04, click(0.3, 1900 + 500 * (k_ % 3)), 1.0)
for tm in (2.6, 3.35, 3.75, 4.85):
    for k_ in range(10):
        add(ST[6] + tm + k_ * 0.03, click(0.18, 2400), 1.0)
add(ST[6] + 5.15, blip(1318, 0.55, 0.3), 1.0)
add(ST[6] + 5.15, bell(midi(88), 2.0, 0.4), 1.0)
# finale chord bloom
add(ST[8], pad([48, 55, 60, 64, 67, 72], 8.0, 2.0), 1.0)
add(ST[8] + 0.9, bell(midi(84), 4.0, 0.55), 1.0)
add(ST[8] + 2.1, bell(midi(88), 4.0, 0.45), 1.0)
add(ST[8] + 3.2, bell(midi(91), 4.0, 0.45), 1.0)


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
m = np.tanh(m * 1.5) / np.tanh(1.5)
m = m / np.abs(m).max() * 0.88
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((m * 32767).astype(np.int16).tobytes())
print("audio", TOTAL)
