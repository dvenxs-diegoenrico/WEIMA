# WEIMA · Prompts para GPT-6: elementos de marca y del sitio

**Atajo:** sube `brand/WEIMA-referencias-IA.pdf` (todas las referencias y reglas en un archivo) y pega el Prompt 0.

Para la etapa nueva del logo: **la W y la M son la silueta de Weima y también una sudadera**.

Complementa a `PROMPTS-IA.md`, que trae los renders del personaje. Aquí van los elementos gráficos: manchas, monograma, patrón, íconos, sellos, aplicaciones en prenda y texto.

## Antes de empezar

1. **Abre un chat nuevo solo para WEIMA** y pega primero el **Prompt 0**. Fija las reglas para todo lo que sigue.
2. **Sube estas referencias en el primer mensaje:**
   - `brand/img/manchas/hoja-manchas-cobalto.png`: las 12 manchas numeradas.
   - `brand/img/logo-crema.webp`: el wordmark.
   - El PDF de Canva: el logo que se transforma.
   - `brand/img/turn.webp` o la hoja de vistas: Weima en 3D.
3. **Para formas planas, pide SVG en código.** Las manchas, los íconos y el patrón son de un color, y en código salen limpios y editables. Pide imagen solo para los renders y los mockups.
4. **Un cambio por mensaje.** Si algo sale bien, di «guarda esto como referencia [nombre]» y úsalo en los siguientes.
5. **Lo que se usa en la tienda pasa por mí antes:** limpio el SVG, reviso que cumpla BRAND.md y lo conecto.

---

## 0. Contexto de marca (pégalo primero, una vez por chat)

```
You are the brand designer for WEIMA, a Mexican skate and streetwear label. Read this brief and apply it to everything I ask in this chat.

CHARACTER
Weima is a Weimaraner dog drawn as a 3D vinyl designer toy (sofubi): warm gray fur, long floppy ears, half-lidded amber eyes, deadpan and bored, never smiling, never fazed. He wears a cobalt hoodie with a cream hood always up.

THE MARK (most important)
The brand mark is a flat one-color "mancha" (blob) that reads two ways at once:
1) Weima's head from the front or back: the rounded top is the hood/skull, the two long shapes hanging on the sides are his ears.
2) A hoodie laid flat: the rounded top is the hood, the two hanging shapes are the sleeves, the center block is the body with the hem at the bottom.
In the wordmark WEIMA, the W and the M turn into this mancha. The attached sheet shows 12 approved variations, numbered 01 to 12. Keep that exact language: soft, fat, hand-cut paper or screen-print shapes, slightly irregular edges, no outlines, no inner details, no faces, no eyes. The double reading (dog AND hoodie) must survive in every piece.

PALETTE (hex only, nothing else)
Cobalto #0047BB (main background), Tinta #101820, Rojo Puerta #C8102E (accent, the star), Ámbar #F1B434 (max 5% of any piece), Gris Weima #8C8279, Plata #D7D2CB, Crema #F2EBDD (marks and text on cobalt; never a large background).
Default combination: cobalt background, cream mancha, small red five-point star.

TYPE
Wordmark/titles: Bowlby One. Subtitles: Bricolage Grotesque. Body: Inter. Folios, sizes, prices: Space Mono. Rubik Distressed only for drop accents.

NEVER
Gradients, glassmorphism, soft drop shadows, neon, purple, flags, skulls, weapons, political or gang symbols, real brand logos, emojis, exclamation marks. Do not invent prices, dates, slogans or product names: write [PENDIENTE] instead.

VOICE (Spanish copy)
Short, dry, Mexican Spanish, no exclamation marks, no emojis. The dog doesn't get impressed; the copy doesn't either.

OUTPUT RULES
- Flat shapes, icons and patterns: give me clean SVG code, one <path> per shape, fill="currentColor", viewBox only, no width/height, no strokes, no filters, no gradients, no embedded images.
- Images: say the exact size, and use a flat chroma green (#00FF00) background when I need to cut it out.
- When unsure, ask me one short question instead of guessing.

Reply only with "Listo" if you understood.
```

