import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGBA')).astype(float)
a = im[..., 3]
# separar figuras por columnas con alfa
cols = (a > 40).sum(0) > 3
lab, n = nd.label(cols)
spans = [(sl[0].start, sl[0].stop) for sl in nd.find_objects(lab) if sl[0].stop - sl[0].start > 80]
assert len(spans) == 6, spans
figs = []
for x0, x1 in spans:
    sub = im[:, x0:x1]
    ys = np.nonzero((sub[..., 3] > 40).any(1))[0]
    sub = sub[ys.min():ys.max()+1]
    # limpiar islas chicas (texto de etiquetas, polvo)
    m = sub[..., 3] > 20
    l2, k = nd.label(m)
    if k > 1:
        sizes = nd.sum(m, l2, range(1, k+1))
        keep = np.isin(l2, 1 + np.nonzero(sizes > 0.02 * sizes.max())[0])
        sub[..., 3] *= nd.binary_dilation(keep, iterations=2)
    figs.append(sub)
front, q_front, prof_l, prof_r, back, q_back = figs
mir = lambda f: f[:, ::-1]
order = [front, q_front, prof_l, q_back, back, mir(q_back), mir(prof_l), mir(q_front)]
FW, FH, BASE = 440, 600, 588
H = max(f.shape[0] for f in figs)
scale = 560 / H
sheet = np.zeros((FH, FW*8, 4))
for i, f in enumerate(order):
    img = Image.fromarray(f.clip(0,255).astype(np.uint8), 'RGBA')
    # premultiplicar para escalar sin halos
    w, h = round(img.width*scale), round(img.height*scale)
    arr = np.array(img).astype(float)
    pm = arr.copy(); pm[..., :3] *= arr[..., 3:4]/255
    pm_img = Image.fromarray(pm.clip(0,255).astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS)
    r = np.array(pm_img).astype(float)
    al = r[..., 3:4]
    r[..., :3] = np.where(al > 0, r[..., :3] * 255 / np.maximum(al, 1), 0)
    # centrar por el cuerpo (franja de short/sudadera), no por la caja: evita brincos
    band = r[int(h*0.55):int(h*0.80), :, 3] > 100
    xs = np.nonzero(band.any(0))[0]
    cx = (xs.min() + xs.max()) / 2
    ox = int(round(i*FW + FW/2 - cx)); oy = BASE - h
    x0, x1 = max(ox, i*FW), min(ox+w, (i+1)*FW)
    sheet[oy:oy+h, x0:x1] = r[:, x0-ox:x1-ox]
# descontaminar orilla: color del interior opaco
al = sheet[..., 3]
interior = al >= 250
_, (iy, ix) = nd.distance_transform_edt(~interior, return_indices=True)
edge = (al > 0) & ~interior
sheet[..., :3] = np.where(edge[..., None], sheet[iy, ix, :3], sheet[..., :3])
sheet[al < 6] = 0
Image.fromarray(sheet.clip(0,255).astype(np.uint8), 'RGBA').save(out, quality=88, method=6, alpha_quality=100)
print('scale', scale, 'spans', spans)
