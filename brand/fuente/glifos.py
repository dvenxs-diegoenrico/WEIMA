"""Herramientas compartidas: rasterizar un glifo de la fuente base y aplicarle el estilo WEIMA."""
import numpy as np, freetype
from scipy import ndimage as nd

PX_EM = 1024          # resolución de trabajo: 2048 unidades -> 1024 px
UPM = 2048
K = PX_EM / UPM       # px por unidad

def raster(face, char_or_index, by_index=False):
    """Devuelve (mascara, x0_px, top_px, advance_units). Origen: x0 = borde izq del bitmap respecto al origen."""
    face.set_pixel_sizes(PX_EM, PX_EM)
    flags = freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING
    if by_index: face.load_glyph(char_or_index, flags)
    else: face.load_char(char_or_index, flags)
    g = face.glyph; b = g.bitmap
    a = np.array(b.buffer, np.uint8).reshape(b.rows, b.width) if b.rows else np.zeros((0, 0), np.uint8)
    return a > 127, g.bitmap_left, g.bitmap_top, g.advance.x / 64 / K

def puff(mask, offset, radius, noise=0.0, seed=0, freq=0.012, slit=13):
    """Infla y redondea la forma; noise da la orilla irregular de corte a mano (en px)."""
    pad = int(offset + radius * 3 + noise * 2 + 8)
    m = np.pad(mask, pad)
    # campo de distancia con signo (positivo dentro)
    sd = nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)
    sd = sd + offset
    if noise:
        rng = np.random.default_rng(seed)
        h, w = sd.shape
        n = rng.standard_normal((max(2, int(h * freq)) + 2, max(2, int(w * freq)) + 2))
        n = nd.zoom(n, (h / (n.shape[0] - 2), w / (n.shape[1] - 2)), order=3)[:h, :w]
        sd = sd + n * noise
    out = sd > 0
    # redondeo: abre y cierra con un círculo vía desenfoque + umbral
    out = nd.gaussian_filter(out.astype(float), radius) > 0.5
    # contraformas: si el inflado las cierra, queda una rendija (como la E del logo)
    holes = nd.binary_fill_holes(m) & ~m
    if holes.any():
        dist = nd.distance_transform_edt(holes)
        lab, n = nd.label(holes)
        mx = nd.maximum(dist, lab, np.arange(1, n + 1))
        core = holes & (dist >= np.maximum(mx[np.maximum(lab - 1, 0)] - slit, 1.5)) & (lab > 0)
        out &= ~core
    return out, pad