---

## 1. Familia de manchas (más variaciones)

```
Using the attached mancha sheet (01–12) as the exact style reference, design 12 NEW mancha variations. Keep the same fat, soft, slightly irregular paper-cut feel and the double reading dog-head / flat hoodie.
Variations to explore:
- 3 with the head/hood turned slightly left or right (3/4 view)
- 2 seen strictly from the back (hood only, ears hanging)
- 2 where one ear/sleeve is lifted or bent, like the hoodie is being held
- 2 sitting/compact versions that fit inside a square (for avatars and favicon)
- 3 wide/flat versions that work as the W of the wordmark
Give me one SVG per mancha, each in its own code block, numbered 13 to 24, all with the same visual weight.
```

## 2. Transición del wordmark (letra → mancha)

Para animar el logo en el hero mientras Weima gira.

```
Attached: the WEIMA wordmark and the Canva frames where the W and the M become manchas.
Create the in-between steps so the letters morph smoothly:
- W: 5 steps, from the Bowlby One W (step 1) to mancha 06 flipped vertically (step 5). The M uses the same mancha, not flipped.
- M: 5 steps, from the Bowlby One M (step 1) to mancha 07 (step 5).
Rules: every step keeps the same baseline, same cap height, same left and right edges so the letters E, I, A don't move. Each step is a single closed path with the SAME number of points and the same starting point, so it can be morphed in CSS/SVG. Give me 10 SVG paths (W1–W5, M1–M5) with the same viewBox.
At the final step the word must still read WEIMA at small size. If it stops reading, make the mancha smaller rather than the letters.
```

## 3. Isotipo y monograma WM

```
Design the WEIMA isotype: one mancha alone, the version that best reads both as Weima's head and as a hoodie. Then a WM monogram version: two manchas touching or overlapping that still read W and M without being obvious letters (the client asked for "not so obvious", like a mark, not initials).
Give me for each:
- SVG, one color.
- A version with the small red star (#C8102E) placed like in the wordmark.
Then show me how they work at 16 px, 32 px and 180 px (favicon, tab, app icon) on cobalt with a cream mark. If something gets lost at 16 px, simplify it for that size only.
```

## 4. Patrón (all-over)

```
Create a seamless repeating pattern tile with manchas 01–12 (and the new ones if they work), cream on cobalt, for: website footer background, the inside of the hood, tissue paper and a full-print tee.
Three densities: (A) loose, lots of cobalt space; (B) medium, like the Canva sheet; (C) dense, shapes almost touching, alternating rotation.
Each tile must repeat with no visible seams on all four sides. Give me SVG code for each tile, with the viewBox equal to the repeat size. Use 2 colors max per tile.
```

## 5. Íconos para la tienda

```
Design a 10-icon UI set for the WEIMA online store, built from the mancha language (soft, fat, filled shapes, no strokes, no outlines):
cart (a mancha-hoodie with a small number badge space), menu, close, search, filter, size guide (a ruler), shipping (a box), returns, account, plus.
Rules: 24×24 viewBox, optical weight equal across the set, filled shapes only, readable at 20 px, no text inside.
Give me one SVG per icon with fill="currentColor". Then a variant of the cart icon showing an empty state and a full state.
```

## 6. Sellos y etiquetas gráficas

```
Design flat one or two-color stamps for WEIMA drops, cream and red on cobalt, with the slightly worn feel of a rubber stamp:
- Drop folio stamp: "No. 001/150" in Space Mono inside a rounded rectangle, with a small mancha.
- "DROP 01" stamp in Rubik Distressed.
- Circular seal with the isotype in the center and "WEIMA" around it. Leave a second ring of text as [PENDIENTE] — do not invent a slogan.
- Red five-point star alone, hand-cut feel, matching the star of the wordmark.
Give me SVG for each. Wear/texture as simple cutout holes in the shape, not as a filter or a raster image.
```

