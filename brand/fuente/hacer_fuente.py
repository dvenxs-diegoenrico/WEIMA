"""Genera Weima Display a partir de Bowlby One (OFL) y del logo de WEIMA.

uso: python3 hacer_fuente.py BowlbyOne-Regular.ttf 06-logo-principal.jpg ../img/manchas salida/

- Todo el alfabeto se infla y se redondea con los parámetros calibrados contra el logo (calibrar.py)
  y se le da una orilla irregular leve, de corte a mano.
- ss02 «Logo» cambia W, E, I, M y A por las letras del logo, trazadas.
- ss01 «Manchas» cambia la W y la M por la mancha (Weima / sudadera): la M es la mancha, la W la misma mancha volteada en vertical.
- U+2605 ★ es la estrella del logo; U+E000 es la mancha sola.
Licencia: SIL OFL 1.1, igual que la fuente base. No usa el nombre reservado «Bowlby».
"""
import sys, os, re, numpy as np, freetype, potrace
from PIL import Image
from scipy import ndimage as nd
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glifos import raster, puff, K

src, logo_p, manchas_dir, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
# px a 1024 px/em. Mayúsculas más infladas (cerca del logo, ver calibrar.py);
# minúsculas, números y signos menos, para que las aberturas angostas de la base no se cierren.
CAPS = dict(offset=10, radius=28, noise=1.5)
REST = dict(offset=6, radius=22, noise=1.5)
OFFSET = CAPS['offset']

font = TTFont(src)
face = freetype.Face(src)
order = font.getGlyphOrder()
glyf, hmtx = font['glyf'], font['hmtx']


def trace_into(pen, mask, to_units):
    """Traza una máscara con potrace y la dibuja en pen. to_units(x, y) -> (u, v)."""
    p = potrace.Bitmap(~mask).trace(turdsize=20, alphamax=1.0, opticurve=True, opttolerance=0.25)
    for c in p:
        pen.moveTo(to_units(c.start_point.x, c.start_point.y))
        for s in c:
            if s.is_corner:
                pen.lineTo(to_units(s.c.x, s.c.y)); pen.lineTo(to_units(s.end_point.x, s.end_point.y))
            else:
                pen.curveTo(to_units(s.c1.x, s.c1.y), to_units(s.c2.x, s.c2.y), to_units(s.end_point.x, s.end_point.y))
        pen.closePath()


def build(draw):
    """Dibuja con draw(pen) en cúbicas, pasa a cuadráticas y deja el contorno exterior en sentido horario."""
    # contornos normalizados: lo que está dentro de otro contorno es hueco (par-impar)
    import pathops
    path = pathops.Path(); draw(path.getPen())
    path.fillType = pathops.FillType.EVEN_ODD
    path.simplify(fix_winding=True)
    def make(reverse):
        tt = TTGlyphPen(None)
        path.draw(Cu2QuPen(ReverseContourPen(tt) if reverse else tt, max_err=1.0))
        return tt.glyph()
    g = make(False)
    ap = AreaPen(); g.draw(ap, glyf)
    return make(True) if ap.value > 0 else g


def gn_upper(name, uni):
    cp = uni.get(name)
    return cp is not None and chr(cp).isupper()


def set_glyph(name, g, lsb_pad, rsb_pad):
    g.recalcBounds(glyf)
    xmin = g.xMin if hasattr(g, 'xMin') and g.numberOfContours else 0
    xmax = g.xMax if g.numberOfContours else 0
    # mover para que el margen izquierdo sea lsb_pad
    if g.numberOfContours:
        dx = lsb_pad - xmin
        g.coordinates.translate((dx, 0)); g.recalcBounds(glyf)
        adv = int(round(g.xMax + rsb_pad))
    else:
        adv = hmtx[name][0]
    glyf[name] = g
    hmtx[name] = (adv, g.xMin if g.numberOfContours else 0)


