# WEIMA · Prompts para Gemini y ChatGPT

Prompts para generar los renders y textos de la tienda. Los de imagen van en inglés (BRAND.md, regla 6); los de texto, en español.

## Lo que pidió Ariolla (WhatsApp, 18 a 21 dic 2026)

- **Color y tipografía:** le gustan como van.
- **El perro:** en 3D, no ilustrado. Mandó de referencia figuras sofubi con jersey de fut (estilo hajonghun) y una foto de moda de un dóberman con suéter cobalto de felpa sobre fondo cobalto liso. Del gato que le gusta dijo: «no parece gato real pero da la idea que es un gato».
- **Sitio:** le gustó **SKYLRK** (prendas flotando en un anillo que se gira, vista de cuadrícula, grano). Mandó un reel de una tienda con modelos en anillo, cuadrícula y **un ticket que se imprime desde arriba**.
- **Nombre (audio):** duda entre **Weima Studio, Weima Project o Weima Clothing**. Quiere un monograma aparte para las prendas, como Nude Project usa «NP» (WS, WP, WC), pero «no tan obvio».
- **Símbolo (audio):** quiere una forma única en lugar de letras, «alguna manchita», como la mancha de SKYLRK o el símbolo de Studiio NOG.

Pendiente de decidir con él: el nombre. Mientras no se decida, todo sale como **WEIMA**.

---

## Cómo usar los prompts

1. **Adjunta siempre una referencia aprobada de Weima** (`brand/img/turn.webp` cuadro de frente, `head1.webp`, o `referencias/01-hoja-de-vistas.jpg`). Sin referencia, el personaje cambia.
2. **Un cambio por mensaje.** Si sale distinto: `Keep the character identical to the reference, only change [X].`
3. **Gemini (Nano Banana):** mejor para editar una imagen existente y mantener al personaje. Sube 1 a 3 referencias y di «edit the attached image».
4. **ChatGPT (imagen):** mejor para recortes con fondo transparente y para texto dentro de la imagen. Pide `transparent background, PNG`.
5. **Fondo para recortar:** verde croma `#00FF00`. No uses fondo crema ni blanco: la capucha crema se confunde y el recorte se come la capucha (justo el error de antes).
6. **Revisa antes de usar** con la lista de BRAND.md: ojos ámbar a media asta, sin sonrisa, capucha puesta, hocico largo, sin marcas reales, sin banderas.
7. **Renders de producto = maqueta.** Sirven para armar el sitio. Antes de vender, cada prenda necesita foto real: no se puede vender con una imagen que no es la prenda.

### Bloque fijo del personaje (pégalo al inicio de cada prompt con Weima)

```
Weima: a vinyl designer-toy Weimaraner dog, sofubi style, about 2 heads tall, big head with a long straight aristocratic muzzle, long flat floppy ears hanging to the chest, smooth solid warm gray fur (#8C8279), open half-lidded amber eyes (#F1B434) with black pupils, black matte nose, deadpan bored expression, mouth closed, never smiling. Wearing a royal cobalt blue (#0047BB) fleece hoodie with kangaroo pocket, cream (#F2EBDD) knit hood worn up with cream drawstrings, black knee-length shorts, low-top leather sneakers in cobalt, cream and red (#C8102E) with red soles and a cobalt velcro strap. Matte vinyl finish with soft diffuse highlights, real fabric textures on the clothes, soft large studio light. Keep the character identical to the attached reference.
```

### Prompt negativo (al final de cada prompt de imagen)

```
Avoid: smiling, tongue out, closed eyes, big shiny anime eyes, labrador or pit bull face, short muzzle, spots on fur, glossy plastic, gradients, neon colors, purple, green clothing, large beige or cream backgrounds, flags of any country, skulls, weapons, gang or political symbols, real brand logos, readable text other than "WEIMA", extra fingers, extra limbs, distorted text, watermark.
```

---

## 1. Hero: Weima para el giro (alta resolución)

Para rehacer `turn.webp` más nítido. Pide cada vista por separado y en el mismo tamaño.

**Dónde va:** hero del home. **Formato:** 3:4 vertical, 2048 px de alto o más.

```
[BLOQUE FIJO]
Full-body product shot of Weima standing, paws in the hoodie pocket, [front view | 3/4 front view facing right | left profile facing right | 3/4 back view | back view]. Same scale and camera height in every view, camera at figure mid-height, 85mm lens, no perspective distortion. Feet touching the bottom edge area, the whole figure including the full hood visible with margin on all sides. Plain flat chroma green background (#00FF00), even lighting, no floor shadow, no text.
[NEGATIVO]
```

