"""HOLLOWLIGHT sound design - fully synthesised (numpy only), synced to events.json which is derived from the animation itself.
Layers: rain/wind bed, Beacon hum, score (intro pad -> memory music box -> fight pulse -> riser -> silence -> aftermath piano -> title),
impacts, whooshes, footsteps, thunder, water-tank burst, Core shatter + city power-down. Output: soundtrack.wav (44.1k stereo)."""
import json, wave, sys, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
E = json.load(open(os.path.join(HERE, 'events.json')))
DUR = E['duration'] + 1.0
N = int(DUR * SR)
rng = np.random.default_rng(12)
dry = np.zeros((2, N)); wet = np.zeros((2, N))


def tt(n): return np.arange(n) / SR
def noise(n): return rng.standard_normal(n)


def fft_filter(x, lo=None, hi=None, slope=0.15):
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); g = np.ones_like(f)
    if lo: g *= 1 / (1 + np.exp(-(f - lo) / (lo * slope + 1)))      # high-pass
    if hi: g *= 1 / (1 + np.exp((f - hi) / (hi * slope + 1)))       # low-pass
    return np.fft.irfft(X * g, n)


def add(sig, t, gain=1.0, pan=0.0, bus=dry, wetsend=0.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0: return
    a = max(0, -i); i = max(0, i); n = min(len(sig) - a, N - i); s = sig[a:a + n] * gain
    bus[0, i:i + n] += s * (1 - max(0.0, pan)); bus[1, i:i + n] += s * (1 + min(0.0, pan))
    if wetsend: wet[0, i:i + n] += s * wetsend; wet[1, i:i + n] += s * wetsend


def env_ad(n, a, d, curve=3.0):
    t = tt(n); e = np.minimum(t / max(a, 1e-4), 1) * np.exp(-t / d * curve * 0.5); return e


def interp(keys, t):
    ts = [k[0] for k in keys]; vs = [k[1] for k in keys]; return np.interp(t, ts, vs)


# ---------------------------------------------------------------- beds
T = tt(N)
rain_env = interp(E['rain'], T)
r = noise(N); r1 = fft_filter(r, lo=1800, hi=9500); r2 = fft_filter(noise(N), lo=150, hi=700)
rain = (r1 * 0.075 + r2 * 0.035) * (0.25 + 0.9 * rain_env)
dry[0] += rain; dry[1] += np.roll(rain, 313)
wind = fft_filter(noise(N), lo=60, hi=420) * (0.07 + 0.05 * np.sin(T * 0.37) ** 2) * (0.6 + 0.4 * np.sin(T * 0.11 + 1))
dry[0] += wind; dry[1] += np.roll(wind, 701)

# Beacon hum (alive until the Core shatters)
beacon = interp([(k[0], k[1]) for k in E['beacon']], T)
hum = (np.sin(2 * np.pi * 55 * T) + 0.5 * np.sin(2 * np.pi * 110.4 * T) + 0.25 * np.sin(2 * np.pi * 165.2 * T + 1)) * 0.5
hum *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * T)) * beacon * 0.07
dry[0] += hum; dry[1] += hum


# ---------------------------------------------------------------- one-shots
def boom(p=1.0, f0=130, f1=38, dec=0.55):
    n = int(SR * (dec + 0.3)); t = tt(n); f = f1 + (f0 - f1) * np.exp(-t * 14); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / dec * 3.2) * p


def crack(p=1.0, dec=0.12):
    n = int(SR * dec * 3); t = tt(n); x = fft_filter(noise(n), lo=900, hi=7000); return x * np.exp(-t / dec * 2.4) * p


def whoosh(v=1.0, dur=0.28, up=True):
    n = int(SR * dur); x = noise(n); t = tt(n) / dur
    out = np.zeros(n)
    # sweep via mix of 3 band-passed copies
    for fc, w in ((700, 1), (1800, 0.8), (4200, 0.5)):
        b = fft_filter(x, lo=fc * 0.5, hi=fc * 1.6); out += b * w * np.sin(np.pi * t) ** (2 if up else 1.2) * (0.5 + 0.9 * (t if up else 1 - t))
    return out * v


def step(p=0.5, wetf=False):
    n = int(SR * 0.09); t = tt(n); x = fft_filter(noise(n), lo=120, hi=1300) * np.exp(-t / 0.02)
    if wetf: x = x + fft_filter(noise(n), lo=1500, hi=6000) * np.exp(-t / 0.035) * 0.7
    return x * p


