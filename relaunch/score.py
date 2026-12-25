"""Original score and sound design for the DR CV film. Pure synthesis, no samples.
Usage: python3 score.py out.wav      Times are in beats at 120 BPM, matching film.js."""
import sys, wave
import numpy as np

SR, BT = 48000, 60 / 120
N = int((38 * BT) * SR)
rng = np.random.default_rng(7)
dry = np.zeros((N + SR * 6, 2)); wet = np.zeros_like(dry); pad = np.zeros_like(dry); sub = np.zeros_like(dry)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def put(bus, beat, x, gain=1., pan=0.):
    i = int(beat * BT * SR)
    if i >= len(bus): return
    x = x[:len(bus) - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    bus[i:i + len(x), 0] += x * gain * l * 1.414
    bus[i:i + len(x), 1] += x * gain * r * 1.414


def T(sec): return np.arange(int(sec * SR)) / SR


def filt(x, lo=None, hi=None, order=2):
    """Smooth zero-phase band filter in the frequency domain."""
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft((X.T * g).T, len(x), axis=0)


def fade(x, a=.004, r=.02):
    n, m = int(a * SR), int(r * SR); x = x.copy()
    x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x


def felt(m, sec=3.2, bright=1.):
    """Soft, close felt-piano tone."""
    t = T(sec); f = hz(m); y = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .00035 * k * k)
        if fk > 9000: break
        y += np.sin(2 * np.pi * fk * t + k) * (.62 ** (k - 1)) * bright ** (k - 1) * np.exp(-t * (1.1 + .75 * k + f / 900))
    knock = filt(rng.standard_normal(len(t)), 120, 900) * np.exp(-t * 90) * .25
    return fade((y + knock) * (1 - np.exp(-t * 420)), .002, .3)


def pluck(m, sec=.5, cut=1800):
    t = T(sec); f = hz(m); y = sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (7 + 5 * k)) for k in range(1, 7) if f * k < cut * 2)
    return fade(y * (1 - np.exp(-t * 900)), .002, .05)


def strings(ms, sec, cut=1400, att=1.2, rel=1.6):
    t = T(sec); out = np.zeros((len(t), 2))
    for m in ms:
        for d, p in ((-.07, -.8), (-.03, .3), (.035, -.25), (.08, .8)):
            f = hz(m + d); ph = rng.random() * 6.28; v = np.zeros_like(t)
            for k in range(1, 14):
                if f * k > cut * 3: break
                v += np.sin(2 * np.pi * f * k * t + ph * k + .25 * np.sin(2 * np.pi * (4.3 + d) * t)) / k / np.sqrt(1 + (f * k / cut) ** 4)
            out[:, 0] += v * (1 - p) / 2; out[:, 1] += v * (1 + p) / 2
    e = np.minimum(1, t / att) ** 1.5 * np.minimum(1, (sec - t) / rel) ** 1.2
    return out * e[:, None] / len(ms)


def bass(m, sec):
    t = T(sec); f = hz(m)
    y = np.sin(2 * np.pi * f * t) + .32 * np.sin(4 * np.pi * f * t) + .1 * np.sin(6 * np.pi * f * t)
    return fade(np.tanh(y * 1.2) * np.exp(-t * .5), .015, .12)


def kick():
    t = T(.42); return fade(np.sin(2 * np.pi * (46 * t + 5.2 * (1 - np.exp(-t * 34)))) * np.exp(-t * 9), .001, .05)


def hat(sec=.06, hi=9000):
    t = T(sec); return filt(rng.standard_normal(len(t)), 6500, hi + 5000) * np.exp(-t * 85)


def tick(f=2600, sec=.05):
    t = T(sec); return fade((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * 130), .0005, .01)


def click():
    t = T(.09); n = filt(rng.standard_normal(len(t)), 900, 7000)
    a = n * np.exp(-t * 420); b = np.roll(n, 77) * np.exp(-np.maximum(0, t - .048) * 520) * (t > .048) * .6
    return a + b + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 95) * .5


def air(sec, lo, hi, shape='swell', curve=2.):
    t = T(sec); u = t / sec; x = filt(rng.standard_normal((len(t), 2)), lo, hi)
    x /= np.abs(x).max(); e = u ** curve * np.minimum(1, (1 - u) * 14) if shape == 'swell' else np.sin(np.pi * u) ** curve
    return x * e[:, None]