## 2. Anillo de productos (estilo SKYLRK)

Cada prenda sola, como si flotara, para girar en el anillo del home. Mismo ángulo y luz en todas.

**Dónde va:** anillo del home y tarjeta de producto. **Formato:** 1:1, 1600 × 1600 px, fondo transparente.

```
Ghost-mannequin product render of a [cobalt #0047BB heavyweight fleece hoodie with cream #F2EBDD hood lining and cream drawstrings | PRENDA PENDIENTE], floating, 3/4 front view, slightly turned to the right, soft natural folds, real fabric texture (fleece, knit, cotton). [Gráfico: flat one-ink embroidered patch of a deadpan Weimaraner face on the chest | sin gráfico]. Clean garment, no wrinkles from packaging. Soft large studio light from the top left, short soft contact shadow removed. Transparent background, PNG, centered, 10% margin.
Avoid: mannequin visible, hanger, person, gradients, real brand logos, readable text other than "WEIMA", watermark.
```

Repite cambiando solo la prenda. Lista de prendas del Drop 01: **[PENDIENTE: que Ariolla la defina]**.

## 3. Weima vestido con cada prenda (para la ficha de producto)

**Dónde va:** galería de producto, segunda foto. **Formato:** 4:5, 1600 × 2000 px.

```
[BLOQUE FIJO, cambiando la ropa por:] wearing [PRENDA DEL DROP 01] instead of the base hoodie; the face, body, ears and expression stay identical.
Pose: [standing, paws in pockets | sitting facing camera]. Studio product shot on a seamless flat cobalt (#0047BB) paper backdrop, hard on-camera flash, short hard shadow on the floor, fashion catalog look.
[NEGATIVO]
```

## 4. Editorial de moda (como el dóberman que mandó Ariolla)

Foto de campaña: Weima como modelo, pose de catálogo, fondo cobalto liso.

**Dónde va:** banner del Drop 01 y redes. **Formato:** 9:16 (2160 × 3840) y 4:5.

```
[BLOQUE FIJO]
Fashion editorial portrait: Weima standing tall and still like a runway model, three-quarter view, chin slightly up, bored aristocratic attitude, paws in the hoodie pocket. Seamless cobalt (#0047BB) studio backdrop, single hard flash from the left, crisp fabric texture, subtle film grain, 50mm lens, full body with space above the hood. Editorial magazine look, quiet and minimal.
[NEGATIVO]
```

## 5. Escena del metro por capas (parallax)

Para que el parallax funcione, pide las capas por separado. Todas con la misma cámara.

**Dónde va:** sección del metro. **Formato:** 21:9, 3360 × 1440 px.

**Capa 1, fondo sin Weima:**

```
Empty Mexico City metro platform, white tiled wall, dark red steel columns, wooden bench, trash bin, yellow tactile strip at the platform edge, cool fluorescent light with warm accents. Wide shot at the height of a 40 cm toy, camera parallel to the wall. No train, no people, no signs with real logos (blank signs only), no flags, no readable text. Photorealistic, slight film grain.
```

**Capa 2, tren:**

```
Same camera and perspective as the attached platform image. A silver metro train rushing past on the right side, heavy horizontal motion blur, no logos, no flags, no readable text. Plain flat chroma green background (#00FF00) everywhere except the train.
```

**Capa 3, Weima solo:**

```
[BLOQUE FIJO]
Weima standing perfectly still, paws in pockets, full body, lit by cool fluorescent light from above with a warm rim light, matching the attached metro platform scene. Plain flat chroma green background (#00FF00), short contact shadow only.
[NEGATIVO]
```

Los papeles volando se hacen en CSS.

## 6. «Weima no se inmuta» (cabeza en alta)

Para rehacer `head1-3` más grandes.

**Formato:** 1:1, 1600 × 1600 px.

```
[BLOQUE FIJO]
Bust portrait from the chest up, [front view looking at camera | 3/4 view looking right | right-facing profile], hood fully up and visible with margin above it. Plain flat chroma green background (#00FF00), even studio light, no text.
[NEGATIVO]
```

## 7. Detalles de material

**Dónde va:** debajo de la ficha de producto. **Formato:** 4:3, 1600 × 1200 px.

