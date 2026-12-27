"""marca.py : contenido de la pagina Marca (brandbook en el sitio) y de las secciones de marca que usan otras paginas. Lo importa build.py."""
import pathlib, re, json
ROOT = pathlib.Path(__file__).parent
M = 'assets/img/marca/'
COL = [('Cobalto', '#0047BB', 'crema', 'El color de WEIMA. Fondo por defecto.'), ('Tinta', '#101820', 'crema', 'Segundo fondo y texto. Nunca negro puro.'),
       ('Rojo Puerta', '#C8102E', 'crema', 'Acento: estrella, bandas, suela.'), ('Ámbar', '#F1B434', 'tinta', 'Ojos de Weima. Máximo 5%.'),
       ('Gris Weima', '#8C8279', 'tinta', 'El pelo de Weima. No es fondo.'), ('Plata', '#D7D2CB', 'tinta', 'Neutro claro, detrás de prendas.'),
       ('Crema', '#F2EBDD', 'tinta', 'Capucha, letras y orillas. No es fondo.')]
ICO = [('azulejo', 'Azulejo'), ('banca', 'Banca'), ('cola', 'Cola'), ('columna', 'Columna'), ('hoja', 'Hoja'), ('lampara', 'Lámpara'), ('metro', 'Metro'),
       ('oreja', 'Oreja'), ('pata', 'Pata'), ('patineta', 'Patineta'), ('rafaga', 'Ráfaga'), ('tenis', 'Tenis')]
PAT = [('anden', 'Andén'), ('hojas', 'Hojas'), ('rafaga', 'Ráfaga'), ('podotactil', 'Podotáctil'), ('via', 'Vía')]
CAL = [('weima-patina', 'Weima patinando', 4, 10, 46, -7), ('patineta-base', 'Tabla por la base', 21, 4, 24, 5), ('weima-barbilla', 'Weima saludando con la barbilla', 24, 40, 42, 5), ('weima-de-pie', 'Weima de pie', 43, 8, 50, -3),
       ('patineta-lija', 'Tabla por la lija', 60, 70, 19, -6), ('weima-baila', 'Weima bailando', 61, 14, 48, 6), ('weima-se-sacude', 'Weima sacudiendo la cabeza', 80, 34, 40, -6)]
VIN = [('logotipo-3d-frente', 'Logotipo'), ('estrella-3d', 'Estrella'), ('mancha-3d-01', 'Mancha crema'), ('mancha-3d-03', 'Mancha cobalto'), ('mancha-3d-07', 'Mancha tinta'), ('patineta-3d', 'Patineta'),
       ('tenis-3d', 'Tenis'), ('gorro-3d', 'Capucha'), ('sudadera-3d', 'Sudadera'), ('vagon-3d', 'Vagón'), ('banca-3d', 'Banca'), ('bote-3d', 'Bote'), ('columna-3d', 'Columna'), ('lampara-3d', 'Lámpara'), ('hojas-3d', 'Hojas'), ('azulejo-3d', 'Azulejo')]


def tam(f):
    from PIL import Image
    w, h = Image.open(ROOT / f).size
    return f'width="{w}" height="{h}"'


def pic(f, alt=''): return f'<img src="{M}{f}" alt="{alt}" {tam(M + f)} loading="lazy">'
def trazo(f): return re.sub(r'<title>.*?</title>', '', (ROOT / f).read_text()).replace('<svg ', '<svg aria-hidden="true" focusable="false" ', 1).replace(' role="img"', '')


def video(arch, cls, w, h, alt):
    return f'<div class="cine {cls}" data-cine><video src="assets/video/{arch}.mp4" data-poster="{M}{arch}.webp" width="{w}" height="{h}" muted loop playsinline preload="none" aria-label="{alt}"></video><button class="btn btn-cream cine-btn" type="button" data-cine-btn>Reproducir</button></div>'


def vitrina():
    """Banda de piezas de vinil para el inicio."""
    p = [('estrella-3d', 'Estrella roja de vinil'), ('patineta-3d', 'Patineta WEIMA'), ('logotipo-3d-frente', 'Logotipo WEIMA de vinil'), ('tenis-3d', 'Tenis de Weima'), ('mancha-3d-01', 'Mancha crema de vinil')]
    return f'''<section class="vitrina" aria-labelledby="vitrina-title">
  <div class="cinta cinta-a" aria-hidden="true"></div><div class="cinta cinta-b" aria-hidden="true"></div>
  <ul class="vitrina-fila">{''.join(f'<li>{pic("p-" + f + ".webp", a)}</li>' for f, a in p)}</ul>
  <div class="vitrina-pie"><h2 id="vitrina-title" class="h2">La marca, pieza por pieza</h2><a class="btn btn-cream" href="marca.html">Ver el brandbook</a></div>
</section>
'''