def puts(bus, beat, x, g): i = int(beat * BT * SR); x = x[:len(bus) - i]; bus[i:i + len(x)] += x * g


def boom(f=38, sec=2.4):
    t = T(sec); y = np.sin(2 * np.pi * (f * t + 2.2 * (1 - np.exp(-t * 16)))) * np.exp(-t * 2.1)
    return fade(y + filt(rng.standard_normal(len(t)), 60, 420) * np.exp(-t * 12) * .5, .002, .4)


# Presence: these carry the film on phone speakers, so they sit well forward.
def louder(f, g): return lambda *a, **k: f(*a, **k) * g
tick, click, air, hat, pluck = louder(tick, 2.6), louder(click, 2.0), louder(air, 2.1), louder(hat, 1.5), louder(pluck, 2.3)

# ---------------- Music ----------------
# One unbroken line. The pulse starts on frame one and runs to the end card; layers are only ever added
# on top of it, so nothing drops out and comes back in.
BARS = [(0, 38, [57, 60, 62, 65]), (8, 38, [57, 60, 62, 65]), (12, 34, [58, 60, 62, 65]), (16, 41, [57, 60, 64, 65]),
        (20, 36, [55, 60, 62, 64]), (24, 41, [57, 60, 64, 65]), (28, 34, [58, 60, 62, 65]), (32, 41, [57, 60, 64, 65]), (38, None, None)]
def chord(x): return [c for c in BARS if c[0] <= x][-1]


def synbass(m, sec, cut):
    t = T(sec); f = hz(m); y = np.zeros_like(t)
    for k in range(1, 24):
        if f * k > 4500: break
        y += np.sin(2 * np.pi * f * k * t) / k / np.sqrt(1 + (f * k / (cut * (.35 + .65 * np.exp(-t * 9)))) ** 4)
    return fade(np.tanh(y * 1.1) * np.exp(-t * 2.2), .004, .03)


def clap():
    t = T(.22); n = filt(rng.standard_normal(len(t)), 900, 6500)
    e = sum(np.exp(-np.maximum(0, t - d) * (260 if d < .02 else 26)) * (t >= d) for d in (0, .010, .021))
    return fade(n * e, .001, .03)


# 1. the pulse, eighth notes, opening up as the film does
for x in np.arange(0, 35, .5):
    _, root, _ = chord(x); u = np.interp(x, [0, 8, 24, 32, 35], [320, 700, 1500, 1500, 500])
    lvl = np.interp(x, [0, 5, 8, 24, 31.5, 34.5], [.20, .22, .25, .27, .27, .05])
    put(sub, x, synbass(root, .24, u), lvl); put(dry, x, synbass(root + 12, .22, u * 1.4), lvl * .42, .15 if x % 1 else -.15)
# 2. chords, each held well into the next so there is never a gap
for (b, root, v), (b2, _, _) in zip(BARS, BARS[1:]):
    big = b >= 24; dur = (b2 - b) * BT + (1.0 if b2 < 38 else 0)
    puts(pad, b, strings([root + 12] + v + ([v[1] + 12, v[3] + 12] if big else []), dur, 700 if b < 8 else 1500 if not big else 2500, .25 if b else .02, .95), .40 if b < 8 else .50 if not big else .62)
# 3. sixteenths, fading in from bar two and never leaving
pat = [0, 2, 1, 3, 2, 0, 3, 1]
for i, x in enumerate(np.arange(4, 36, .25)):
    v = chord(x)[2]; m = v[pat[i % 8]] + (12 if i % 8 in (3, 6) else 0) + (12 if x >= 24 and i % 4 == 2 else 0)
    lvl = np.interp(x, [4, 8, 16, 24, 31, 35.5], [.02, .10, .13, .17, .17, .02]) * (1 if i % 4 == 0 else .62)
    put(dry, x, pluck(m, .5), lvl, .5 * np.sin(i * 1.7)); put(wet, x, pluck(m, .5), lvl * .6, -.5 * np.sin(i * 1.7))