# ---------- 1. alfabeto inflado ----------
done = 0
uni = {}
for cp, gn in font.getBestCmap().items(): uni.setdefault(gn, cp)
# métricas originales antes de tocar nada (los compuestos dependen de otros glifos)
orig = {}
for gn in order:
    g0 = glyf[gn]
    if g0.numberOfContours:
        g0.recalcBounds(glyf); orig[gn] = (hmtx[gn][0], hmtx[gn][1], g0.xMax - g0.xMin)
    else:
        orig[gn] = (hmtx[gn][0], hmtx[gn][1], None)
for gid, name in enumerate(order):
    old_adv, old_lsb = hmtx[name]
    mask, left, top, _ = raster(face, gid, by_index=True)
    if mask.size == 0 or not mask.any():
        continue
    prm = CAPS if gn_upper(name, uni) else REST
    m, pad = puff(mask, prm['offset'], prm['radius'], prm['noise'], seed=gid)
    def to_units(x, y, pad=pad, left=left, top=top):
        return ((x - pad + left) / K, (top - (y - pad)) / K)
    g = build(lambda pen: trace_into(pen, m, to_units))
    # márgenes: los originales menos parte de lo que creció la letra
    old_adv, old_lsb, old_w = orig[name]
    grow = prm['offset'] / K
    old_rsb = old_adv - old_lsb - old_w if old_w is not None else 40
    set_glyph(name, g, max(16, old_lsb - grow * .45), max(16, old_rsb - grow * .45))
    done += 1

# ---------- 2. W E I M A del logo ----------
im = np.array(Image.open(logo_p).convert('RGB')).astype(float)
border = np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3)])
d = np.linalg.norm(im - np.median(border, 0), axis=-1)
red = (d > 90) & ((im[..., 0] - im[..., 2]) > 40)
blue = (d > 90) & ~red
def fill_small(mm, max_px=400):
    holes = nd.binary_fill_holes(mm) & ~mm
    lab_h, nh = nd.label(holes)
    if nh:
        szh = nd.sum(holes, lab_h, range(1, nh + 1))
        mm = mm | np.isin(lab_h, 1 + np.nonzero(szh < max_px)[0])
    return mm
def clean(mm, s):
    # tapa solo las motas del papel; las contraformas (la de la A) se quedan
    mm = fill_small(mm); mm = nd.gaussian_filter(mm.astype(float), s) > .5
    return fill_small(mm)
blue, red = clean(blue, 1.6), clean(red, 1.0)
lab, n = nd.label(blue); objs = nd.find_objects(lab); sz = nd.sum(blue, lab, range(1, n + 1))
letters = sorted([(objs[i][1].start, i + 1) for i in range(n) if sz[i] > 5000])
logo_glyphs = {}
# altura de referencia: la H inflada
glyf['H'].recalcBounds(glyf)
H_top, H_bot = glyf['H'].yMax, glyf['H'].yMin
for ch, (_, k) in zip('WEIMA', letters):
    sl = objs[k - 1]
    mm = (lab == k)[sl]
    hpx = mm.shape[0]
    s = (H_top - H_bot) / hpx
    pad = 4
    mm = np.pad(mm, pad)
    g = build(lambda pen: trace_into(pen, mm, lambda x, y: ((x - pad) * s, H_bot + (hpx - (y - pad)) * s)))
    logo_glyphs[ch + '.logo'] = (g, 40, 40)

# estrella del logo en U+2605
ys, xs = np.nonzero(red)
st = red[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
s_st = 760 / st.shape[0]
st = np.pad(st, 4)
gstar = build(lambda pen: trace_into(pen, st, lambda x, y: ((x - 4) * s_st, 1520 - (y - 4) * s_st)))


def svg_glyph(path_file, box, flip=False):
    """Dibuja una mancha SVG ajustada a box=(x0, y0, x1, y1) en unidades, apoyada abajo.
    flip=True la voltea en vertical (así es la W)."""
    t = open(path_file).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', t).group(1).split()]
    dd = re.search(r' d="([^"]+)"', t).group(1)
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / vb[2], (y1 - y0) / vb[3])
    cx = (x0 + x1) / 2
    # SVG y hacia abajo -> fuente y hacia arriba
    tr = (s, 0, 0, s, cx - vb[2] * s / 2, y0) if flip else (s, 0, 0, -s, cx - vb[2] * s / 2, y0 + vb[3] * s)
    return build(lambda pen: parse_path(dd, TransformPen(pen, tr)))


