"""Original score and sound design for the DR CV film. Pure synthesis, no samples.
Usage: python3 score.py out.wav      Times are in beats at 110 BPM, matching film.js."""
import sys, wave
import numpy as np

SR, BT = 48000, 60 / 110
N = int((92 * BT + .02) * SR)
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
# D minor for the problem, opening out to F major when the film turns cobalt.
CH = {'Dm': (38, [57, 60, 62, 65]), 'Bb': (34, [58, 60, 62, 65]), 'F': (41, [57, 60, 64, 65]), 'C': (36, [55, 60, 62, 64]),
      'Gm': (43 - 12, [58, 60, 62, 67]), 'Csus': (36, [55, 60, 62, 65])}
prog = [(16, 'Dm'), (20, 'Bb'), (24, 'F'), (28, 'C'), (32, 'Dm'), (36, 'Bb'), (42, 'Gm'), (47, 'Bb'), (52, 'F'), (55, 'C'),
        (58, 'Dm'), (62, 'Bb'), (66, 'F'), (68, 'C'), (71, 'Csus'), (75, 'F'), (79, 'Bb'), (83.5, 'F'), (92, None)]

# mail: three cold notes, one per rejection
puts(pad, 0, strings([38, 45], 8.2 * BT, 420, .3, .9), .5)
for b, m in ((0, 62), (3, 65), (6, 69)):
    put(wet, b, felt(m, 3.6, .9), .30, -.15); put(dry, b, felt(m, 3.6, .9), .34, -.15); put(dry, b, felt(m - 24, 3., .8), .30)
    put(sub, b, boom(41, 1.3), .36)
put(wet, 8.3, felt(64, 4, .8), .36, .2)
puts(wet, 9.6, air(2.4 * BT, 300, 4200), .10)
# "DR CV does."
put(sub, 12, boom(38, 2.8), .85); puts(pad, 12, strings([38, 50, 57, 62, 65], 4.6 * BT, 1500, .06, 1.4), .72)
for m in (62, 69, 74): put(wet, 12, felt(m, 4, 1), .24)
puts(wet, 14, air(1.5 * BT, 400, 7000), .13)

for (b, c), (b2, _) in zip(prog, prog[1:]):
    if c is None: break
    root, v = CH[c]; big = b >= 75
    dur = (b2 - b) * BT + 1.1
    puts(pad, b, strings([root + 12] + v + ([v[0] + 12, v[2] + 12] if big else []), dur, 2100 if big else 1050 if b < 42 else 1350, .5 if b < 75 else .12, 1.1), .60 if big else .46)
    quiet = 40 <= b < 42 or 52 <= b < 58 or 71 <= b < 75
    if not quiet and b < 75:
        x = b
        while x < b2 - .01 and not (40 <= x < 42 or 52 <= x < 58 or 71 <= x):
            put(sub, x, bass(root, min(2, b2 - x) * BT * .92), .27); x += 2
    else: put(sub, b, bass(root, (b2 - b) * BT), .26 if big else .2)
    # arpeggio
    step = .5 if b < 58 else .25
    x, i = b, 0; pat = [0, 2, 1, 3, 2, 1, 3, 2]
    while x < b2 - .01:
        on = (20 <= x < 40) or (47 <= x < 52) or (58 <= x < 71) or (75 <= x < 83)
        if on:
            m = v[pat[i % 8]] + (12 if i % 8 in (3, 6) else 0); acc = 1 if i % 4 == 0 else .62
            lvl = np.interp(x, [20, 26, 40, 47, 58, 62, 71, 75, 83], [.05, .14, .16, .15, .11, .17, .19, .13, .09])
            put(dry, x, pluck(m, .55), lvl * acc, .5 * np.sin(i * 1.7)); put(wet, x, pluck(m, .55), lvl * acc * .7, -.5 * np.sin(i * 1.7))
        x += step; i += 1

