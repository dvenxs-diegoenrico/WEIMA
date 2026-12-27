import numpy as np, sys
from PIL import Image
sp = np.array(Image.open('/home/user/WEIMA/prototipo/assets/img/turn.webp').convert('RGBA')).astype(int)
FW = sp.shape[1] // 8
PAL = {0: (140, 130, 121), 1: (226, 214, 192), 2: (38, 56, 120), 3: (24, 26, 30), 4: (236, 234, 228), 5: (200, 16, 46), 6: (241, 180, 52)}
# 0 perro, 1 capucha, 2 azul, 3 tinta, 4 blanco, 5 rojo, 6 ámbar
def seg(f):
    im = sp[:, f * FW:(f + 1) * FW]; r, g, b, a = [im[..., i] for i in range(4)]
    mx = im[..., :3].max(-1); mn = im[..., :3].min(-1); L = (r + g + b) / 3
    lab = np.full(r.shape, -1)
    ys, xs = np.nonzero(a > 128); top, bot = ys.min(), ys.max(); z = (bot - np.arange(r.shape[0]))[:, None] / (bot - top) + 0 * r
    warm = (r - b)
    A = a > 128; head = z > .52
    lab[A & head & (L < 122) & (mx >= 60)] = 0
    lab[A & (L > 168) & (warm > 18) & (z > .2)] = 1
    lab[(a > 128) & (b > r + 18) & (b > g + 5)] = 2
    lab[(a > 128) & (((mx < 60) & (z < .3)) | ((mx < 38) & head))] = 3
    lab[(a > 128) & (z < .1) & (mn > 150)] = 4
    lab[(a > 128) & (r > g + 60) & (r > b + 50)] = 5
    lab[(a > 128) & (z > .55) & (r > 150) & (r - b > 90) & (g > 90)] = 6
    return lab
if __name__ == '__main__':
    out = []
    for f in range(8):
        lab = seg(f); c = np.zeros(lab.shape + (3,), np.uint8) + np.array([0, 71, 187], np.uint8)
        for k, v in PAL.items(): c[lab == k] = v
        out.append(c)
    Image.fromarray(np.concatenate(out, 1)).resize((8 * FW // 2, 300)).save('r/seg2d.png')