def box_of(name, grow_w=1.06, grow_h=1.12):
    g = glyf[name]; g.recalcBounds(glyf)
    w = (g.xMax - g.xMin) * grow_w; h = (g.yMax - g.yMin) * grow_h
    c = (g.xMin + g.xMax) / 2
    return (c - w / 2, g.yMin, c + w / 2, g.yMin + h)


new = {
    'W.mancha': (svg_glyph(f'{manchas_dir}/mancha-06.svg', box_of('W', 1.18), flip=True), 40, 40),
    'M.mancha': (svg_glyph(f'{manchas_dir}/mancha-06.svg', box_of('M', 1.18)), 40, 40),
    'mancha': (svg_glyph(f'{manchas_dir}/mancha-06.svg', (0, -20, 1500, 1560)), 60, 60),
    'weimastar': (gstar, 60, 60),
    **logo_glyphs,
}
order = list(order)
for name, (g, l, r) in new.items():
    order.append(name)
font.setGlyphOrder(order)
for name, (g, l, r) in new.items():
    glyf.glyphs[name] = g
    hmtx.metrics[name] = (0, 0)
    set_glyph(name, g, l, r)
glyf.glyphOrder = order
for t in font['cmap'].tables:
    if t.isUnicode():
        t.cmap[0x2605] = 'weimastar'; t.cmap[0xE000] = 'mancha'

# ---------- 3. funciones OpenType ----------
if 'GSUB' in font: del font['GSUB']
addOpenTypeFeaturesFromString(font, '''
languagesystem DFLT dflt; languagesystem latn dflt;
feature ss01 { featureNames { name "Manchas"; }; sub W by W.mancha; sub M by M.mancha; } ss01;
feature ss02 { featureNames { name "Logo"; }; sub W by W.logo; sub E by E.logo; sub I by I.logo; sub M by M.logo; sub A by A.logo; } ss02;
feature salt { sub W by W.mancha; sub M by M.mancha; } salt;
''', tables=['GSUB'])

# ---------- 4. nombres y metadatos ----------
for t in ('DSIG', 'FFTM'):
    if t in font: del font[t]
name = font['name']
lic = name.getDebugName(13); lic_url = name.getDebugName(14) or 'https://openfontlicense.org'
name.names = []
cr = ('Copyright (c) 2011 by vernon adams (vern@newtypography.co.uk), with Reserved Font Names "Bowlby" "Bowlby One" '
      'and "Bowlby One SC". Weima Display: modified for WEIMA, 2026.')
for nid, val in {0: cr, 1: 'Weima Display', 2: 'Regular', 3: 'WeimaDisplay-Regular;1.000', 4: 'Weima Display Regular',
                 5: 'Version 1.000', 6: 'WeimaDisplay-Regular', 13: lic, 14: lic_url,
                 9: 'vernon adams (Bowlby One); modificada para WEIMA'}.items():
    name.setName(val, nid, 3, 1, 0x409)
font['head'].fontRevision = 1.0
font['post'].formatType = 2.0
font['maxp'].recalc(font) if hasattr(font['maxp'], 'recalc') else None
font.save(f'{out}/WeimaDisplay-Regular.ttf')
f2 = TTFont(f'{out}/WeimaDisplay-Regular.ttf'); f2.flavor = 'woff2'; f2.save(f'{out}/WeimaDisplay-Regular.woff2')
print('ok', done, 'glifos inflados', len(order), 'en total')
