"""Score for the storm film. One pulse from the first frame to the logo; layers are only ever added.
Usage: python3 score.py out.wav   (beats at 120 BPM, 38 beats = 19 s)"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0] + '/../relaunch' if '/' in __file__ else '../relaunch'); sys.dont_write_bytecode = True
from synth import *

BARS = [(0, 38, [57, 62, 64, 65]), (8, 34, [58, 62, 65, 69]), (12, 36, [55, 60, 64, 67]), (16, 38, [57, 62, 65, 69]), (20, 34, [58, 62, 65, 72]), (24, 41, [57, 60, 65, 67]), (28, 36, [55, 60, 64, 67]), (32, 41, [57, 60, 65, 72]), (38, None, None)]
chord = lambda x: [c for c in BARS if c[0] <= x][-1]
def saw(m, sec, cut, dec=2.2):
    t = T(sec); f = hz(m); y = np.zeros_like(t)
    for k in range(1, 26):
        if f * k > 5000: break
        y += np.sin(2 * np.pi * f * k * t) / k / np.sqrt(1 + (f * k / (cut * (.4 + .6 * np.exp(-t * 8)))) ** 4)
    return fade(np.tanh(y * 1.15) * np.exp(-t * dec), .004, .03)
def drum(f=62, sec=.9):
    t = T(sec); y = np.sin(2 * np.pi * (f * t + 3.4 * (1 - np.exp(-t * 24)))) * np.exp(-t * 5.5)
    return fade(np.tanh((y + filt(rng.standard_normal(len(t)), 90, 1500) * np.exp(-t * 26) * .55) * 1.4), .001, .1)
def sheet():
    """one page moving: a short soft-edged rasp"""
    d = .035 + .07 * rng.random(); t = T(d); lo = 900 + 1800 * rng.random()
    return filt(rng.standard_normal(len(t)), lo, lo * 3.4) * np.sin(np.pi * t / d) ** 2 * (1 + .6 * np.sin(2 * np.pi * (70 + 60 * rng.random()) * t))
PAGES = [sheet() for _ in range(48)]
def flock(a, b, n, g, shape):
    """n pages between beats a and b, density following shape(u)"""
    k = 0
    while k < n:
        u = rng.random()
        if rng.random() < shape(u): put(wet if k % 4 == 0 else dry, a + u * (b - a), PAGES[k % 48], g * (.4 + .6 * rng.random()), 1.6 * rng.random() - .8); k += 1
hump = lambda u: np.sin(np.pi * u) ** 1.5
rise = lambda u: u ** 2

# the pulse
for x in np.arange(0, 35, .5):
    root = chord(x)[1]; cut = np.interp(x, [0, 7, 8, 16, 20, 32, 35], [260, 700, 950, 1500, 1900, 1900, 500]); g = np.interp(x, [0, 8, 20, 32, 35], [.20, .27, .30, .30, .05])
    put(sub, x, saw(root, .25, cut), g); put(dry, x, saw(root + 12, .22, cut * 1.5), g * .45, .2 if x % 1 else -.2)
# chords
for (b, root, v), (b2, _, _) in zip(BARS, BARS[1:]):
    big = b >= 20; puts(pad, b, strings([root + 12] + v + ([x + 12 for x in v[1:]] if big else []), (b2 - b) * BT + (1. if b2 < 38 else 0), 750 if b < 8 else 1500 if not big else 2700, .02 if not b else .2, .95), .42 if b < 8 else .5 if not big else .66)
# running sixteenths
for i, x in enumerate(np.arange(3, 35.5, .25)):
    v = chord(x)[2]; m = v[[0, 2, 1, 3, 2, 3, 1, 2][i % 8]] + (12 if x >= 20 and i % 2 else 0); g = np.interp(x, [3, 8, 16, 20, 32, 35.5], [.02, .11, .15, .18, .18, .02]) * (1 if i % 4 == 0 else .6)
    put(dry, x, pluck(m, .45), g, .55 * np.sin(i * 1.7)); put(wet, x, pluck(m, .45), g * .6, -.55 * np.sin(i * 1.7))
# drums
kicks = list(np.arange(8, 33))
for x in kicks: put(sub, x, kick(), .5)
for x in np.arange(8, 32, 4):
    for o, g in ((0, .5), (1.5, .26), (2.5, .32), (3.5, .24)): put(dry, x + o, drum(66 if o else 54), g * (.5 if x < 16 else .7), .25 if o == 1.5 else -.2 if o == 3.5 else 0); put(wet, x + o, drum(66), g * .2)
for x in np.arange(16, 20, .25): put(dry, x, drum(80 + (x - 16) * 14, .3), .06 + .045 * (x - 16), .4 * np.sin(x * 9))
for x in np.arange(8, 32, .5): put(dry, x, hat(), .05 if x % 1 else .02, .25)
for x in np.arange(20, 32, .5): put(dry, x + .25, hat(.03), .026, -.3)
# the tune
for b, m, g in [(0, 69, .30), (1.5, 74, .22), (3, 77, .2), (8, 77, .3), (9.5, 74, .24), (11, 72, .22), (12, 76, .28), (13.5, 74, .22), (14.5, 72, .2), (16, 81, .26), (17.5, 77, .24), (18.5, 79, .26),
                (20, 86, .36), (20, 74, .3), (21.5, 82, .28), (23, 81, .24), (24, 84, .28), (25.5, 81, .22), (27, 77, .22), (28, 79, .28), (29, 84, .24), (30, 88, .24), (32, 89, .36), (32, 77, .34), (33, 84, .22), (34, 93, .16)]:
    put(wet, b, felt(m, 3.4, .95), g * .8, .15); put(dry, b, felt(m, 3.4, .95), g * .85, .1)

# ---- picture ----
for b, g in ((.84, .15), (1.42, .13)): puts(dry, b, air(.26, 1500, 8000, 'bell', 1.4), g)   # the highlighter, once
flock(2.7, 6.2, 260, .085, lambda u: .2 + .8 * u)                                           # then on every page
put(sub, 0, boom(40, 1.6), .55)
puts(wet, 2.1, air(5 * BT, 250, 8000, 'swell', 2.6), .24)                                   # the pull back
flock(6.3, 8.8, 420, .10, hump); put(sub, 8, boom(38, 2.2), .7)                             # the field turns blue
flock(11.4, 13.2, 420, .10, hump); put(sub, 12, boom(43, 1.6), .5)                          # and lime
puts(wet, 13.4, air(.9, 1500, 9000, 'bell', 1.4), .07)                                      # yours lifts out
flock(15.1, 20, 1700, .11, lambda u: min(1, .15 + u * 1.5)); puts(dry, 15.5, air(4.5 * BT, 120, 3200, 'swell', 1.6), .30); puts(wet, 16, air(4 * BT, 400, 9500, 'swell', 2.4), .26)
put(sub, 20, boom(34, 3.2), .95); put(dry, 20, drum(44, 1.4), .6); puts(wet, 20, air(1.4, 400, 8000, 'bell', 1), .10)   # it opens
put(sub, 21.5, boom(52, .8), .45); put(dry, 21.5, click(), .10); puts(wet, 21.1, air(.3, 700, 6000, 'swell', 2), .10)   # it finds you
puts(wet, 22.4, air(1.6 * BT, 300, 7000, 'swell', 2.2), .16)
for b, m in ((24.12, 77), (27.96, 84)): put(wet, b, pluck(m, .7, 5000), .09); put(dry, b, tick(1300, .05), .07)   # margin notes
for b in (24.6, 24.95): puts(dry, b, air(.24, 1400, 7500, 'bell', 1.4), .11)                # struck out
for i, b in enumerate((26.84, 27.18, 27.52)): puts(dry, b, air(.26, 1600, 8000, 'bell', 1.4), .08); put(dry, b + .3, tick(2100 + 250 * i, .04), .07)   # the lines below follow
flock(32.8, 33.6, 90, .09, hump); flock(33.9, 34.4, 40, .09, hump)                          # the wall turns over the words
flock(25.3, 26.2, 40, .06, hump)
for i in range(13): put(dry, 25.96 + i * .096, tick(1500 + 60 * i, .04), .05, -.5 + i * .08); put(wet, 25.96 + i * .096, pluck([77, 79, 81, 84, 86, 89, 91][i % 7], .5, 5000), .03)
flock(29.4, 32.4, 1100, .10, rise); puts(wet, 29.4, air(2.6 * BT, 250, 9500, 'swell', 2.4), .28)                        # everything to the name
put(sub, 32, boom(36, 3), .95); put(dry, 32, drum(46, 1.4), .6); puts(wet, 32, air(1.5, 400, 8000, 'bell', 1), .08)
for b in (33, 34): put(wet, b, pluck(84 if b == 33 else 89, .7, 5000), .06)

master(kicks, sys.argv[1])
