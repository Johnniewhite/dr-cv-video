"""Shared instruments, buses and mix for the DR CV films. Pure synthesis, no samples.
Times are in beats at 120 BPM, matching engine.js."""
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


def master(kicks, out):
    global pad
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
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(o.tobytes())
    print('ok', len(o) / SR)
