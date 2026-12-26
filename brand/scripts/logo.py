import sys, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(float)
h, w, _ = im.shape
# paper color: median of border pixels
border = np.concatenate([im[:8].reshape(-1,3), im[-8:].reshape(-1,3), im[:, :8].reshape(-1,3), im[:, -8:].reshape(-1,3)])
paper = np.median(border, 0)
d = np.linalg.norm(im - paper, axis=-1)
alpha = np.clip((d - 40) / (150 - 40), 0, 1)
R, G, B = im[...,0], im[...,1], im[...,2]
is_red = (R - B) > 40
# drop isolated paper specks: keep alpha as-is (texture), but kill faint noise
alpha[alpha < 0.08] = 0
# tapar basuritas del papel dentro de las letras (huecos chicos)
from scipy import ndimage as nd
holes = (alpha < 0.5)
lab, n = nd.label(holes)
sizes = nd.sum(holes, lab, range(1, n+1))
small = np.isin(lab, 1 + np.nonzero(sizes < 60)[0])
alpha[small] = 1.0
# crop to content with padding
ys, xs = np.nonzero(alpha > 0.3)
pad = 12
y0, y1 = max(ys.min()-pad, 0), min(ys.max()+pad, h)
x0, x1 = max(xs.min()-pad, 0), min(xs.max()+pad, w)
alpha, is_red = alpha[y0:y1, x0:x1], is_red[y0:y1, x0:x1]
def make(letter, star, name):
    rgb = np.where(is_red[..., None], np.array(star), np.array(letter)).astype(np.uint8)
    a = (alpha * 255).astype(np.uint8)
    Image.fromarray(np.dstack([rgb, a]), 'RGBA').save(f'{out}/{name}.webp', lossless=True, quality=100, method=6)
    Image.fromarray(np.dstack([rgb, a]), 'RGBA').save(f'{out}/{name}.png', optimize=True)
COB, CRE, INK, RED, PLA = (0,71,187), (242,235,221), (16,24,32), (200,16,46), (215,210,203)
make(COB, RED, 'logo-cobalto')
make(CRE, RED, 'logo-crema')
make(PLA, RED, 'logo-plata')
make(INK, INK, 'logo-tinta')
print('paper', paper, 'size', alpha.shape)
