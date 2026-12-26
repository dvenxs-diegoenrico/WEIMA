# Prototipo WEIMA

Sitio estático con los mismos componentes que llevará el tema de Shopify (`theme/`, siguiente fase).

## Verlo

```
cd prototipo
python3 build.py          # genera los .html
python3 -m http.server    # abre http://localhost:8000
```

## Páginas

- `index.html`: hero con giro de Weima, cinta roja, Drop 01, piezas, metro, «Weima no se inmuta», footer.
- `coleccion.html`: filtros por prenda y talla.
- `producto-*.html`: galería, tallas, guía de tallas, folio, agregar al carrito, materiales.
- `sobre.html`, `tallas.html`, `envios.html`, `contacto.html`.
- El carrito es un ticket que se imprime al agregar una pieza (en Shopify lo reemplaza la Cart API).

## El hero

Al arrastrar a Weima, la W y la M del logo se vuelven mancha: la W de perfil, la M de espaldas.
Los puntos salen de `brand/scripts/morph.py` (`assets/morph.js`). Con movimiento reducido no hay giro automático.

## Pendiente (marcado en el sitio)

Textos `[TEXTO PENDIENTE]`, precios `[PRECIO]`, medidas `[cm]`, redes y políticas `[PENDIENTE]`.
Las prendas son ilustraciones de muestra: hacen falta fotos reales antes de vender.
