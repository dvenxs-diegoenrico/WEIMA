"""Genera los puntos para animar W y M del wordmark hacia manchas.
uso: python3 morph.py 06-logo-principal.jpg hoja_rgb.png hoja_mascara.png salida.js
Cada forma se muestrea a N puntos con el mismo inicio y sentido, para interpolar en JS.
"""
import sys, json, numpy as np, potrace
from PIL import Image
from scipy import ndimage as nd
logo_p, sh_rgb, sh_mask, out = sys.argv[1:5]
N = 240
def clean(m, s=1.6):
    m = nd.binary_fill_holes(m); m = nd.gaussian_filter(m.astype(float), s) > 0.5
    return nd.binary_fill_holes(m)
def outline(m):
    p = potrace.Bitmap(~m).trace(turdsize=30, alphamax=1.0, opticurve=True, opttolerance=0.3)
    c = max(p, key=lambda c: len(list(c)))
    pts = [np.array([c.start_point.x, c.start_point.y])]
    for s in c:
        p0 = pts[-1]
        if s.is_corner:
            for q in (s.c, s.end_point):
                q = np.array([q.x, q.y])
                for t in np.linspace(0, 1, 12)[1:]: pts.append(p0 + (q - p0) * t)
                p0 = pts[-1]
        else:
            c1, c2, e = (np.array([v.x, v.y]) for v in (s.c1, s.c2, s.end_point))
            for t in np.linspace(0, 1, 24)[1:]:
                pts.append((1-t)**3*p0 + 3*(1-t)**2*t*c1 + 3*(1-t)*t**2*c2 + t**3*e)
    P = np.array(pts)
    # sentido horario consistente (área con signo)
    a = np.sum(P[:-1, 0]*P[1:, 1] - P[1:, 0]*P[:-1, 1])
    if a < 0: P = P[::-1]
    # inicio: punto más abajo-izquierda
    i = np.argmax(P[:, 1] * 1.0 - P[:, 0] * 0.6)
    P = np.roll(P, -i, 0)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]
    t = np.linspace(0, seg[-1], N, endpoint=False)
    Q = np.vstack([P, P[:1]])
    return np.c_[np.interp(t, seg, Q[:, 0]), np.interp(t, seg, Q[:, 1])]
# letras
im = np.array(Image.open(logo_p).convert('RGB')).astype(float)
border = np.concatenate([im[:8].reshape(-1,3), im[-8:].reshape(-1,3)])
d = np.linalg.norm(im - np.median(border, 0), axis=-1)
R, B = im[..., 0], im[..., 2]
blue = clean((d > 90) & ~((R - B) > 40))
lab, n = nd.label(blue); objs = nd.find_objects(lab)
sizes = nd.sum(blue, lab, range(1, n + 1))
big = sorted([(objs[i][1].start, i + 1) for i in range(n) if sizes[i] > 5000])
W = outline(lab == big[0][1]); M = outline(lab == big[3][1])
# manchas
rgb = np.array(Image.open(sh_rgb).convert('RGB')).astype(float)
al = np.array(Image.open(sh_mask).convert('L')).astype(float)
ink = clean((al > 128) & (rgb[..., 2] - rgb[..., 0] > 60), 2.2)
ml, mn = nd.label(ink); ms = nd.sum(ink, ml, range(1, mn + 1))
keep = 1 + np.argsort(ms)[::-1][:12]; mo = nd.find_objects(ml)
it = sorted([((mo[k-1][0].start+mo[k-1][0].stop)/2, (mo[k-1][1].start+mo[k-1][1].stop)/2, k) for k in keep])
rows = [sorted(it[i:i+4], key=lambda t: t[1]) for i in range(0, 12, 4)]
num = {r*4+c+1: k for r, row in enumerate(rows) for c, (_, _, k) in enumerate(row)}
def fit(mask_k, letter, grow=1.18, lift=1.12, flip=False):
    m = ml == mask_k
    P = outline(np.flipud(m) if flip else m)
    lx0, ly0 = letter.min(0); lx1, ly1 = letter.max(0)
    px0, py0 = P.min(0); px1, py1 = P.max(0)
    w = (lx1 - lx0) * grow; h = (ly1 - ly0) * lift
    s = min(w / (px1 - px0), h / (py1 - py0))
    cx = (lx0 + lx1) / 2
    X = (P[:, 0] - (px0 + px1) / 2) * s + cx
    Y = (P[:, 1] - py1) * s + ly1
    return np.c_[X, Y]
# la M es la mancha tal cual; la W es la misma mancha volteada en vertical
Wm = fit(num[6], W, grow=1.18, flip=True); Mm = fit(num[6], M)
r = lambda A: [round(float(v), 1) for v in A.ravel()]
js = 'export const MORPH = ' + json.dumps({'w': [r(W), r(Wm)], 'm': [r(M), r(Mm)]}) + ';\n'
open(out, 'w').write(js)
print('ok', len(js))
