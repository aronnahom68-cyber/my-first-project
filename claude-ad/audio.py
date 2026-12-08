"""Synthesised cinematic score + sound design, locked to the picture (100 BPM, bar = 2.4 s)."""
import math
import wave
import sys
import numpy as np

SR = 44100
TOTAL = 45.6
BEAT = 0.6
N = int(SR * TOTAL)
rng = np.random.default_rng(11)
L = np.zeros(N, np.float32)
R = np.zeros(N, np.float32)
SCENE_T = [0, 4.8, 12.0, 19.2, 26.4, 33.6, 38.4]


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def add(buf, t0, sig, gain=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 >= N or i0 + len(sig) <= 0:
        return
    a, b = max(0, -i0), min(len(sig), N - i0)
    g = gain
    L[i0 + a:i0 + b] += sig[a:b] * g * (1 - max(0, pan))
    R[i0 + a:i0 + b] += sig[a:b] * g * (1 + min(0, pan))


def tt(d):
    return np.arange(int(d * SR)) / SR


def hp(x):
    return np.concatenate([[0], np.diff(x)]).astype(np.float32)


def kick(gain=1.0):
    t = tt(0.45)
    f = 46 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 7.5) + 0.25 * np.sin(2 * ph) * np.exp(-t * 25)) * gain


def hat(gain=1.0, d=0.07):
    t = tt(d)
    return hp(hp(rng.standard_normal(len(t)))) * np.exp(-t * 60) * gain * 0.45


def boom(d=3.2, gain=1.0):
    t = tt(d)
    f = 36 + 120 * np.exp(-t * 9)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 1.1)
    c = hp(rng.standard_normal(len(t))) * np.exp(-t * 2.6) * 0.5
    return (s + c) * gain


def riser(d, gain=1.0, f0=180, f1=2600):
    t = tt(d)
    p = (t / d)
    amp = p ** 2.4
    n = hp(rng.standard_normal(len(t))) * amp * 0.55
    f = f0 * (f1 / f0) ** p
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.5 * np.sin(ph * 1.5 + 1)) * amp * 0.35
    return (n + s) * gain


def pluck(f, d=0.5, gain=1.0):
    t = tt(d)
    s = np.zeros(len(t))
    for h in range(1, 9):
        s += np.sin(2 * np.pi * f * h * t + h) / h * np.exp(-t * (5 + h * 4))
    return s * gain


def pad(notes, d, gain=1.0):
    t = tt(d)
    env = np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 1.2)
    out = np.zeros(len(t))
    for n in notes:
        f = midi(n)
        for det in (-0.07, 0.0, 0.08):
            ff = f * 2 ** (det / 12)
            for h, a in ((1, 1.0), (2, .5), (3, .28), (4, .15), (5, .08)):
                out += np.sin(2 * np.pi * ff * h * t + rng.random() * 6.28) * a / 3
    return out * env * gain * 0.16


def click(gain=1.0, f=2400):
    t = tt(0.018)
    return (hp(rng.standard_normal(len(t))) * 0.6 + np.sin(2 * np.pi * f * t)) * np.exp(-t * 260) * gain


def blip(f, gain=1.0):
    t = tt(0.09)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 38) * gain


# chord progression per bar (Am F C G), MIDI
CH = [(57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62)]
BASS = [33, 29, 36, 31]

# ---- pad bed + bass + sub drone ----
nbars = int(TOTAL / 2.4) + 1
for b in range(nbars):
    t0 = b * 2.4
    lvl = 0.35 + 0.65 * min(1, t0 / 14)
    add(None, t0 - 0.2, pad(CH[b % 4], 3.0, 1.0 * lvl), 1.0, -0.2)
    add(None, t0 - 0.2, pad([n + 12 for n in CH[b % 4]], 3.0, 0.5 * lvl), 1.0, 0.25)
    t = tt(2.6)
    bs = np.sin(2 * np.pi * midi(BASS[b % 4]) * t) * np.minimum(1, t / 0.2) * np.minimum(1, (2.6 - t) / 0.5)
    add(None, t0, bs, 0.28 * (0.5 + 0.5 * min(1, t0 / 12)), 0)
sub = np.sin(2 * np.pi * 55 * tt(TOTAL)) * 0.1
sub *= np.minimum(1, tt(TOTAL) / 3)
add(None, 0, sub.astype(np.float32), 1.0)