def pagina(logo, icon, peso):
    cal = ''.join(f'<button type="button" class="calco" data-calco style="--x:{x}%;--y:{y}%;--h:{h}%;--g:{g}deg" aria-label="{a}. Mover con las flechas">{pic("c-" + f + ".webp")}</button>' for f, a, x, y, h, g in CAL)
    man = ''.join(f'<li><a href="{M}manchas/mancha-{k:02d}.svg" download aria-label="Descargar mancha {k:02d} en SVG">{trazo(M + f"manchas/mancha-{k:02d}.svg")}<span class="mono">{k:02d}</span></a></li>' for k in range(1, 13))
    ico = ''.join(f'<li><a href="{M}iconos/{f}.svg" download aria-label="Descargar ícono {n} en SVG">{icon(f, "ico")}<span>{n}</span></a></li>' for f, n in ICO)
    pat = ''.join(f'<button class="chip" type="button" aria-pressed="{"true" if i == 0 else "false"}" data-pat="{f}">{n}</button>' for i, (f, n) in enumerate(PAT))
    col = ''.join(f'<li><button type="button" class="tono tono-{c}" style="background:{h}" data-hex="{h}"><b>{n}</b><span class="mono" data-hex-txt>{h}</span><span class="tono-uso">{u}</span></button></li>' for n, h, c, u in COL)
    ind = ''.join(f'<li><a href="#{i}">{t}</a></li>' for i, t in (('m-weima', 'Weima'), ('m-logo', 'Logo'), ('m-color', 'Color'), ('m-letra', 'Letra'), ('m-grafica', 'Gráfica'), ('m-vinil', 'Vinil'), ('m-mov', 'Movimiento'), ('m-voz', 'Voz')))
    return f'''
<div class="esquina" data-esquina aria-hidden="true"></div>
<section class="page-head marca-head">
  <h1 class="h1">Brandbook</h1>
  <p class="lede">Todo lo que hace a WEIMA. Úsalo, descárgalo y no lo estires.</p>
  <p><a class="btn btn-cream" href="assets/WEIMA-brandbook.pdf" download>Descargar PDF <span class="mono">{peso} MB</span></a></p>
  <nav aria-label="Secciones del brandbook"><ul class="marca-ind">{ind}</ul></nav>
</section>

<section class="mb mb-weima" id="m-weima" aria-labelledby="mw">
  <figure class="mb-foto"><img src="{M}estudio.webp" srcset="{M}estudio-movil.webp 720w, {M}estudio.webp 917w" sizes="(min-width: 900px) 50vw, 100vw" alt="Weima de cuerpo completo en luz de estudio, con las manos en la bolsa de la sudadera" {tam(M + "estudio.webp")} fetchpriority="high"></figure>
  <div class="mb-txt"><h2 class="h2" id="mw">Weima no se inmuta</h2>
    <p class="lede">Un braco de Weimar en figura de vinil: cabeza enorme, cuerpo chico y cara seria.</p>
    <p>Todo se mueve a su alrededor y él sigue igual. Cambia la ropa, la pose y el lugar. La cara, nunca.</p>
    <div class="mb-par">{pic("retrato.webp", "Retrato de Weima: párpados a media asta y nariz negra")}{pic("cuerpo.webp", "El cuerpo de Weima sin ropa, en cuatro vistas")}</div>
    <h3 class="h3">Con Weima, no</h3>
    <ul class="noes"><li>Sonrisa, lengua o enojo.</li><li>Ojos cerrados en una imagen fija.</li><li>Hocico corto o cara de labrador.</li><li>Colores fuera de la paleta.</li><li>Armas o gestos agresivos.</li></ul></div>
</section>

<section class="mb-ancho tinta" id="m-logo" aria-labelledby="ml">
  <div class="mb-in"><h2 class="h2" id="ml">La W y la M son Weima</h2>
    <p class="lede">La mancha se lee como su cabeza con las orejas colgando, y como una sudadera.</p>
    <div class="morfo">{logo("logo-morfo", morph=True)}</div>
    <label class="morfo-ctl"><span>De letra a mancha</span><input type="range" min="0" max="100" value="0" data-morfo></label>
    <p><a class="link" href="{M}logo.svg" download>Descargar logo en SVG</a></p>
    <h3 class="h3">Doce manchas</h3>
    <p>Toca una para descargarla en SVG.</p>
    <ul class="manchas">{man}</ul>
    <div class="sello">{trazo(M + "cara-plana.svg")}<div><h3 class="h3">Cara plana</h3><p>A una tinta. Para bordado, sello y etiqueta interior.</p><p><a class="link" href="{M}cara-plana.svg" download>Descargar en SVG</a></p></div></div>
  </div>
</section>

<section class="mb-color" id="m-color" aria-labelledby="mc">
  <div class="mb-in"><h2 class="h2" id="mc">Color</h2><p>Toca un color para copiar su código.</p></div>
  <ul class="tonos">{col}</ul><p class="sr" aria-live="polite" data-hex-aviso></p>
</section>

<section class="mb-ancho" id="m-letra" aria-labelledby="mt">
  <div class="mb-in"><h2 class="h2" id="mt">Weima Display</h2>
    <p class="lede">La letra de la marca, dibujada a partir del logo. Escribe algo.</p>
    <div class="letra" data-letra><label class="sr" for="letra-in">Texto de prueba</label><input id="letra-in" class="letra-in" type="text" value="Weima" maxlength="16" spellcheck="false" autocomplete="off">
      <div class="chips" role="group" aria-label="Corte"><button class="chip" type="button" aria-pressed="true" data-corte="normal">Normal</button><button class="chip" type="button" aria-pressed="false" data-corte="ss02">Letras del logo</button><button class="chip" type="button" aria-pressed="false" data-corte="ss01">Manchas</button></div></div>
    <dl class="familias"><div><dt style="font:700 2rem/1.1 var(--f-sub)">Bricolage Grotesque</dt><dd>Subtítulos, botones y menús.</dd></div><div><dt style="font:400 1.5rem/1.2 var(--f-body)">Inter</dt><dd>Texto corrido.</dd></div><div><dt style="font:400 1.5rem/1.2 var(--f-mono)">Space Mono</dt><dd>Folios, tallas y precios.</dd></div></dl>
  </div>
</section>

<section class="mb-ancho rojo" id="m-grafica" aria-labelledby="mg">
  <div class="mb-in"><h2 class="h2" id="mg">Patrones</h2><div class="chips" role="group" aria-label="Patrón">{pat}</div></div>
  <div class="patron" data-patron="anden"></div>
  <div class="mb-in"><h2 class="h2">Íconos</h2><p>Doce cosas del mundo de Weima. Toca uno para descargarlo en SVG.</p><ul class="icos">{ico}</ul></div>
</section>

<section class="mb-ancho tinta" aria-labelledby="mk">
  <div class="mb-in"><h2 class="h2" id="mk">Calcomanías</h2><p>Arrástralas y pégalas donde quieras.</p></div>
  <div class="tablero" data-tablero>{cal}</div>
</section>

<section class="mb-ancho" id="m-vinil" aria-labelledby="mv">
  <div class="mb-in"><h2 class="h2" id="mv">Piezas de vinil</h2><p>Para video, vitrina y stickers. El logotipo 3D no reemplaza al logo plano.</p>
    <ul class="vinil">{''.join(f'<li>{pic("p-" + f + ".webp")}<span>{n}</span></li>' for f, n in VIN)}</ul></div>
</section>

<section class="mb-ancho tinta" id="m-mov" aria-labelledby="mm">
  <div class="mb-in"><h2 class="h2" id="mm">Movimiento</h2><p class="lede">Se mueven el fondo, las cintas, los papeles y las orejas. La cara, a lo más, parpadea.</p>
    <div class="cines">{video("pelicula", "cine-ancho", 1280, 720, "Película de WEIMA: Weima en patineta, en el andén y bailando")}{video("graficos", "cine-alto", 720, 900, "Gráficos en movimiento de WEIMA")}</div></div>
</section>

<section class="mb-ancho rojo" id="m-voz" aria-labelledby="mz">
  <div class="mb-in voz"><div><h2 class="h2" id="mz">Poco y seco</h2><p class="lede">WEIMA habla como Weima. Dice menos de lo que podría y nunca grita.</p><p>Frases de dos a seis palabras. Sin exclamaciones ni emojis. Folios, fechas y tallas, como en una etiqueta.</p></div>
    <ul class="dichos"><li class="si"><span class="sr">Sí: </span>«Drop 01. 150 piezas. Ya.»</li><li class="no"><span class="sr">No: </span>«¡¡No te lo puedes perder!!»</li><li class="si"><span class="sr">Sí: </span>«Hecho en serigrafía. A mano.»</li><li class="no"><span class="sr">No: </span>«Calidad premium para tu estilo de vida.»</li></ul></div>
</section>
'''
