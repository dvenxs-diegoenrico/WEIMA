"""Vectoriza el wordmark WEIMA por letra (W, E, I, M, A, estrella, TM) a SVG.
uso: python3 logo_svg.py 06-logo-principal.jpg salida.svg
Cada letra queda como <path id="l-w"> etc., para animar la W y la M en el sitio.
"""
import sys, numpy as np, potrace
from PIL import Image
from scipy import ndimage as nd
src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(float)
border = np.concatenate([im[:8].reshape(-1,3), im[-8:].reshape(-1,3), im[:, :8].reshape(-1,3), im[:, -8:].reshape(-1,3)])
paper = np.median(border, 0)
d = np.linalg.norm(im - paper, axis=-1)
ink = d > 90
R, B = im[..., 0], im[..., 2]
red = ink & ((R - B) > 40)
blue = ink & ~red
def clean(m, s=1.6):
    m = nd.binary_fill_holes(m)
    m = nd.gaussian_filter(m.astype(float), s) > 0.5
    return nd.binary_fill_holes(m)
def trace(m):
    p = potrace.Bitmap(~m).trace(turdsize=30, alphamax=1.0, opticurve=True, opttolerance=0.3)
    o = []
    for c in p:
        o.append(f'M{c.start_point.x:.1f} {c.start_point.y:.1f}')
        for s in c:
            if s.is_corner: o.append(f'L{s.c.x:.1f} {s.c.y:.1f}L{s.end_point.x:.1f} {s.end_point.y:.1f}')
            else: o.append(f'C{s.c1.x:.1f} {s.c1.y:.1f} {s.c2.x:.1f} {s.c2.y:.1f} {s.end_point.x:.1f} {s.end_point.y:.1f}')
        o.append('Z')
    return ''.join(o)
blue, red = clean(blue), clean(red, 1.0)
lab, n = nd.label(blue)
objs = nd.find_objects(lab)
sizes = nd.sum(blue, lab, range(1, n + 1))
comps = [(objs[i][1].start, i + 1, sizes[i]) for i in range(n) if sizes[i] > 150]
comps.sort()
big = [c for c in comps if c[2] > 5000]
small = [c for c in comps if c[2] <= 5000]
names = ['w', 'e', 'i', 'm', 'a']
assert len(big) == 5, [c[2] for c in comps]
ys, xs = np.nonzero(blue | red)
pad = 4
x0, y0 = xs.min() - pad, ys.min() - pad
W, H = xs.max() - x0 + pad, ys.max() - y0 + pad
paths = []
for (x, k, s), nm in zip(big, names):
    paths.append(f'<path id="l-{nm}" d="{trace(lab == k)}"/>')
tm = np.isin(lab, [k for _, k, _ in small])
paths.append(f'<path id="l-tm" d="{trace(tm)}"/>')
paths.append(f'<path id="l-star" class="star" d="{trace(red)}"/>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {W} {H}" role="img" aria-label="WEIMA">'
       f'<g fill="currentColor">{"".join(paths)}</g></svg>\n')
open(out, 'w').write(svg)
print('ok', W, H, 'blue comps', len(comps))
