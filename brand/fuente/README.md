# Weima Display

Fuente de títulos de WEIMA: mayúsculas, minúsculas, números, acentos y signos del español (Ñ, ¿, ¡).
Archivos: `WeimaDisplay-Regular.ttf` (escritorio, Canva, Illustrator) y `WeimaDisplay-Regular.woff2` (web).
La versión recortada para el sitio está en `prototipo/assets/fonts/weima-display.woff2`.

## Funciones

| Función | Qué hace |
|---|---|
| normal | Alfabeto inflado y redondeado, con orilla de corte a mano |
| `ss01` «Manchas» | La W y la M se vuelven las manchas (Weima / sudadera) |
| `ss02` «Logo» | W, E, I, M y A exactas del logo |
| `★` (U+2605) | La estrella del logo |
| U+E000 | La mancha sola |

En CSS: `font-feature-settings: "ss01";`. En Illustrator, en el panel OpenType, «Conjuntos estilísticos».

## Cómo se hizo

Las letras del logo son Bowlby One infladas. `calibrar.py` compara la fuente base contra el logo letra por letra
y encuentra el inflado y el redondeo que más se le acercan. `hacer_fuente.py` aplica ese estilo a todo el alfabeto
(más inflado en mayúsculas, menos en minúsculas y números para que se lean), deja como rendija las contraformas
que se cerrarían, traza el logo y las manchas, y arma la fuente con las funciones OpenType.

```
python3 hacer_fuente.py BowlbyOne-Regular.ttf 06-logo-principal.jpg ../img/manchas .
```

Necesita `fonttools`, `freetype-py`, `pypotrace`/`potracer`, `skia-pathops`, `scipy`, `Pillow`.

## Licencia

Es una obra derivada de Bowlby One (Vernon Adams), así que se distribuye con la misma licencia: SIL Open Font
License 1.1 (`OFL.txt`). Se puede usar gratis en la marca, la tienda, las prendas y lo impreso, también con fines
comerciales. Lo que no se puede es vender el archivo de la fuente por sí solo ni llamarla «Bowlby».