## 7. La mancha en la prenda (mockups)

Estas son imágenes, no SVG. Son maquetas para enseñar la idea. No sirven como foto de venta.

```
Photorealistic flat-lay product mockups, top-down, on a seamless cobalt (#0047BB) paper background, hard flash, crisp fabric texture, no props, no hands. Use the attached isotype exactly as drawn:
1) Cobalt hoodie, small cream embroidered isotype on the chest (left side), 6 cm wide.
2) Cream hoodie, large cobalt screen-printed isotype on the back, centered.
3) Woven neck label inside a hoodie: cream label, cobalt isotype, no other text.
4) Hang tag: cream card stock, cobalt isotype, the drop folio "No. 001/150" in Space Mono, a cobalt string.
5) Cobalt tissue paper with the cream mancha pattern, folded inside a plain cream box.
4:5 ratio, 2048 px tall. Do not add any brand, text or logo that is not in my reference.
```

## 8. Weima con la sudadera de la mancha

Para el hero y la ficha de producto. Pega primero el **bloque fijo del personaje** de `PROMPTS-IA.md`.

```
[BLOQUE FIJO DEL PERSONAJE]
Same Weima, same hoodie, now with the WEIMA isotype embroidered small in cream on the chest. Keep the face, body, ears and expression identical to the reference; only add the embroidered mark.
[front view | 3/4 front | left profile | back view with a large cream isotype printed on the back]
Plain flat chroma green background (#00FF00), even studio light, no text.
[PROMPT NEGATIVO de PROMPTS-IA.md]
```

## 9. Textura de serigrafía (grano)

```
Create a seamless 1024×1024 grain texture that imitates screen-print ink on paper: irregular speckles and tiny ink voids, ONLY in pure black on transparent (I will set its color and opacity in CSS). No gradient, no vignette, no blur. Give me 2 versions: fine grain for backgrounds, and a coarser "ink void" version to cut into the manchas so they look printed.
```

## 10. Aplicaciones de marca (redes y empaque)

```
Using only the approved WEIMA marks and palette, design flat layouts (no mockup photos) for:
- Instagram profile picture: isotype in cream on cobalt, centered, safe inside a circle.
- 5 Instagram highlight covers: Drop, Tallas, Envíos, Weima, Contacto — icon from the set + nothing else.
- Sticker sheet: 6 die-cut stickers (isotype, WM monogram, red star, folio stamp, wordmark, Weima head 3D render from the reference).
- Shipping label sticker: cream, isotype, a line for the folio, everything else [PENDIENTE].
Give SVG where the piece is flat; for the sticker with the 3D head, describe the layout and I'll place the render.
```

## 11. Textos del sistema del logo (en español)

```
Escribe en español de México, con la voz de WEIMA (corto, seco, sin signos de exclamación, sin emojis):
1) Una explicación de 2 frases de la mancha para la página "Sobre WEIMA": que la W y la M son Weima y también una sudadera. No inventes historia, fechas ni lemas.
2) 5 opciones de texto alternativo (alt) para el isotipo, el patrón y el logo animado, para accesibilidad.
3) 3 opciones de microtexto para cuando el carrito está vacío, usando la idea de que Weima no se inmuta.
Marca con [PENDIENTE] cualquier dato que no te haya dado.
```

---

## Qué hago yo con lo que te dé GPT-6

- **SVG** (manchas, íconos, patrón, sellos): lo limpio, igualo el peso, reviso la paleta y lo meto a `brand/img/` y al tema.
- **Transición W y M:** la convierto en la animación del hero, sincronizada con el giro de Weima y con versión fija para quien tiene el movimiento reducido.
- **Renders y mockups:** los recorto y los optimizo a WebP. Siguen siendo maqueta hasta que haya fotos reales de las prendas.
- **Pendiente de Ariolla:** aprobar la mancha como logo oficial. Después la agrego a BRAND.md como variante permitida.
