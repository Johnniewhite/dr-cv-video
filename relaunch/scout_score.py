"""Original score and sound design for the Scout film. One unbroken pulse from the first frame to the end card.
Usage: python3 scout_score.py out.wav      Times are in beats at 120 BPM, matching scout.js."""
import sys
from synth import *

# A minor while you do the work, C major once Scout does.
BARS = [(0, 33, [57, 60, 64, 67]), (8, 33, [57, 60, 64, 67]), (12, 41, [57, 60, 64, 65]), (16, 36, [55, 60, 64, 67]),
        (20, 43, [55, 59, 62, 67]), (24, 36, [55, 60, 64, 67]), (28, 41, [57, 60, 65, 67]), (32, 36, [55, 60, 64, 67]), (38, None, None)]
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


def key(): return filt(rng.standard_normal(int(.03 * SR)), 1200, 6000) * np.exp(-T(.03) * 260)


# 1. the pulse: eighths, with a sixteenth pick-up once Scout is working
for x in np.arange(0, 35, .5):
    root = chord(x)[1]; u = np.interp(x, [0, 8, 24, 32, 35], [320, 760, 1600, 1500, 500])
    lvl = np.interp(x, [0, 5, 8, 24, 31.5, 34.5], [.20, .22, .25, .27, .27, .05]); up = 7 if x % 4 == 3.5 and root < 41 else 0
    put(sub, x, synbass(root + up, .24, u), lvl); put(dry, x, synbass(root + 12 + up, .22, u * 1.4), lvl * .42, .15 if x % 1 else -.15)
    if 8 <= x < 32 and x % 2 == 1.5: put(dry, x + .25, synbass(root + 12, .12, u * 1.4), lvl * .3, .2)
# 2. chords, each held into the next
for (b, root, v), (b2, _, _) in zip(BARS, BARS[1:]):
    big = b >= 24; dur = (b2 - b) * BT + (1.0 if b2 < 38 else 0)
    puts(pad, b, strings([(root + 12) if root > 35 else root + 12] + v + ([v[1] + 12, v[2] + 12] if big else []), dur, 700 if b < 8 else 1500 if not big else 2500, .25 if b else .02, .95), .40 if b < 8 else .50 if not big else .62)
# 3. sixteenths
pat = [0, 1, 2, 3, 2, 1, 3, 2]
for i, x in enumerate(np.arange(4, 36, .25)):
    v = chord(x)[2]; m = v[pat[i % 8]] + (12 if i % 8 in (3, 6) else 0) + (12 if x >= 24 and i % 4 == 2 else 0)
    lvl = np.interp(x, [4, 8, 16, 24, 31, 35.5], [.02, .10, .13, .17, .17, .02]) * (1 if i % 4 == 0 else .62)
    put(dry, x, pluck(m, .5), lvl, .5 * np.sin(i * 1.7)); put(wet, x, pluck(m, .5), lvl * .6, -.5 * np.sin(i * 1.7))
# 4. drums, logo to end card without a break
kicks = list(np.arange(8, 33))
for x in kicks: put(sub, x, kick(), .52)
for x in np.arange(9, 32, 2): put(dry, x, clap(), .085 if x < 24 else .11); put(wet, x, clap(), .05)
for x in np.arange(8, 32, .5): put(dry, x, hat(), .055 if x % 1 else .022, .25)
for x in np.arange(12, 32, .5): put(dry, x + .25, hat(.03), .024, -.3)
# 5. the tune: rising steps, then home
for b, m, g in [(8, 72, .3), (9, 74, .24), (10, 76, .28), (12, 77, .26), (13, 81, .28), (14.5, 79, .24), (16, 76, .26), (17, 79, .22), (18, 84, .24), (20, 83, .24), (21.5, 79, .22), (22.5, 81, .2),
                (24, 84, .32), (25, 88, .28), (26.5, 86, .24), (28, 84, .3), (29, 81, .24), (30, 86, .28), (31, 83, .24), (32, 76, .32), (32, 84, .3), (33, 88, .2), (33.6, 91, .15)]:
    put(wet, b, felt(m, 3.4, .95), g * .8, .15); put(dry, b, felt(m, 3.4, .95), g * .85, .1)

# ---------------- Sound design, all on the cut ----------------
for i, b in enumerate((0, 1.5, 3)):                                                               # three forms
    put(sub, b, boom(44, .9), .46); put(dry, b, felt((60, 64, 67)[i], 2.4, .9), .34); put(wet, b, felt((57, 60, 64)[i] - 12, 2.4, .9), .22)
    if b: puts(wet, b - .5, air(.25, 500, 6000, 'swell', 2), .07)
put(sub, 5, boom(41, 1.2), .42); puts(wet, 5.6, air(2.4 * BT, 300, 8000, 'swell', 3), .15)
put(sub, 8, boom(40, 2.2), .62); puts(wet, 9.2, air(.8 * BT, 500, 7000, 'swell', 2), .09)
last = -1                                                                                          # jobs roll past and slow down
for u in np.linspace(0, 1, 3000):
    r = int((1 - (1 - u) ** 2.6) * 2300 / 290)
    if r != last: last = r; put(dry, 10 + u * 2.8, tick(1900, .03), .055, .3)
put(wet, 13, pluck(84, .9, 6000), .16); put(wet, 13.12, pluck(88, .9, 6000), .13); put(sub, 13, boom(58, .4), .2)
puts(wet, 14.1, air(.45, 400, 5000, 'swell', 1.6), .08); put(sub, 14.75, boom(56, .5), .24)       # the application lifts out
for f0, n, st in ((15.7, 2, .1), (16.7, 4, .13), (17.7, 15, .1)):                                  # it fills itself in
    for k in range(n): put(dry, f0 + k * st, key(), .16 * (.8 + .2 * np.sin(k * 2.3)), -.15 + .02 * k)
    put(wet, f0 + n * st + .1, pluck(79, .5, 5000), .07)
put(dry, 23, click(), .34, .05); puts(wet, 21.6, air(1.4 * BT, 250, 9000, 'swell', 2.6), .16)      # the yes
puts(wet, 23, air(1 * BT, 300, 9500, 'swell', 2), .2)
put(sub, 24, boom(41, 2.4), .72); puts(wet, 24, air(1.3, 400, 8000, 'bell', 1), .07)
puts(wet, 27, air(1 * BT, 400, 8000, 'swell', 2.4), .11); put(sub, 28, boom(41, 1.6), .46)
puts(wet, 31, air(1 * BT, 400, 8000, 'swell', 2.4), .13); put(sub, 32, boom(41, 2.8), .66)

master(kicks, sys.argv[1])