def thunder(dur=4.5, p=1.0):
    n = int(SR * dur); t = tt(n); x = fft_filter(noise(n), hi=140 + 120 * np.exp(-t.mean())) * (np.exp(-t / 1.4) * (0.6 + 0.4 * np.sin(t * 9) ** 2))
    k = fft_filter(noise(n), lo=500, hi=4000) * np.exp(-t / 0.06) * 0.7
    return (x * 3.4 + k) * p


def pluck(f, dur=1.2, bright=0.6, vib=0.0):
    n = int(SR * dur); t = tt(n); y = np.zeros(n)
    for h, a in ((1, 1), (2, 0.5 * bright), (3, 0.28 * bright), (4, 0.14 * bright), (6, 0.06 * bright)):
        y += a * np.sin(2 * np.pi * f * h * t * (1 + 0.0005 * h)) * np.exp(-t / (dur * 0.28 / (1 + 0.5 * (h - 1))))
    return y * np.minimum(t / 0.004, 1)


def pad(f, dur, att=1.2, lp=900):
    n = int(SR * dur); t = tt(n); y = np.zeros(n)
    for det in (-0.07, 0, 0.09):
        y += np.sign(np.sin(2 * np.pi * f * (1 + det * 0.01) * t + det)) * 0.12 + np.sin(2 * np.pi * f * (1 + det * 0.01) * t) * 0.2
    y = fft_filter(y, hi=lp) * np.minimum(t / att, 1) * np.minimum((dur - t) / att, 1)
    return y


def kick(p=1.0):
    n = int(SR * 0.3); t = tt(n); f = 45 + 110 * np.exp(-t * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t / 0.11) + 0.3 * crack(0.5, 0.01)[:n] if False else np.sin(ph) * np.exp(-t / 0.11)) * p


def hat(p=0.4, open_=False):
    n = int(SR * (0.16 if open_ else 0.05)); t = tt(n); return fft_filter(noise(n), lo=7000) * np.exp(-t / (0.06 if open_ else 0.012)) * p


def snare(p=0.8):
    n = int(SR * 0.22); t = tt(n); return (fft_filter(noise(n), lo=1200, hi=8000) * np.exp(-t / 0.06) * 0.9 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.6) * p


def bass(f, dur=0.3, p=0.5):
    n = int(SR * dur); t = tt(n); y = (2 * ((f * t) % 1) - 1) * 0.6 + np.sin(2 * np.pi * f * t); y = fft_filter(y, hi=700)
    return y * np.minimum(t / 0.004, 1) * np.exp(-t / (dur * 0.9)) * p


def nf(m): return 440 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- SCORE
# Intro 0-10.4: low drone (Am), sparse heartbeat, glints
add(pad(nf(33), 11.5, 2.5, 500), 0.0, 0.6, 0, dry, 0.2); add(pad(nf(40), 11, 3, 600), 1.0, 0.35, 0, dry, 0.3); add(pad(nf(45), 10, 3, 800), 3.0, 0.3, 0, dry, 0.35)
for k, tb in enumerate(np.arange(5.4, 10.3, 0.9)):
    g = 0.35 + 0.05 * k; add(boom(g, 85, 40, 0.28), tb, 1, 0, dry, 0.1); add(boom(g * 0.7, 80, 40, 0.25), tb + 0.22, 1, 0, dry, 0.1)
for tb, m in ((3.4, 81), (7.8, 76), (9.3, 72)): add(pluck(nf(m), 2.5, 0.9), tb, 0.25, 0.2, dry, 0.8)
add(boom(0.9, 70, 28, 1.2), 7.9, 1, 0, dry, 0.3); add(boom(0.9, 70, 28, 1.2), 9.2, 1, 0, dry, 0.3)
add(whoosh(0.4, 1.0, True), 6.9, 1, 0, dry, 0.2)

# Memory 10.5-14.3: music box (C major), vinyl noise, warm pad
vin = fft_filter(noise(int(3.9 * SR)), lo=800, hi=5000) * 0.012 * (rng.random(int(3.9 * SR)) > 0.985)
add(vin + fft_filter(noise(int(3.9 * SR)), lo=3000, hi=7000) * 0.004, 10.4, 1)
notes = [72, 76, 79, 84, 79, 76, 72, 76, 74, 77, 81, 86, 81, 77, 74, 77]
for i, m in enumerate(notes):
    tb = 10.55 + i * 0.235
    if tb < 14.2: add(pluck(nf(m), 1.4, 0.7), tb, 0.2 * (1 - 0.3 * (i % 4 != 0)), 0.15 * (-1) ** i, dry, 0.7)
