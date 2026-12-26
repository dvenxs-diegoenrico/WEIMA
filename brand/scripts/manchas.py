"""Vectoriza las manchas Weima-sudadera de la hoja de Canva a SVG.
uso: python3 manchas.py rgb.png mascara.png carpeta_salida
"""
import sys, numpy as np, potrace
from PIL import Image
from scipy import ndimage as nd
rgb_p, mask_p, out = sys.argv[1:4]
rgb = np.array(Image.open(rgb_p).convert('RGB')).astype(float)
alpha = np.array(Image.open(mask_p).convert('L')).astype(float)
R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
ink = (alpha > 128) & (B - R > 60)
# quitar la textura de impresión: tapar huecos y suavizar la orilla
ink = nd.binary_fill_holes(ink)
soft = nd.gaussian_filter(ink.astype(float), 2.2)
ink = nd.binary_fill_holes(soft > 0.5)
lab, n = nd.label(ink)
sizes = nd.sum(ink, lab, range(1, n + 1))
keep = 1 + np.argsort(sizes)[::-1][:12]
objs = nd.find_objects(lab)
items = []
for k in keep:
    sl = objs[k - 1]
    items.append(((sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2, k, sl))
# ordenar por filas (3) y columnas (4)
items.sort(key=lambda t: t[0])
rows = [sorted(items[i:i + 4], key=lambda t: t[1]) for i in range(0, 12, 4)]
COB = '#0047BB'
sheet_paths = []
for r, row in enumerate(rows):
    for c, (_, _, k, sl) in enumerate(row):
        pad = 6
        y0, y1 = max(sl[0].start - pad, 0), sl[0].stop + pad
        x0, x1 = max(sl[1].start - pad, 0), sl[1].stop + pad
        m = lab[y0:y1, x0:x1] == k
        bmp = potrace.Bitmap(~m)
        path = bmp.trace(turdsize=20, alphamax=1.0, opticurve=True, opttolerance=0.4)
        d = []
        for curve in path:
            d.append(f'M{curve.start_point.x:.1f} {curve.start_point.y:.1f}')
            for seg in curve:
                if seg.is_corner:
                    d.append(f'L{seg.c.x:.1f} {seg.c.y:.1f}L{seg.end_point.x:.1f} {seg.end_point.y:.1f}')
                else:
                    d.append(f'C{seg.c1.x:.1f} {seg.c1.y:.1f} {seg.c2.x:.1f} {seg.c2.y:.1f} {seg.end_point.x:.1f} {seg.end_point.y:.1f}')
            d.append('Z')
        dstr = ''.join(d)
        h, w = m.shape
        name = f'mancha-{r * 4 + c + 1:02d}'
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
               f'<title>WEIMA {name}</title><path fill="currentColor" fill-rule="evenodd" d="{dstr}"/></svg>\n')
        open(f'{out}/{name}.svg', 'w').write(svg)
        sheet_paths.append((x0, y0, dstr))
H, W = lab.shape
sheet = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
         f'<rect width="100%" height="100%" fill="#F2EBDD"/>'
         + ''.join(f'<path transform="translate({x} {y})" fill="{COB}" fill-rule="evenodd" d="{d}"/>' for x, y, d in sheet_paths)
         + '</svg>\n')
open(f'{out}/hoja-manchas.svg', 'w').write(sheet)
print('ok', len(sheet_paths))
