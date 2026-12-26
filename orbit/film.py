"""python film.py assets_dir W H fps out.mp4|frames:t1,t2 [first last]  -- draws the montage"""
import sys, json, math, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from cut import *
cv2.setNumThreads(1)
A, W, H, FPS, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
PV = H > W; CX, CY = W / 2, H / 2; R0 = .30 * H if not PV else .36 * W; U = H / 1080 if not PV else W / 1080
LIME, COB, INK = [np.array(c, np.float32) / 255 for c in ((212, 255, 58), (26, 42, 251), (10, 15, 46))]
ss = lambda x: min(1, max(0, x)) ** 2 * (3 - 2 * min(1, max(0, x))); eo = lambda x: 1 - (1 - min(1, max(0, x))) ** 4
lerp = lambda a, b, u: a + (b - a) * u
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); D = np.hypot(xx - CX, yy - CY)
rng = np.random.default_rng(5); GR = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .7 * max(1, U)) * 1.6 for _ in range(6)]
VIG = 1 - .55 * np.clip((np.hypot((xx - CX) / (W * .62), (yy - CY) / (H * .62)) - .35), 0, 1) ** 1.6
VOI = json.load(open(A + '/voice/' + os.environ.get('VOICE', 'bm_george') + '.json'))

_c = {}
def load(n):
    if n in _c: return _c[n]
    if len(_c) > 5: _c.pop(next(iter(_c)))
    cut = n[0] in 'ab' and n not in ('b031', 'b052', 'b055', 'b071', 'a096', 'a076')
    f = f'{A}/arch/cut/{n}.png' if cut else f'{A}/arch/hi/{n}.jpg' if n[0] in 'ab' else f'{A}/live/hi/{n}.jpg'
    a = cv2.imread(f, -1 if cut else 1)
    if n[0] in 'ab':
        j = json.load(open(f'{A}/arch/cut/{n}.json')); pick = {'a053': 1, 'a019': 1, 'a035': 0, 'a126': 0}.get(n, 0); x = j['box']; c = j['hough'][pick] if j['hough'] else [x[0] + x[2] / 2, x[1] + x[3] / 2, x[2] / 2]
        s = a.shape[1] / j['size'][0]; c = [v * s for v in c]
        if n == 'a113': b = j['box']; c = [c[0], b[1] + b[3] - b[2] / 2 , b[2] / 2]
        if n == 'a035': c[2] *= 1.0
    else: c = C[n]
    s = R0 * 1.5 / c[2]                                     # keep a copy near the size it is drawn at
    if s < .75: a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); c = [v * s for v in c]
    a = a.astype(np.float32) / 255; a[..., :3] = a[..., 2::-1]
    h, w = a.shape[:2]
    if a.shape[2] == 4 or n[0] in 'ab':
        if a.shape[2] == 3:                                 # paper discs: the circle itself is the edge
            y, x = np.mgrid[0:h, 0:w]; al = np.clip((c[2] * .995 - np.hypot(x - c[0], y - c[1])) / 1.5, 0, 1).astype(np.float32); a = np.dstack([a, al])
        a[..., :3] *= a[..., 3:]; m = a[..., :3].sum((0, 1)) / max(1, a[..., 3].sum()); kind = 'cut'
        bg = m * .16 + INK * .10
    else:
        if n in (MOON, EARTH, MARBLE):
            y, x = np.mgrid[0:h, 0:w]; al = np.clip((c[2] * (1 if n == MOON else 1.03) - np.hypot(x - c[0], y - c[1])) / (2 if n == MOON else c[2] * .03), 0, 1).astype(np.float32)[..., None]
            _c[n] = (np.dstack([a[..., :3] * al, al]), c, 'cut', np.float32([.010, .016, .035])); return _c[n]
        e = min(h, w) * (.22 if n[0] == 'p' else .08); y, x = np.mgrid[0:h, 0:w]; ed = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / e
        al = np.clip(ed, 0, 1).astype(np.float32); al = al * al * (3 - 2 * al); a = np.dstack([a, al]); kind = 'photo'
        bg = cv2.resize(cv2.GaussianBlur(cv2.resize(a[..., :3], (64, 36), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H), interpolation=cv2.INTER_CUBIC) * (.38 if n[0] == 'p' else .12)
    _c[n] = (a, c, kind, bg); return _c[n]

def M(c, s, rot, dx=0, dy=0):
    m = cv2.getRotationMatrix2D((c[0], c[1]), rot, s); m[0, 2] += CX + dx - c[0]; m[1, 2] += CY + dy - c[1]; return m
def warp(a, m, border=cv2.BORDER_CONSTANT): return cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)