add(pad(nf(48), 4.0, 0.8, 700), 10.4, 0.35, 0, dry, 0.5); add(pad(nf(55), 4.0, 0.8, 700), 10.4, 0.25, 0, dry, 0.5)

# Fight 14.4-43.9: pulse builds in four stages; 120 bpm, bass root cycle Am - F - G - E
beat = 0.5
roots = [33, 29, 31, 28]       # A1 F1 G1 E1
def fight_bar(t0, level):
    bar = int(round((t0 - 16.0) / (beat * 4))) % 4; r0 = roots[bar]
    for b in range(4):
        tb = t0 + b * beat
        if level >= 1: add(kick(0.75 + 0.1 * (b == 0)), tb, 1, 0)
        if level >= 2 and b in (1, 3): add(snare(0.5), tb, 1, 0, dry, 0.12)
        if level >= 1:
            for h in range(2):
                add(bass(nf(r0 + 12 * (h == 1 and b % 2 == 1)), 0.28, 0.42 * (0.8 + 0.2 * level / 3)), tb + h * beat / 2, 1, 0)
        if level >= 3:
            for s in range(4): add(hat(0.18 + 0.06 * (s % 2 == 0)), tb + s * beat / 4)
        if level >= 2:
            m = [r0 + 36 + x for x in ((0, 3, 7, 12)[b % 4],)][0]
            add(pluck(nf(m), 0.5, 1.0), tb + beat * 0.75, 0.10, 0.25 * (-1) ** b, dry, 0.5)
t0 = 16.0
while t0 < 43.5:
    if 29.0 <= t0 < 30.5: lvl = 0                       # the break after the tank bursts
    elif t0 < 20.0: lvl = 1
    elif t0 < 26.0: lvl = 2
    else: lvl = 3
    if 40.0 <= t0 < 43.5: lvl = 2
    if lvl: fight_bar(t0, lvl)
    t0 += beat * 4
add(pad(nf(45), 3.6, 0.5, 1200), 14.2, 0.4, 0, dry, 0.3); add(pad(nf(48), 4.0, 0.4, 1200), 14.2, 0.3, 0, dry, 0.3)
# riser into the Core clash
rn = int(SR * (T_R := (43.95 - 40.1)))
t_r = tt(rn); rise = fft_filter(noise(rn), lo=500, hi=9000) * (t_r / T_R) ** 2.2 * 0.5
sweep = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (t_r / T_R * 3.0)) / SR) * (t_r / T_R) ** 1.6 * 0.28
add(rise + sweep, 40.1, 1, 0, dry, 0.2)
for k in range(10): add(kick(0.5 + 0.05 * k), 41.7 + k * 0.23 * (1 - k * 0.03), 1)
# title / aftermath
for i, (m, tb) in enumerate(((57, 46.0), (60, 47.5), (64, 49.0), (62, 50.4), (59, 51.6), (57, 52.6))):
    add(pluck(nf(m), 3.5, 0.5), tb, 0.3, 0.2 * (-1) ** i, dry, 0.9)
add(pad(nf(45), 9, 3, 700), 46.0, 0.45, 0, dry, 0.5); add(pad(nf(52), 8, 3, 800), 47.0, 0.35, 0, dry, 0.5)
for m in (57, 61, 64, 69): add(pad(nf(m), 4.6, 1.5, 2500), 53.2, 0.22, 0, dry, 0.6)
add(boom(1.0, 90, 30, 1.6), 53.7, 0.9, 0, dry, 0.3)

# ---------------------------------------------------------------- hits, motion, weather
for e in E['impacts']:
    p = e['p']; x = np.clip(e['x'] / 8, -1, 1) * 0.3
    if e['expl']: continue
    add(boom(0.55 + 0.3 * p, 150, 40, 0.3 + 0.12 * p), e['t'], 1, x, dry, 0.15); add(crack(0.35 + 0.25 * p), e['t'], 1, x, dry, 0.25)
    if p >= 1.6: add(boom(0.7, 70, 26, 0.9), e['t'], 1, x, dry, 0.3)