```
Extreme close-up macro shot of [the low-top sneaker: cobalt, cream and red leather, red sole, cream laces, cobalt velcro strap | the cream knit hood folded over the cobalt fleece hoodie shoulder | Weima's amber eye (#F1B434) with a gray half-closed eyelid on matte gray vinyl skin]. Shallow depth of field, soft studio light, real material texture, matte, no gloss. Plain warm gray (#8C8279) backdrop.
Avoid: gradients, real brand logos, text, watermark.
```

## 8. Ticket que se imprime

Este se hace en HTML y CSS en la tienda. Solo pide la textura de papel térmico.

**Formato:** 1:3 vertical, 800 × 2400 px.

```
Top-down flat scan of a blank thermal receipt paper strip, slightly curled edges, faint gray thermal noise, torn serrated top and bottom edges, very subtle crease. No text, no printing. Plain flat chroma green background (#00FF00).
```

## 9. Exploración del símbolo («la mancha» que pidió Ariolla)

Esto es solo para explorar ideas. El símbolo final se redibuja a mano y en vector: no se usa directo de la IA.

Idea de partida: que la mancha salga de la **silueta de Weima con la capucha puesta y las orejas colgando**. De lejos se lee como mancha, de cerca como el perro. Así no hace falta poner «WS» ni «WP».

```
Explore 12 abstract brand mark ideas on one sheet, 4 × 3 grid. Each mark is a single solid ink blob shape, flat, one color (ink #101820) on a cobalt (#0047BB) background, screen-print texture with slightly worn edges. The shapes are abstracted from the silhouette of a hooded Weimaraner dog head with long floppy ears seen from the front and from the back: rounded hood dome on top, two long drooping ears on the sides. Some versions very abstract (just a blob with two drips), some slightly more readable. No letters, no text, no faces drawn inside, no gradients, no 3D.
```

Para el monograma con letras, si Ariolla lo prefiere:

```
Explore 9 compact monograms for a streetwear brand on one sheet, 3 × 3 grid, letters "W" + "[S | P | C]", heavy rounded bubbly letterforms in the spirit of Bowlby One but hand-drawn, interlocked or stacked, one ink (#101820) on cobalt (#0047BB), worn rubber-stamp texture. Not obvious initials: some versions turn the letters into a single blob shape. No other text, no gradients, no 3D.
```

---

## 10. Textos para la tienda (ChatGPT o Gemini, en español)

Pega este prompt y adjunta `brand/BRAND.md`.

```
Eres el redactor de WEIMA, marca mexicana de skate y streetwear. Lee el BRAND.md adjunto y sigue su sección «Voz y tono» al pie de la letra: frases de 2 a 6 palabras, deadpan, español de México natural, sin signos de exclamación, sin emojis, sin palabras como «premium», «exclusivo» o «estilo de vida». Inglés solo en etiquetas técnicas (Drop 01, Skate & Streetwear).

Reglas duras:
- No inventes precios, fechas, lemas oficiales, materiales, medidas, políticas ni datos de contacto. Donde falte un dato escribe [PENDIENTE: qué falta].
- Las frases que propongas son propuestas, no lemas aprobados: márcalas como «propuesta».
- Weima (el perro) nunca grita, nunca exagera, nunca se emociona.

Escribe:
1. 10 frases cortas para la banda roja del home (marquee).
2. Texto del bloque Drop 01: título, una línea y el botón.
3. Plantilla de descripción de producto: 2 líneas + lista de datos tipo etiqueta (prenda, talla, folio No. 000/150, material [PENDIENTE], cuidado [PENDIENTE]).
4. Textos de interfaz: agregar al carrito, carrito vacío, agotado, quedan pocas, gracias por tu compra, error de pago, 404.
5. Página «Sobre WEIMA»: 80 palabras máximo, sobre el perro que no se inmuta.
6. 6 líneas para el ticket que se imprime al comprar (como «ESTADO DE ÁNIMO: NINGUNO»).
Entrega todo en una tabla: sección, texto, notas.
```

## 11. Pregunta de nombre para Ariolla (opcional)

Si quieres pedirle a la IA una opinión rápida sobre el nombre:

```
Soy diseñador de la marca WEIMA (skate y streetwear mexicano, mascota: un braco de Weimar de vinil que nunca se inmuta). El cliente duda entre «WEIMA Studio», «WEIMA Project» y «WEIMA Clothing», y quiere un monograma para las prendas como hace Nude Project con «NP». Compara los tres nombres por: qué tan bien suena en México, qué tan genérico es, si se parece demasiado a otra marca conocida, cómo funciona en etiqueta y en el monograma. Recomienda uno y explica en 5 líneas. Sin exclamaciones.
```
