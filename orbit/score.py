"""python score.py assets_dir out.wav -- voice, one unbroken pulse, and a sound for every cut. All synthesised except the voice."""
import sys, os, json, types, numpy as np, wave
from cut import E, VO, LOGO, END
A, OUT = sys.argv[1:3]; V = os.environ.get('VOICE', 'bm_george')
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../relaunch/synth.py')).read().replace('(38 * BT)', '(%f)' % END).replace('[0, 7.9, 8, 23.9, 24, 38], [1.0, 1.05, .92, .95, 1.0, 1.0]', '[0, 55], [1, 1]')
y = types.ModuleType('y'); exec(compile(src, 'synth', 'exec'), y.__dict__); globals().update({k: getattr(y, k) for k in 'SR BT T put puts filt fade felt pluck strings bass kick hat tick click air boom rng hz dry wet pad sub master'.split()})
b = lambda s: s / BT                                          # seconds to beats
kicks = []; CH = [(38, [50, 57, 62, 65]), (34, [46, 58, 62, 65]), (41, [53, 57, 60, 65]), (36, [48, 55, 60, 64])]
hit, eyes, turn, logo = b(12), b(15.25), b(18.5), b(LOGO)
prog = lambda q: CH[int(q // 4) % 4]
for q in np.arange(0, 55, .5):                                # the clock: never stops, only the light on it changes
    g = .20 if q < hit else .13 if q < turn else .18 if q < logo else .10
    put(dry, q, tick(2400 if q % 1 else 1750, .05), g, .25 if q % 1 else -.25)
for q in np.arange(0, logo, 1):                               # the heartbeat under it
    calm = hit <= q < eyes; put(sub, q, bass(prog(q)[0], .42), .34 if not calm else .20)
    put(dry, q, kick(), .50 if q < 3 else .62 if not calm else .28); kicks.append(q)
    if eyes <= q < turn: put(sub, q + .30, boom(44, .5), .20)
lines = [0, 7, 12, 15, 12, 7]
for i, q in enumerate(np.arange(0, logo, .25)):               # one figure, opening up as it goes
    root, ch = prog(q); u = q / logo; den = q >= b(3.5) or i % 2 == 0
    if not den or hit <= q < hit + 1: continue
    n = ch[[0, 2, 1, 3, 2, 1][i % 6]] + (12 if (i // 6) % 2 else 0); g = (.050 + .05 * u) * (.55 if hit <= q < turn else 1)
    put(wet if i % 3 == 0 else dry, q, pluck(n, .35, 900 + 2600 * u), g, np.sin(i * 1.7) * .7)
for q in np.arange(b(5.25), hit, .5): put(dry, q + .25, hat(.05), .055, .3)
for q in np.arange(b(18.5), logo, .5): put(dry, q + .25, hat(.05), .06, .3)
for q in range(0, int(logo), 4):
    root, ch = prog(q); puts(pad, q, strings([c - 12 if k == 0 else c for k, c in enumerate(ch)], 2.6, 700 + 25 * q, .5, .8), .10 + .0022 * q)
puts(pad, logo - .1, strings([50, 57, 62, 66, 69], 4.9, 2200, .5, 1.6), .20)
for q, n in ((logo + 3.1, 62), (logo + 3.35, 69), (logo + 3.9, 74), (logo + 4.9, 78), (logo + 6.9, 74)): put(wet, q, felt(n, 2.6, 1.05), .16, (n - 70) / 20)
for s, g in ((0, .42), (2.54, .30), (4.27, .26), (5.90, .26), (7.99, .26), (9.68, .30), (12.0, .62), (15.25, .34), (16.95, .46), (20.25, .34), (LOGO, .62), (LOGO + 1.5, .50)): put(sub, b(s), boom(40, 1.8), g)
for a, z, g in ((10.5, 12.0, .16), (14.3, 15.25, .07), (19.3, 20.25, .08), (21.2, LOGO, .13), (LOGO + .3, LOGO + 1.0, .06)): puts(wet, b(a), air(z - a, 500, 8000), g)
last = -1
for k, (s, n, sz, o) in enumerate(E):                         # every cut has its own small sound
    if n == 'logo' or s == 0: continue
    q = b(s); quick = s - last < .11; last = s; g = .075 if quick else .13
    put(dry, q, click(), g, (-1) ** k * .45)
    if n[0] in 'ab' or quick: put(wet, q, pluck(74 + [0, 3, 7, 10, 12, 15][k % 6], .5, 5200), .030 if quick else .05, (-1) ** k * .5)
    if o.get('spin') or 'step' in o or abs(o.get('rot', 0)) > 60: puts(dry, q, air(.24, 900, 5200, 'hump', 1.5), .05)
for i, s in enumerate((LOGO + .80, LOGO + .85)): put(wet, b(s), pluck(74 + 7 * i, .8, 4800), .12, -.4 + .8 * i)
for s in np.arange(20.25 + 1.0, 21.0 + .3, .5): puts(dry, b(s), air(.22, 1800, 9000, 'hump', 1.4), .05)
kicks += [hit, logo]
master(kicks, OUT + '.m.wav')
w = wave.open(OUT + '.m.wav'); m = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768.
vo = np.zeros(len(m)); J = json.load(open(f'{A}/voice/{V}.json'))
for i, s in enumerate(VO):
    w = wave.open(f'{A}/voice/{V}_{i}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768.; r = w.getframerate()
    x = np.interp(np.arange(int(len(x) * SR / r)) * r / SR, np.arange(len(x)), x); x[:240] *= np.linspace(0, 1, 240); x[-960:] *= np.linspace(1, 0, 960); j = int(s * SR); vo[j:j + len(x)] += x[:len(vo) - j]
vo = filt(vo, 75, 15000); vo += .35 * filt(vo, 2600, None, 1); e = np.sqrt(np.maximum(1e-9, filt(vo ** 2, None, 9))); g = np.minimum(1, (.085 / np.maximum(e, .012)) ** .45); vo = vo * g; vo *= .20 / np.sqrt((vo[np.abs(vo) > .01] ** 2).mean())
du = np.clip(filt((np.abs(vo) > .012).astype(float), None, 2.2), 0, 1); t = np.arange(int(1.1 * SR)) / SR; ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 6)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
L = len(vo) + len(ir); rv = np.fft.irfft(np.fft.rfft(filt(vo, 250, 5000)[:, None], L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:len(vo)]
mix = m * .74 * (1 - .52 * du)[:, None] + vo[:, None] * 1.0 + rv * .10
mix = np.tanh(mix * 1.12) * .80; o = (np.clip(mix, -1, 1) * 32767).astype('<i2')
with wave.open(OUT, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(o.tobytes())
os.remove(OUT + '.m.wav'); lev = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
for i, s in enumerate(VO): j = slice(int(s * SR), int((s + J[i]['d']) * SR)); print(f"line {i} voice {lev(vo[j]):.1f} music under it {lev((m * .74 * (1 - .52 * du)[:, None])[j]):.1f} dB")
