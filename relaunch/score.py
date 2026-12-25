"""Original score and sound design for the DR CV film.
Usage: python3 score.py out.wav      Times are in beats at 120 BPM, matching film.js."""
import sys
from synth import *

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

master(kicks, sys.argv[1])