# felt melody on top
for b, m, g in [(20.5, 69, .2), (24, 72, .2), (26.5, 74, .16), (31, 69, .2), (36, 65, .16), (40.1, 62, .34), (42.5, 70, .2), (47, 65, .2), (48, 69, .2), (49, 70, .2), (50, 74, .24),
                (52.2, 72, .34), (55.1, 67, .28), (56.5, 64, .22), (64.2, 74, .2), (66, 72, .2), (71.2, 67, .34), (72.6, 65, .28),
                (75, 77, .30), (76.5, 76, .24), (77.5, 72, .24), (79, 74, .28), (80.4, 72, .28), (83.8, 69, .3), (83.8, 77, .3), (84.9, 81, .22), (85.8, 84, .16)]:
    put(wet, b, felt(m, 4, .95), g * .9, .15); put(dry, b, felt(m, 4, .95), g * .8, .1)

# drums: very light, only while the product is working
kicks = [x for x in np.arange(20, 40)] + [x for x in np.arange(47, 52)] + [x for x in np.arange(58, 71)]
for x in kicks: put(sub, x, kick(), .42 if x >= 26 else .28)
for x in np.arange(26, 71, .5):
    if (40 <= x < 47) or (52 <= x < 58): continue
    put(dry, x, hat(), (.055 if x % 1 else .025) * (1.25 if x >= 58 else 1), .25)
    if x >= 58: put(dry, x + .25, hat(.03), .022, -.3)

# ---------------- Sound design ----------------
for b in (19.9, 25.7, 29.7): puts(dry, b, air(.62, 1800, 9000, 'bell', 1.6), .055)           # highlighter
for b in (21.2, 26.5, 31, 42.5, 64.2):                                                            # cards rise
    put(sub, b, boom(58, .5), .20); puts(wet, b - .5, air(.42, 500, 5200, 'swell', 1.6), .07)
for b in (24.2, 28.3, 33.6): puts(wet, b, air(1.0, 250, 2600, 'bell', 1.5), .075)              # camera moves
for i, n in enumerate((3, 2, 3, 2, 4)):                                                           # scores fill
    for k in range(n): put(dry, 35 + i * .5 + k * .17, tick(1500 + 180 * k), .055, -.3 + .15 * i)
put(dry, 38.2, tick(2900, .08), .07); put(wet, 38.2, tick(2900, .08), .1)
for b in (45.75, 67.6): put(dry, b, click(), .30, .1)                                             # the two decisions
for i in range(9): put(wet, 47.6 + i * .24, pluck(74 + [0, 3, 5, 7, 10, 12, 15, 17, 19][i], .7, 5000), .055, -.7 + i * .17)
puts(wet, 47, air(2.4, 2500, 11000, 'bell', 2), .05)
g = lambda u: 1 - (1 - u) ** 4                                                                     # rows slow down as they land
last = -1
for u in np.linspace(0, 1, 4000):
    r = int(g(u) * 2600 / 290 * 2)
    if r != last: last = r; put(dry, 58 + u * 4.6, tick(1900, .03), .05, .3)
for i in range(18): put(dry, 60.4 + i * .12, tick(950, .03), .028, -.2)
put(wet, 62.3, pluck(81, .9, 6000), .15); put(wet, 62.45, pluck(86, .9, 6000), .12)
for i, m in enumerate((69, 72, 74, 77, 81)): put(wet, 68.2 + i * .38, pluck(m, .9, 5000), .15); put(dry, 68.2 + i * .38, pluck(m, .6, 5000), .10)
puts(wet, 72.2, air(2.8 * BT, 250, 9000, 'swell', 3), .30)
put(sub, 74.95, boom(41, 3.2), .95); puts(wet, 74.9, air(1.8, 300, 6500, 'bell', 1.2), .10)
put(sub, 83.75, boom(41, 3.2), .55)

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
mixd *= np.interp(beat, [0, 8, 12, 15, 20, 26, 40, 58, 71, 74.9, 75, 92], [.6, .7, .95, .9, 1, 1.15, 1.12, 1.2, 1.1, 1.0, 1.3, 1.3])[:, None]
mixd = filt(mixd[:N], 26, 17000)
mixd = np.tanh(mixd / np.percentile(np.abs(mixd), 99.95) * .95)
k = int(2.2 * BT * SR); mixd[-k:] *= (np.cos(np.linspace(0, np.pi, k)) * .5 + .5)[:, None]
mixd[:240] *= np.linspace(0, 1, 240)[:, None]
o = (np.clip(mixd * .89, -1, 1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(o.tobytes())
print('ok', len(o) / SR)