# whooshes: cluster detections, ignore reaction snaps
last = -9
for w in E['whooshes']:
    if w['t'] - last < 0.16 or w['v'] > 38: continue
    last = w['t']; add(whoosh(min(0.8, 0.18 + w['v'] / 40), 0.2 + 0.12 * min(1, w['v'] / 30)), w['t'] - 0.1, 1, np.random.uniform(-0.3, 0.3), dry, 0.15)
for s in E['steps']:
    wetf = s['t'] > E['tank'] and s['x'] > 0
    add(step(0.16 * min(1, 0.4 + s['p']), wetf), s['t'], 1, np.clip(s['x'] / 9, -0.6, 0.6))
for l in E['lands']: add(boom(0.45 * l['p'], 90, 38, 0.3), l['t'], 1, 0, dry, 0.15)
for lt in E['lightning']:
    add(crack(0.8, 0.05), lt, 1, 0, dry, 0.4); add(thunder(5.5, 0.7 + 0.2 * (lt in (24.7, 41.7))), lt + 0.35 + 0.3 * (hash(lt) % 3) / 3, 1, 0, dry, 0.3)
# water tank burst
tb = E['tank']; nn = int(SR * 2.4); tn = tt(nn)
add(fft_filter(noise(nn), lo=200, hi=6000) * np.exp(-tn / 0.7) * 0.9 + fft_filter(noise(nn), hi=300) * np.exp(-tn / 0.5) * 0.8, tb, 1, 0.3, dry, 0.3)
add(boom(1.0, 100, 30, 1.0), tb, 1, 0.2, dry, 0.3)
for k in range(30): add(fft_filter(noise(int(0.2 * SR)), lo=2500, hi=9000) * np.exp(-tt(int(0.2 * SR)) / 0.03) * 0.25, tb + 0.15 + rng.random() * 1.6, 1, rng.uniform(-0.5, 0.5))
# Core: tear-out crackle, crack, shatter, power-down
add(fft_filter(noise(int(0.8 * SR)), lo=1500, hi=8000) * np.exp(-tt(int(0.8 * SR)) / 0.25) * 0.6, 40.1, 1, -0.3, dry, 0.3)
add(boom(0.9, 80, 30, 0.6), 40.65, 1, 0, dry, 0.2)
sh = E['shatter']; n = int(SR * 4.0); ts = tt(n)
add(boom(1.3, 200, 25, 2.2) + crack(1.3, 0.25)[:n] if False else boom(1.3, 200, 25, 2.2), sh, 1, 0, dry, 0.4)
add(fft_filter(noise(int(1.4 * SR)), lo=300, hi=9000) * np.exp(-tt(int(1.4 * SR)) / 0.35) * 1.0, sh, 1, 0, dry, 0.5)
for k in range(46): add(pluck(rng.uniform(1800, 8500), 0.5, 1.0) * 0.6, sh + 0.02 + rng.random() * 1.4, 0.07, rng.uniform(-0.8, 0.8), dry, 0.8)
pw = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-ts / 0.9) + 28) / SR) * np.exp(-ts / 1.6) * 0.7
add(pw, sh + 0.05, 0.6, 0, dry, 0.5)
# silence the score after the shatter (keep rain/weather): duck dry music is simplest by ducking everything but beds
# ---------------------------------------------------------------- reverb + master
irn = int(SR * 2.6); tir = tt(irn); ir = fft_filter(noise(irn), hi=5500) * np.exp(-tir / 0.75); ir[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
ir /= np.sqrt(np.sum(ir ** 2))
def conv(x):
    n = len(x) + len(ir); X = np.fft.rfft(x, 1 << (n - 1).bit_length()); Y = np.fft.rfft(ir, 1 << (n - 1).bit_length()); return np.fft.irfft(X * Y)[:len(x)]
out = np.zeros((2, N))
for c in (0, 1): out[c] = dry[c] + conv(wet[c]) * 0.55
# opening and closing fades; master
fade = np.minimum(1, T / 1.5) * np.minimum(1, (DUR - T) / 1.5); out *= fade
# gentle bus compression via soft clip
out = np.tanh(out * 1.15) / np.tanh(1.15)
pk = np.max(np.abs(out)); out *= 0.89 / pk
pcm = (out.T * 32767).astype('<i2')
with wave.open(os.path.join(HERE, 'soundtrack.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('soundtrack.wav', round(DUR, 1), 's  peak', round(float(pk), 2))