# 4. drums, from the logo straight through to the end card
kicks = list(np.arange(8, 33))
for x in kicks: put(sub, x, kick(), .52)
for x in np.arange(9, 32, 2): put(dry, x, clap(), .085 if x < 24 else .11); put(wet, x, clap(), .05)
for x in np.arange(8, 32, .5): put(dry, x, hat(), .055 if x % 1 else .022, .25)
for x in np.arange(16, 32, .5): put(dry, x + .25, hat(.03), .024, -.3)
# 5. the tune: one phrase, answered an octave up when the screen turns blue
for b, m, g in [(8, 69, .3), (9.5, 72, .26), (11, 74, .28), (12.5, 72, .2), (14, 70, .24), (15.5, 69, .22), (17, 72, .26), (18.5, 69, .2), (20, 67, .24), (21.5, 72, .24), (23, 76, .24),
                (24, 81, .32), (25.5, 84, .28), (27, 86, .3), (28.5, 84, .24), (30, 82, .26), (31.25, 79, .22), (32, 77, .34), (32, 81, .28), (32.8, 84, .22), (33.6, 89, .16)]:
    put(wet, b, felt(m, 3.4, .95), g * .8, .15); put(dry, b, felt(m, 3.4, .95), g * .85, .1)

# ---------------- Sound design, all on the cut ----------------
for i, b in enumerate((0, 1.5, 3)):                                                               # three replies
    put(sub, b, boom(44, .9), .46); put(dry, b, felt((62, 65, 69)[i], 2.4, .9), .34); put(wet, b, felt((62, 65, 69)[i] - 12, 2.4, .9), .22)
    if b: puts(wet, b - .5, air(.25, 500, 6000, 'swell', 2), .07)
put(sub, 5, boom(41, 1.2), .42); puts(wet, 5.6, air(2.4 * BT, 300, 8000, 'swell', 3), .15)
put(sub, 8, boom(40, 2.2), .62); puts(wet, 9.2, air(.8 * BT, 500, 7000, 'swell', 2), .09)
for b in (10.5, 13.9): puts(dry, b, air(.42, 1800, 9000, 'bell', 1.6), .05)                       # highlighter
for b in (11, 14.6): put(sub, b, boom(58, .4), .22)                                               # notes land
puts(wet, 13.2, air(.55, 300, 3800, 'bell', 1.4), .08)
for i in range(9): put(wet, 17.4 + i * .3, pluck(74 + [0, 3, 5, 7, 10, 12, 15, 17, 19][i], .6, 5000), .05, -.7 + i * .17)
puts(wet, 20, air(.5, 1800, 9000, 'bell', 1.6), .06)
puts(wet, 22, air(2 * BT, 250, 9500, 'swell', 2.6), .26)                                          # blue takes the screen
put(sub, 24, boom(41, 2.4), .72); puts(wet, 24, air(1.3, 400, 8000, 'bell', 1), .07)
puts(wet, 31, air(1 * BT, 400, 8000, 'swell', 2.4), .13); put(sub, 32, boom(41, 2.8), .66)

# ---------------- Mix ----------------
duck = np.ones(len(pad)); n = int(.30 * SR)
for x in kicks:
    i = int(x * BT * SR); duck[i:i + n] = np.minimum(duck[i:i + n], .62 + .38 * np.linspace(0, 1, n) ** .7)
pad *= duck[:, None]
t = T(3.4); ir = np.stack([filt(rng.standard_normal(len(t)), 180, 5200) for _ in (0, 1)], 1) * (np.exp(-t * 2.3) * (1 - np.exp(-t * 60)))[:, None]
ir /= np.sqrt((ir ** 2).sum(0))
send = wet + .35 * pad + .10 * dry; L = len(send) + len(ir)
rev = np.fft.irfft(np.fft.rfft(send, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:len(send)]
mixd = dry + .55 * wet + pad * .62 + rev * .55 + sub * .74
mixd += 1.1 * filt(mixd, 2200, None, 1)
beat = np.arange(len(mixd)) / SR / BT
mixd *= np.interp(beat, [0, 7.9, 8, 23.9, 24, 38], [1.0, 1.05, .92, .95, 1.0, 1.0])[:, None]
mixd = filt(mixd[:N], 26, 17000)
mixd = np.tanh(mixd / np.percentile(np.abs(mixd), 99.95) * .95)
k = int(3 * BT * SR); mixd[-k:] *= (np.cos(np.linspace(0, np.pi, k)) * .5 + .5)[:, None]
mixd[:240] *= np.linspace(0, 1, 240)[:, None]
o = (np.clip(mixd * .79, -1, 1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(o.tobytes())
print('ok', len(o) / SR)
