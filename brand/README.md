# Recortes de marca WEIMA

Recortes limpios para la tienda, sacados de las referencias aprobadas (`referencias/` del paquete de marca).

| Archivo | Qué es | Fuente |
| --- | --- | --- |
| `img/turn.webp` | Sprite de 8 cuadros (440×600 c/u): frente, 3/4 frente, perfil izq., 3/4 espalda, espalda y sus espejos. El perfil der. es el izq. en espejo (BRAND.md). | `01-hoja-de-vistas.jpg` |
| `img/head1-3.webp` | Rotación de cabeza: frente, 3/4, perfil. | `02-rotacion-cabeza.jpg` |
| `img/logo-*.webp` | Wordmark con estrella roja y ™ en cobalto, crema, plata y tinta (a una tinta, estrella incluida). | `06-logo-principal.jpg` |


Los recortes de personaje se hicieron con segmentación BiRefNet (`rembg`, modelo `birefnet-general`) porque la capucha crema se confunde con el fondo crema de las hojas. Para rehacerlos:

```
python3 scripts/build_turn.py hoja_segmentada.png img/turn.webp
python3 scripts/logo.py 06-logo-principal.jpg img/
```

## Manchas (W y M = Weima y sudadera)

- `img/manchas/mancha-01..12.svg`: las 12 manchas de la hoja de Canva, vectorizadas. Un solo path con `fill="currentColor"`; el color se cambia en CSS.
- `img/manchas/hoja-manchas.svg`: las 12 en su posición original.
- `img/manchas/hoja-manchas-cobalto.png`: hoja numerada en crema sobre cobalto, para subir como referencia a la IA.
- Regenerar: `python3 scripts/manchas.py rgb.png mascara.png img/manchas` (necesita `potracer` y `scipy`).

## Modelo 3D (`3d/`)

Solo la versión vigente. Lo demás se regenera con `scripts/3d/laminas/` (ver `NOTAS.md`). Los `.blend` ya traen el acabado de render (oclusión, borde de luz, capa brillante, microrrelieve); se ve con Cycles. El GLB, el FBX y el STL no lo llevan: esos formatos no guardan materiales procedurales.

| Archivo | Qué es |
| --- | --- |
| `weima-modelo.blend` | Weima en la pose de la lámina (manos en la bolsa), con texturas. |
| `weima-esqueleto.blend` | Weima con esqueleto, controles, patineta, 15 animaciones y poses. |
| `weima-esqueleto.glb`, `weima-esqueleto-fbx.zip` | El mismo, para web, motores y otros programas. |
| `weima-esqueleto-mapa-mocap.json` | Correspondencia de huesos para captura de movimiento. Sin probar con una captura real. |
| `weima-impresion-stl.zip` | Figura sólida de 200 mm y piezas sueltas en STL. |
| `patineta.blend`, `metro-anden.blend` | Patineta y andén del metro. |
| `video/` | Toma del metro, película de 10 s y gráficos en vertical. |
| `referencias/` | Láminas de referencia aprobadas. |

## Brandbook (`WEIMA-brandbook.pdf`)

Es un flipbook: Weima está en la misma esquina de cada página y da una vuelta completa al pasarlas. Se arma con `brandbook/`:

| Archivo | Qué hace |
| --- | --- |
| `piezas.py` | Prepara versiones ligeras de renders, piezas y calcomanías; vectoriza la cara plana. |
| `brandbook.py`, `brandbook.css` | Contenido y diseño de las páginas. |
| `pdf.js` | Imprime el PDF y avisa si un texto se sale o choca con la esquina. |
| `referencias/` | Los cuatro recortes de referencias aprobadas que usa la página de la ciudad. |

La página Marca del sitio sale de `prototipo/marca.py`.