def picture(n, size, o, t, dt):
    a, c, kind, bg = load(n); r = R0 * size * (1 + o.get('push', .06) * t) ; r = max(r, R0 * .16); s = r / c[2]; rot = o.get('rot', 0) * t
    if 'step' in o: rot = o['step'] * int((t + dt * .5) * 12)
    dx = dy = 0
    if o.get('shake'): dx = math.sin(t * 150) * 5 * U; rot += math.sin(t * 170) * 1.3
    if kind == 'cut':
        f = warp(a, M(c, s, rot, dx, dy)); al = f[..., 3:]
        L = np.exp(-(D / (R0 * 2.1)) ** 2)[..., None] * 1.5 + .25; base = bg * L
        k = 8; sh = cv2.resize(f[::k, ::k, 3], (W // k, H // k)); sh = cv2.GaussianBlur(sh, (0, 0), R0 * .11 / k); sh = cv2.warpAffine(sh, np.float32([[1, 0, R0 * .10 / k], [0, 1, R0 * .16 / k]]), (W // k, H // k)); sh = cv2.resize(sh, (W, H))[..., None]
        img = base * (1 - .85 * sh) * (1 - al) + f[..., :3]
        u = ((xx - CX) * .8 + (yy - CY) * .6) / r; g = np.exp(-((u - (-1.3 + 2.6 * ((t * 1.1) % 1.6))) / .28) ** 2)[..., None]   # a light travelling over the metal
        img *= 1 + .55 * g * al; img *= 1 - .22 * np.clip(u, -1, 1)[..., None] * al
    else:
        need = min(c[0] * s / CX, (a.shape[1] - c[0]) * s / CX, c[1] * s / CY, (a.shape[0] - c[1]) * s / CY)
        f = warp(a, M(c, s, rot, dx, dy)); 
        img = f[..., :3].copy()
        if need < 1.02 or rot: al = f[..., 3:]; img = bg * (1 - al) + img * al
        if o.get('spin'):
            g = warp(a, M(c, s, -o['spin'] * t))[..., :3]; k = r * o['k']; mk = np.clip((k - D) / (k * .035), 0, 1)[..., None]; img = img * (1 - mk) + g * mk
    if o.get('flick'): img = img * (.25 if t < .035 else 1.25 if t < .10 else .55 if t < .14 else 1.05)
    return img * o.get('ex', 1)

# ---- the page
_pg = {}
def page(fr):
    if 'h' not in _pg: _pg['h'] = cv2.cvtColor(cv2.imread(A + '/tx2/hero.png'), cv2.COLOR_BGR2RGB)
    fr = max(0, min(143, int(fr)))
    if _pg.get('i') != fr:
        p = _pg['h'].copy(); p[840:2220, 120:2880] = np.fromfile(f'{A}/tx2/rw{fr:03d}.raw', np.uint8).reshape(1380, 2760, 3); _pg['i'] = fr; _pg['p'] = p
        _pg['s'] = cv2.resize(p, None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA)
    return _pg['p'], _pg['s']
def paper(P, sm, c, s, rot, pad=(0, 0)):
    src, k = (sm, .4) if s < .55 else (P, 1.)
    m = M((c[0] * k, c[1] * k), s / k, rot, *pad); f = warp(src, m).astype(np.float32) / 255; al = warp(np.full(src.shape[:2], 255, np.uint8), m).astype(np.float32)[..., None] / 255; return f, al
def desk(img, al, r):
    k = 8; sh = cv2.GaussianBlur(cv2.resize(al[::k, ::k, 0], (W // k, H // k)), (0, 0), R0 * .2 / k); sh = cv2.resize(cv2.warpAffine(sh, np.float32([[1, 0, 4 * U], [0, 1, 7 * U]]), (W // k, H // k)), (W, H))[..., None]
    return (INK * .55 * np.exp(-(D / (R0 * 3)) ** 2)[..., None] + .012) * (1 - .8 * sh) * (1 - al) + img * al
def page_shot(o, t, T):
    if o['mode'] == 'pull':                                  # one page, alone in a pool of light
        P, sm = page(0); u = eo(t / .65); s = math.exp(lerp(math.log(2.3 * U), math.log(.235 * U * (1.12 if PV else 1)), u)) * (1 + .03 * t)
        c = (lerp(1250, 1500, u), lerp(1130, 2121, u)); f, al = paper(P, sm, c, s, lerp(-7, 0, u)); img = desk(f * .93, al, 1)
        rr = lerp(R0 * 2.6, R0 * 1.42, u); pool = 1 / (1 + np.exp((D - rr) / (R0 * .055))); return img * (.10 + .95 * pool)[..., None]
    P, sm = page((t - .10) * 62); u = eo(t / 1.2); s = .47 * U * (1 + .035 * t) * (1 if PV else 1.0); c = (1190, 1150)
    f, al = paper(P, sm, c, s, 0); k = 8; f = cv2.resize(cv2.GaussianBlur(f[::k // 2, ::k // 2], (0, 0), 2.2 * U), (W, H)); img = desk(f * .30, al, 1)
    r = R0 * (1.30 if PV else 1.42) * lerp(.86, 1, u); mag = (.47 if PV else .50) * U * (1 + .03 * t); q = np.clip(D / r, 0, 1); bul = mag / (1 + .30 * q ** 6)
    x0 = c[0] + 20 + (xx - CX) / bul; y0 = 1130 + (yy - CY) / bul; ins = np.clip((r - D) / 1.5, 0, 1)[..., None]
    ch = 1 + .006 * q ** 4; lens = np.dstack([cv2.remap(P[..., i], (x0 - c[0]) * (ch if i == 0 else 1 / ch if i == 2 else 1) + c[0], (y0 - 1130) * (ch if i == 0 else 1 / ch if i == 2 else 1) + 1130, cv2.INTER_LINEAR, borderValue=8).astype(np.float32) / 255 for i in range(3)])
    lens *= (.90 - .30 * q ** 5)[..., None]; ang = np.arctan2(yy - CY, xx - CX)
    lens += (np.exp(-((D - r * .955) / (5 * U)) ** 2) * (np.clip(np.cos(ang + 2.2), 0, 1) ** 6) * .35)[..., None]
    img = img * (1 - .75 * np.exp(-np.clip(D - r, 0, None) / (R0 * .16)) * (D >= r))[..., None]
    img = img * (1 - ins) + lens * ins; w = 13 * U; e = (D - r - w / 2) / (w / 2); rim = np.clip((1 - np.abs(e)) * w / 3, 0, 1)
    metal = (.10 + .85 * np.clip(np.cos(ang * 2 + 1.0 + t * .5), 0, 1) ** 5 * (1 - e ** 2) + .25 * np.exp(-((e + .5) / .2) ** 2)); return img * (1 - rim[..., None]) + (metal * rim)[..., None] * np.array([.86, .90, 1], np.float32)

# ---- the logo
_lg = {}
def logo_shot(t):
    if not _lg:
        _lg['m'] = 1 - cv2.imread(A + '/tx2/logo.png', 0).astype(np.float32) / 255; a, c, _, _ = load(ECL); _lg['e'] = (a, c)
        neb = cv2.imread(A + '/live/nasa/PIA04921.jpg'); neb = None
    a, c = _lg['e']; ru = R0 * 1.0; u = ss((t - .82) / .75); lw = W * (.50 if not PV else .80); k = lw / 395; ly = -.045 * H if not PV else -.03 * H
    e1 = ((49.5 - 197.5) * k, (-37.5 + 38) * k + ly, 13 * k); e2 = ((136 - 197.5) * k, (-50.5 + 38) * k + ly, 9 * k)
    grow = 1 + .05 * t; ex = ss(t / .10); s = ru * grow / c[2]
    f = warp(a, M(c, s, t * 2), cv2.BORDER_REPLICATE)[..., :3] * 1.1; far = np.clip(1.25 - D / (R0 * 2.6), 0, 1)[..., None] ** 1.2; img = f * far
    glow = lerp(1, .0, ss((t - .50) / .34)); img = img * glow
    back = np.exp(-((xx - CX) ** 2 / (W * .42) ** 2 + (yy - CY - ly) ** 2 / (H * .36) ** 2))[..., None]; img = img + (COB * .55 * back + INK * .9) * ss((t - .55) / .7)
    fill = ss((t - .46) / .16)                                 # the dark disc takes the brand lime
    for i, e in enumerate((e1, e2)):
        v = eo((t - .80 - .05 * i) / .75); x, y, r = lerp(0, e[0], v), lerp(0, e[1], v), lerp(ru * grow * .985 * (1 if t < .62 else 1), e[2], v)
        d = np.hypot(xx - CX - x, yy - CY - y); m = np.clip((r - d) / 1.2 + .5, 0, 1)[..., None] * fill; hal = np.exp(-np.clip(d - r, 0, None) / (r * .35 + 6))[..., None] * .30 * fill * (1 - v * .8)
        if i and t < .80: continue
        _lg[f'd{i}'] = (m, hal)
    lt = t - 1.15
    if lt > 0:
        m = np.float32([[k / 10, 0, CX - lw / 2], [0, k / 10, CY + ly - 42 * k]]); L = cv2.warpAffine(_lg['m'], m, (W, H), flags=cv2.INTER_AREA if k < 10 else cv2.INTER_LINEAR)
        lx = (xx - CX + lw / 2) / lw; rv = np.clip((lt * 2.4 - np.abs(lx - .23) * 1.15) / .16, 0, 1); b = (1 - ss(lt / .5)) * 9 * U
        if b > .4: L = cv2.GaussianBlur(L, (0, 0), b)
        sw = np.exp(-((lx + (yy - CY) / H * .25 - (lt - .75) * 1.1) / .07) ** 2) * .0
        al = (L * rv)[..., None]; img = img * (1 - al) + al * (.97 + sw[..., None])
    for i in (0, 1):
        if f'd{i}' in _lg and (i == 0 or t >= .80): m, hal = _lg[f'd{i}']; img = img * (1 - m) + (LIME * m) + LIME * hal * (1 - m)
    return img * ex

# ---- words
FN = {w: f'{A}/orb/o{w}.ttf' for w in (500, 600, 700)}; _f = {}
def font(w, px):
    if (w, px) not in _f: _f[w, px] = ImageFont.truetype(FN[w], px)
    return _f[w, px]
_w = {}
def word(s, w, px):
    if (s, w, px) not in _w:
        f = font(w, px); l, t, r, b = f.getbbox(s); p = int(px * .6); im = Image.new('L', (int(f.getlength(s)) + 2 * p, int(px * 1.5) + 2 * p)); ImageDraw.Draw(im).text((p, p), s, fill=255, font=f); _w[s, w, px] = (np.array(im, np.float32) / 255, p, f.getlength(s))
    return _w[s, w, px]
def stamp(cov, s, w, px, x, y, a, blur=0, track=None):
    g, p, adv = word(s, w, px); 
    if blur > .5: g = cv2.GaussianBlur(g, (0, 0), blur)
    X, Y = x - p, y - p - px * .62; ix, iy = math.floor(X), math.floor(Y); g = cv2.warpAffine(g, np.float32([[1, 0, X - ix], [0, 1, Y - iy]]), (g.shape[1] + 1, g.shape[0] + 1))
    x0, y0, x1, y1 = max(0, ix), max(0, iy), min(W, ix + g.shape[1]), min(H, iy + g.shape[0])
    if x1 > x0 and y1 > y0: v = cov[y0:y1, x0:x1]; np.maximum(v, g[y0 - iy:y1 - iy, x0 - ix:x1 - ix] * a, out=v)
CH = []
for li, i0, i1, big in WORDS:
    raw = VOI[li]['t'].split(); T0 = VO[li]; w = [(raw[i], T0 + VOI[li]['w'][i][1]) for i in range(i0, i1)]
    CH.append([li, w, big, w[0][1], None])
for i, c in enumerate(CH): c[4] = CH[i + 1][3] if i + 1 < len(CH) and CH[i + 1][0] == c[0] else VO[c[0]] + VOI[c[0]]['d'] + (.22 if c[2] else .12)
for c in CH:
    nx = [v for v in VO if v > c[3]]; c[4] = min(c[4], (nx[0] if nx else LOGO) - .04)
    if c[2] == 'L': c[4] = CH[CH.index(c) + 1][4]
    if c[2] in ('L', 'R') and c[0] == 5: c[4] = 15.25
    if c[2] in ('L', 'R') and c[0] == 8: c[4] = LOGO
def words(img, t):
    cov = None
    for li, ws, big, a, b in CH:
        if not (a <= t < b): continue
        cov = np.zeros((H, W), np.float32) if cov is None else cov; out = 1 - ss((t - b + .10) / .10) if b - a > .3 and not any(c[3] == b for c in CH) else 1
        if big in ('L', 'R'):
            px, w = int((104 if not PV else 92) * U), 700; rows = [ws] if PV or len(ws) == 1 else [ws[:-1], ws[-1:]]; sx = -1 if big == 'L' else 1
            for ri, row in enumerate(rows):
                gap = px * .28; tot = sum(word(q, w, px)[2] for q, _ in row) + gap * (len(row) - 1); x = CX + sx * W * .362 - tot / 2 if not PV else CX - tot / 2; y = CY + (ri - (len(rows) - 1) / 2) * px * 1.12 if not PV else CY + sx * R0 * 1.72
                for q, at in row:
                    k = (t - at) / .13
                    if k >= 0: stamp(cov, q, w, px, x, y, min(1, .35 + k), (1 - eo(k)) * px * .30)
                    x += word(q, w, px)[2] + gap
            continue
        if big: px, w = int((230 if not PV else 210) * U), 700
        else: px, w = int((76 if not PV else 78) * U), 600
        rows = [ws]
        if PV and len(ws) > 3: rows = [ws[:3], ws[3:]]
        if PV and big == 0 and len(ws) == 3 and sum(len(q[0]) for q in ws) > 15: rows = [ws[:2], ws[2:]]
        y = CY
        for ri, row in enumerate(rows):
            gap = px * (.62 if big == 0 else .30); tot = sum(word(q, w, px)[2] for q, _ in row) + gap * (len(row) - 1); x = CX - tot / 2; yy_ = y + (ri - (len(rows) - 1) / 2) * px * 1.35
            fit = min(1, W * .9 / tot)
            for q, at in row:
                k = (t - at) / .13
                if k >= 0:
                    stamp(cov, q, w, int(px * fit), x, yy_, min(1, .35 + k) * out, (1 - eo(k)) * px * .30)
                x += word(q, w, px)[2] + gap
    if cov is None: return img
    k = 4; sm = cv2.resize(cov, (W // k, H // k), interpolation=cv2.INTER_AREA); dark = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 26 * U / k), (W, H)); hal = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 14 * U / k), (W, H))
    img = img * (1 - np.clip(dark * 1.45, 0, .74))[..., None]; img = img + hal[..., None] * .10; c = cov[..., None]; return img * (1 - c) + c

def shot_at(t):
    i = 0
    for j, s in enumerate(E):
        if s[0] <= t + 1e-6: i = j
    return i
def frame(fi):
    t = fi / FPS; i = shot_at(t); t0, n, size, o = E[i]; T = (E[i + 1][0] if i + 1 < len(E) else END) - t0; lt = t - t0
    v = max(abs(o.get('spin', 0)), abs(o.get('rot', 0)) * 2.0, abs(o.get('push', 0)) * 120); N = 1 if n in ('page', 'logo') or 'step' in o else 5 if v > 250 else 3 if v > 40 else 1
    acc = 0
    for q in range(N):
        z = lt + (q / N) * .6 / FPS
        if n == 'page': im = page_shot(o, z, T)
        elif n == 'logo': im = logo_shot(z)
        else: im = picture(n, size * (1 + .05 * (1 - eo(z / .16))), o, z, 1 / FPS)
        acc = acc + im
    img = acc / N; first = round(lt * FPS)
    if n != 'logo':
        g = img.mean(2, keepdims=True); img = g + (img - g) * .92; img = np.clip(img, 0, None); img = img * (1 + .45 * math.exp(-lt * 38)) if T > .1 else img
    if o.get('neg', 0) > first: g = np.clip(img.mean(2, keepdims=True) * 1.15, 0, 1); img = LIME * (1 - g) + INK * g
    k = 4; b = 0 if n == 'logo' and lt > .5 else cv2.GaussianBlur(cv2.resize(np.clip(img - .62, 0, 1.2).astype(np.float32), (W // k, H // k), interpolation=cv2.INTER_AREA), (0, 0), 22 * U / k); img = img + (cv2.resize(b, (W, H)) * .55 if np.ndim(b) else 0)
    img = img * VIG[..., None] if n != 'logo' and not o.get('neg') else img
    if n not in ('page', 'logo'): img = np.clip(img, 0, 1.4); img = img / (1 + .16 * img ** 2); img = img * (.80 + .22 * img)
    if 11.92 <= t < 12.0: img = img * .0 + 1
    img = words(img.astype(np.float32), t); img = img + (GR[fi * 5 % 6] * (.020 if n != 'logo' else .010))[..., None]
    if t > END - .45: img = img * (1 - ss((t - END + .45) / .40))
    if n == 'logo': img = tag(img, lt)
    return (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
def tag(img, t):
    cov = np.zeros((H, W), np.float32)
    for s, w, px, y, at in (('An honest second opinion.', 500, 66, (.150 if not PV else .085), 1.95), ('drcv.ai', 700, 66, (.255 if not PV else .140), 2.45)):
        k = (t - at) / .4
        if k > 0: p = int(px * U); stamp(cov, s, w, p, CX - word(s, w, p)[2] / 2, CY + y * H + (1 - eo(k)) * 14 * U, ss(k), (1 - eo(k)) * 8 * U)
    if t > END - LOGO - .45: cov *= 1 - ss((t - (END - LOGO) + .45) / .40)
    c = cov[..., None]; return img * (1 - c) + c * .97

if OUT.startswith('frames:'):
    for s in OUT[7:].split(','): cv2.imwrite(f'{sys.argv[6]}/{float(s):06.2f}.jpg', frame(round(float(s) * FPS))[..., ::-1], [1, 90])
else:
    a, b = (int(x) for x in sys.argv[6:8]) if len(sys.argv) > 7 else (0, int(END * FPS)); q = os.environ.get('CRF', '14')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-threads', '1', '-crf', q, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', OUT], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); sys.exit(p.wait())
