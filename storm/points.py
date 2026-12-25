"""Where each sheet sits when the storm becomes the wordmark. Writes x y kind (0 paper, 1 left pupil, 2 right pupil)."""
import re, sys, subprocess, numpy as np
from PIL import Image
out = sys.argv[1]
logo = open('../relaunch/logo.js').read().split('window.SCOUT')[0]
paths = re.findall(r'<path fill="currentColor"(?: fill-rule="evenodd")? d="(.*?)"', logo)
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -80 395 86" width="3950" height="860"><rect x="0" y="-80" width="395" height="86" fill="#fff"/>' + ''.join(f'<path fill-rule="evenodd" d="{p}"/>' for p in paths) + '</svg>'
open(out + '/logo.html', 'w').write('<body style="margin:0">' + svg)
subprocess.run(['node', '-e', f"const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:3950,height:860}}}});await p.goto('file://{out}/logo.html');await p.screenshot({{path:'{out}/logo.png'}});await b.close()}})()"], check=True)
m = np.array(Image.open(out + '/logo.png').convert('L')) < 128
rng = np.random.default_rng(3); area = m.sum() / 100
N = int(sys.argv[2]); per = area / N * 1.0; dx = np.sqrt(per * 2 / np.sqrt(3)); dy = dx * np.sqrt(3) / 2
P = []
for r, y in enumerate(np.arange(0, 86, dy)):
    for x in np.arange((r % 2) * dx / 2, 395, dx):
        a, b = x + rng.normal(0, dx * .13), y + rng.normal(0, dx * .13); i, j = int(b * 10), int(a * 10)
        if 0 <= i < 860 and 0 <= j < 3950 and m[i, j]: P.append((a, b - 80, 0))
for kind, cx, cy, r, d in ((1, 49.5, -37.5, 13, dx * .8), (2, 136, -50.5, 9, dx * .8)):
    for y in np.arange(-r, r + .01, d * .866):
        for x in np.arange(-r, r + .01, d):
            x2 = x + (d / 2 if int(round((y + r) / (d * .866))) % 2 else 0)
            if x2 * x2 + y * y <= r * r: P.append((cx + x2 + rng.normal(0, .05), cy + y, kind))
P = np.array(P, 'f'); rng.shuffle(P); P.tofile(out + '/points.raw'); print('sheets', len(P), 'spacing', round(dx, 3), 'pupil', int((P[:, 2] == 1).sum()), int((P[:, 2] == 2).sum()))
