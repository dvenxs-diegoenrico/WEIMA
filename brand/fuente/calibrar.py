"""Busca el inflado y el redondeo que mejor reproducen las letras del logo.
uso: python3 calibrar.py BowlbyOne-Regular.ttf 06-logo-principal.jpg
"""
import sys, itertools, numpy as np, freetype
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, __import__('os').path.dirname(__file__))
from glifos import raster, puff, PX_EM
face = freetype.Face(sys.argv[1])
im = np.array(Image.open(sys.argv[2]).convert('RGB')).astype(float)
border = np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3)])
d = np.linalg.norm(im - np.median(border, 0), axis=-1)
blue = (d > 90) & ~((im[..., 0] - im[..., 2]) > 40)
blue = nd.gaussian_filter(nd.binary_fill_holes(blue).astype(float), 1.2) > .5
lab, n = nd.label(blue); objs = nd.find_objects(lab); sz = nd.sum(blue, lab, range(1, n + 1))
letters = sorted([(objs[i][1].start, i + 1) for i in range(n) if sz[i] > 5000])
logo = {c: (lab == k)[objs[k - 1]] for c, (_, k) in zip('WEIMA', letters)}
def iou(a, b):
    # escala b a la altura de a, alinea por centro de masa
    s = a.shape[0] / b.shape[0]
    b2 = nd.zoom(b.astype(float), s, order=1) > .5
    H = max(a.shape[0], b2.shape[0]) + 20; W = max(a.shape[1], b2.shape[1]) + 20
    A = np.zeros((H, W), bool); B = np.zeros((H, W), bool)
    ca = nd.center_of_mass(a); cb = nd.center_of_mass(b2)
    A[10:10 + a.shape[0], 10:10 + a.shape[1]] = a
    oy, ox = int(round(10 + ca[0] - cb[0])), int(round(10 + ca[1] - cb[1]))
    oy = max(0, min(H - b2.shape[0], oy)); ox = max(0, min(W - b2.shape[1], ox))
    B[oy:oy + b2.shape[0], ox:ox + b2.shape[1]] = b2
    return (A & B).sum() / (A | B).sum()
base = {c: raster(face, c)[0] for c in 'WEIMA'}
def crop(m):
    ys, xs = np.nonzero(m); return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
best = []
for off, rad in itertools.product([20, 25, 30, 35], [36, 44, 52, 60]):
    sc = np.mean([iou(logo[c], crop(puff(base[c], off, rad)[0])) for c in 'WEIMA'])
    best.append((sc, off, rad))
best.sort(reverse=True)
print('original', round(np.mean([iou(logo[c], crop(base[c])) for c in 'WEIMA']), 4))
for b in best[:6]: print(round(b[0], 4), 'offset', b[1], 'radio', b[2])