# ---- arp (from scene 2) with pattern across chord tones ----
pat = [0, 1, 2, 1, 0, 2, 1, 2]
t = 12.0
step = 0
while t < 44.6:
    bar = int(t / 2.4)
    chord = CH[bar % 4]
    note = chord[pat[step % 8] % 3] + 12 * (1 + (step % 16 > 7))
    lv = 0.55 if t < 19.2 else 0.8
    if 38.4 > t or t > 38.4:
        add(None, t, pluck(midi(note), 0.6, 1.0), 0.17 * lv, math.sin(step) * 0.4)
    t += BEAT / 2
    step += 1

# ---- drums ----
for s in range(int(TOTAL / BEAT)):
    t = s * BEAT
    if 12.0 <= t < 19.2 and s % 2 == 0:
        add(None, t, kick(), 0.55)
    if 19.2 <= t < 38.4 or t >= 38.4:
        if t < 36.0 or t >= 38.4:
            add(None, t, kick(), 0.85)
    if t >= 19.2 and (t < 36.0 or t >= 38.4):
        add(None, t + BEAT / 2, hat(1.0), 0.8)
        add(None, t + BEAT / 4, hat(0.5, 0.04), 0.4)
        if s % 2 == 1:
            add(None, t, hat(1.8, 0.16), 0.7)       # snare-ish noise on 2 & 4
# half-time drums for the final scene resolve
# ---- impacts & risers aligned to cuts ----
add(None, 3.6, boom(3.0), 0.85)
add(None, 1.2, riser(2.4, 0.5), 1.0)
for st in SCENE_T[1:]:
    add(None, st, boom(2.6), 0.7 if st < 38.4 else 1.0)
    add(None, st - 1.4, riser(1.4, 0.8), 0.7)
add(None, 36.0, riser(2.4, 1.0, 120, 3800), 1.0)
add(None, 38.4 - 0.05, boom(5.0), 0.9)

# ---- UI foley ----
for k in range(int(1.4 / 0.045)):               # typing prompt in scene 2
    add(None, 4.8 + 1.3 + k * 0.045, click(0.35, 2000 + 700 * (k % 3)), 0.5, 0.0)
add(None, 4.8 + 2.9, blip(880, 1.0), 0.45)
add(None, 4.8 + 2.9 + 0.12, blip(1320, 1.0), 0.4)
for k in range(int(5.5 / 0.07)):                # code typing in scene 3
    add(None, 12.0 + 0.6 + k * 0.07 * (1 + 0.3 * math.sin(k)), click(0.3, 1700 + 500 * (k % 4)), 0.35, -0.3 + 0.6 * (k % 3) / 2)
for k in range(32):                             # counter ticks in scene 5
    add(None, 33.6 + 0.15 + k * 0.066, blip(500 + k * 28, 1.0), 0.25)
for k in range(40):                             # data counter in scene 4
    add(None, 26.4 - 7.2 + 7.2 + 0.6 + k * 0.07, blip(380 + k * 12, 1.0), 0.0)

# ---- master: reverb send, mix, limiter ----
def reverb(x, rt=2.4, mix=0.3):
    n = int(rt * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (6.9 / rt))
    ir = ir.astype(np.float32)
    nfft = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    y = y / (np.abs(y).max() + 1e-9) * np.abs(x).max() * 0.9
    return x * (1 - mix) + y * mix + x * 0.0


# simple feedback echo for arp wideness
def echo(x, d=0.45, fb=0.35, mix=0.35):
    out = x.copy()
    k = int(d * SR)
    for i in range(1, 5):
        out[i * k:] += x[:-i * k] * (fb ** i) * mix
    return out


L2 = reverb(echo(L), 2.6, 0.32)
R2 = reverb(echo(R, 0.52), 2.8, 0.32)
mix = np.stack([L2, R2], -1)
# gentle build in the first seconds / fade out at end
tg = np.arange(N) / SR
g = np.minimum(1, tg / 1.0) * np.minimum(1, np.maximum(0, (TOTAL - tg)) / 0.7)
mix = mix * g[:, None]
mix = np.tanh(mix * 1.6) / np.tanh(1.6)
mix = mix / np.abs(mix).max() * 0.89
pcm = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("audio ok", len(pcm) / SR)
