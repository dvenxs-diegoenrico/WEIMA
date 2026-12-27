"""Genera el prototipo estático de WEIMA.

uso: python3 build.py
Escribe los .html en esta carpeta a partir de los datos de abajo. Las mismas
secciones se pasan después a Liquid en theme/.
"""
import json, re, pathlib
import marca

ROOT = pathlib.Path(__file__).parent
ICONS = (ROOT / 'src/icons.svg').read_text()
LOGO = (ROOT.parent / 'brand/img/logo.svg').read_text()
MORPH = json.loads((ROOT / 'assets/morph.js').read_text().split('=', 1)[1].rstrip().rstrip(';'))

P = '[PENDIENTE]'
TXT = '[TEXTO PENDIENTE]'

# Catálogo de muestra. Nombres = tipo de prenda; precios y medidas pendientes.
PRODUCTOS = [
    dict(id='sudadera', tipo='Sudaderas', nombre='Sudadera', color='Cobalto', tallas=['S', 'M', 'L', 'XL'],
         fotos=['prendas/sudadera.svg', 'prendas/sudadera-3d.webp', 'weima-frente.webp', 'weima-espalda.webp', 'weima-perfil.webp']),
    dict(id='playera', tipo='Playeras', nombre='Playera', color='Tinta', tallas=['S', 'M', 'L', 'XL'],
         fotos=['prendas/playera.svg']),
    dict(id='shorts', tipo='Shorts', nombre='Shorts', color='Tinta', tallas=['S', 'M', 'L', 'XL'],
         fotos=['prendas/shorts.svg']),
    dict(id='gorra', tipo='Gorras', nombre='Gorra', color='Cobalto', tallas=['Única'],
         fotos=['prendas/gorra.svg']),
    dict(id='calcetas', tipo='Calcetas', nombre='Calcetas', color='Crema', tallas=['Única'],
         fotos=['prendas/calcetas.svg']),
    dict(id='tabla', tipo='Tablas', nombre='Tabla', color='Cobalto', tallas=[P],
         fotos=['prendas/tabla.svg', 'prendas/tabla-3d.webp']),
]
TIPOS = ['Sudaderas', 'Playeras', 'Shorts', 'Gorras', 'Calcetas', 'Tablas']
TALLAS = ['S', 'M', 'L', 'XL', 'Única']

NAV = [('Drop 01', 'coleccion.html'), ('Sobre WEIMA', 'sobre.html'), ('Marca', 'marca.html'), ('Contacto', 'contacto.html')]


def poly(pts):
    xy = [f'{pts[i]} {pts[i+1]}' for i in range(0, len(pts), 2)]
    return 'M' + 'L'.join(xy) + 'Z'


def logo(cls='', morph=False):
    """Wordmark en línea. Con morph=True la W y la M salen como polígonos animables."""
    svg = LOGO.replace('role="img" aria-label="WEIMA"', f'class="logo {cls}" aria-hidden="true" focusable="false"')
    if morph:
        svg = re.sub(r'<path id="l-w" d="[^"]+"/>', f'<path id="l-w" d="{poly(MORPH["w"][0])}"/>', svg)
        svg = re.sub(r'<path id="l-m" d="[^"]+"/>', f'<path id="l-m" d="{poly(MORPH["m"][0])}"/>', svg)
    else:
        svg = re.sub(r' id="l-[a-z]+"', '', svg)
    return svg


def icon(name, cls='icon'):
    return f'<svg class="{cls}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'


def head(title, desc, preload=''):
    return f'''<!DOCTYPE html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0047BB">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/weima-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-400-700.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="assets/weima.css">
<script type="module" src="assets/weima.js"></script>
</head>
'''


def header(current=''):
    links = ''.join(
        f'<li><a href="{href}"{" aria-current=page" if href == current else ""}>{txt}</a></li>' for txt, href in NAV)
    return f'''<a class="skip" href="#contenido">Saltar al contenido</a>
{ICONS}
<header class="site-header">
  <a class="site-logo" href="index.html" aria-label="WEIMA, inicio">{logo()}</a>
  <nav class="site-nav" id="menu" aria-label="Principal"><ul>{links}</ul></nav>
  <div class="site-tools">
    <button class="tool menu-btn" type="button" aria-controls="menu" aria-expanded="false">{icon("menu")}<span class="sr">Menú</span></button>
    <button class="tool cart-btn" type="button" data-cart-open aria-haspopup="dialog">{icon("carrito")}<span class="sr">Carrito,</span> <span class="cart-count" data-cart-count>0</span><span class="sr"> piezas</span></button>
  </div>
</header>
'''


def footer():
    info = [('Sobre WEIMA', 'sobre.html'), ('Brandbook', 'marca.html'), ('Guía de tallas', 'tallas.html'),
            ('Envíos y devoluciones', 'envios.html'), ('Contacto', 'contacto.html')]
    il = ''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in info)
    return f'''<div class="calle" aria-hidden="true"><div class="calle-weima"><div class="sprite" data-sprite="assets/img/mov/patina.webp" data-n="24"><img src="assets/img/mov/patina-quieto.webp" alt="" width="300" height="375" loading="lazy"></div></div></div>
<footer class="site-footer">
  <div class="footer-cols">
    <div><h2 class="footer-h">Tienda</h2><ul><li><a href="coleccion.html">Drop 01</a></li><li><a href="coleccion.html">Toda la colección</a></li></ul></div>
    <div><h2 class="footer-h">Ayuda</h2><ul>{il}</ul></div>
    <div><h2 class="footer-h">Redes</h2><ul><li>Instagram {P}</li><li>TikTok {P}</li></ul></div>
  </div>
  <a class="footer-logo" href="index.html" aria-label="WEIMA, inicio">{logo()}</a>
  <p class="footer-legal">WEIMA™</p>
</footer>
<div class="cart" data-cart hidden>
  <div class="cart-scrim" data-cart-close></div>
  <section class="cart-panel" role="dialog" aria-modal="true" aria-labelledby="cart-title">
    <div class="cart-slot"><button class="tool cart-x" type="button" data-cart-close>{icon("cerrar")}<span class="sr">Cerrar carrito</span></button></div>
    <div class="ticket">
      <div class="ticket-head">{logo()}<p class="mono">Ticket <span data-cart-folio>No. 000</span></p></div>
      <h2 id="cart-title" class="sr">Carrito</h2>
      <ol class="ticket-items" data-cart-items></ol>
      <p class="ticket-empty" data-cart-empty>Vacío. Weima tampoco se inmuta.</p>
      <dl class="ticket-total mono"><dt>Piezas</dt><dd data-cart-n>0</dd><dt>Total</dt><dd>$[PRECIO]</dd></dl>
      <button class="btn btn-ink ticket-pay" type="button" data-cart-pay disabled>Pagar</button>
      <p class="ticket-note mono">Envío e impuestos se calculan al pagar.</p>
    </div>
  </section>
</div>
'''


def page(fname, title, desc, body, current='', preload=''):
    html = head(title, desc, preload) + f'<body>\n{header(current)}<main id="contenido">\n{body}\n</main>\n{footer()}</body>\n</html>\n'
    (ROOT / fname).write_text(html)


def card(p):
    tallas = ' '.join(p['tallas'])
    return f'''<li class="card" data-tipo="{p["tipo"]}" data-tallas="{tallas}">
  <a href="producto-{p["id"]}.html">
    <div class="card-img"><img style="view-transition-name: pieza-{p["id"]}" src="assets/img/{p["fotos"][0]}" alt="{p["nombre"]} {p["color"].lower()}, ilustración de muestra" width="400" height="400" loading="lazy"></div>
    <h3 class="card-name">{p["nombre"]}</h3>
    <p class="card-meta"><span>{p["color"]}</span><span class="mono">$[PRECIO]</span></p>
  </a>
</li>'''


# ---------- Home ----------
grid = ''.join(card(p) for p in PRODUCTOS)
marquee_item = f'<span>WEIMA</span>{icon("estrella", "mq-star")}<span>Drop 01</span>{icon("estrella", "mq-star")}<span>Skate &amp; Streetwear</span>{icon("estrella", "mq-star")}'
MOV = [('patina', 'Patina', 'patineta', 24, 'Weima patinando, sin cambiar la cara'),
       ('baila', 'Baila', 'rafaga', 24, 'Weima bailando con paso corto, sin cambiar la cara'),
       ('saluda', 'Saluda', 'oreja', 30, 'Weima saludando con un movimiento de barbilla'),
       ('sacude', 'Se sacude', 'pata', 27, 'Weima sacudiendo la cabeza')]
mov = ''.join(
    f'<li class="mov-card mov-{k}"><div class="mov-stage"><div class="sprite" data-sprite="assets/img/mov/{k}.webp" data-n="{n}">'
    f'<img src="assets/img/mov/{k}-quieto.webp" alt="{alt}" width="300" height="375" loading="lazy"></div></div>'
    f'<p class="mov-name">{icon(ic)}<span>{t}</span></p></li>' for k, t, ic, n, alt in MOV)
home = f'''
<section class="hero" aria-labelledby="hero-title">
  <h1 id="hero-title" class="hero-mark"><span class="sr">WEIMA</span>{logo("logo-hero", morph=True)}</h1>
  <div class="turn" tabindex="0" role="slider" aria-label="Girar a Weima" aria-valuemin="0" aria-valuemax="7" aria-valuenow="0" aria-valuetext="De frente" data-turn>
    <img class="turn-still" src="assets/img/turn-frente.webp" alt="" width="440" height="600" fetchpriority="high"><div class="turn-sprite"></div>
  </div>
  <p class="hero-hint">Arrastra a Weima. Con el teclado, usa las flechas.</p>
  <a class="hero-drop" href="coleccion.html"><span class="hero-drop-t">Drop 01</span><span class="mono">No. 001/150</span></a>
</section>

<div class="marquee" aria-hidden="true"><div class="mq-track">{marquee_item * 4}</div><div class="mq-track">{marquee_item * 4}</div></div>

<section class="drop" aria-labelledby="drop-title">
  <div class="drop-copy">
    <h2 id="drop-title" class="drop-title">Drop 01</h2>
    <p class="lede">{TXT}</p>
    <p class="mono drop-folio">150 piezas numeradas. La tuya trae su folio.</p>
    <a class="btn btn-cream" href="coleccion.html">Ver la colección</a>
  </div>
  <div class="tag" aria-hidden="true">
    <div class="tag-hole"></div>
    <img src="assets/img/prendas/sudadera.svg" alt="" width="400" height="400">
    <p class="tag-folio mono">No. 001/150</p>
    <p class="tag-row mono"><span>Drop 01</span><span>Talla M</span></p>
    <img class="tag-star" src="assets/img/estrella-3d.webp" alt="" width="322" height="300" loading="lazy">
  </div>
</section>

<section class="shop" aria-labelledby="shop-title">
  <div class="sec-head"><h2 id="shop-title" class="h2">Piezas del Drop 01</h2><a class="link" href="coleccion.html">Ver todo</a></div>
  <ul class="grid">{grid}</ul>
</section>

<section class="metro" aria-labelledby="metro-title" data-metro>
  <picture>
    <source media="(max-width: 759px)" srcset="assets/img/metro-poster-movil.webp" width="720" height="540">
    <img class="metro-media" src="assets/img/metro-poster.webp" alt="Weima de pie en el andén, con las manos en la sudadera, mientras pasa el tren y vuelan hojas de papel" width="1280" height="544" loading="lazy">
  </picture>
  <video class="metro-media metro-video" data-src="assets/video/metro.mp4" data-src-movil="assets/video/metro-movil.mp4" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>
  <div class="metro-copy"><h2 id="metro-title" class="h2">Weima en el metro</h2><p>{TXT}</p></div>
</section>
<div class="podo" aria-hidden="true"></div>

<section class="mov" aria-labelledby="mov-title">
  <div class="sec-head"><h2 id="mov-title" class="h2">Weima en movimiento</h2></div>
  <ul class="mov-grid">{mov}</ul>
</section>

{marca.vitrina()}
<section class="calm" aria-labelledby="calm-title" data-calm>
  <div class="calm-head"><div class="calm-sprite" data-calm-sprite="assets/img/cabeza.webp"><img src="assets/img/cabeza-frente.webp" alt="Weima con la capucha puesta y mirada aburrida" width="360" height="360" loading="lazy"></div></div>
  <div class="calm-copy">
    <h2 id="calm-title" class="h2">Weima no se inmuta.</h2>
    <p>Mueve el cursor. Voltea a verte, pero la cara no le cambia.</p>
    <p class="muted">{TXT}</p>
  </div>
</section>
'''
page('index.html', 'WEIMA', 'WEIMA, skate y streetwear de la Ciudad de México. Drop 01.', home,
     preload='<link rel="preload" href="assets/img/turn-frente.webp" as="image" fetchpriority="high">\n')

# ---------- Colección ----------
chips_t = '<button class="chip" type="button" aria-pressed="true" data-f-tipo="">Todo</button>' + ''.join(
    f'<button class="chip" type="button" aria-pressed="false" data-f-tipo="{t}">{t}</button>' for t in TIPOS)
chips_s = ''.join(f'<button class="chip mono" type="button" aria-pressed="false" data-f-talla="{s}">{s}</button>' for s in TALLAS)
col = f'''
<section class="page-head">
  <h1 class="h1">Drop 01</h1>
  <p class="lede">{TXT}</p>
</section>
<section class="shop shop-col" aria-label="Productos">
  <div class="filters">
    <div class="filter-group" role="group" aria-labelledby="f-tipo"><h2 id="f-tipo" class="filter-h">Prenda</h2><div class="chips">{chips_t}</div></div>
    <div class="filter-group" role="group" aria-labelledby="f-talla"><h2 id="f-talla" class="filter-h">Talla</h2><div class="chips">{chips_s}</div></div>
    <p class="filter-count mono" aria-live="polite" data-f-count>{len(PRODUCTOS)} piezas</p>
  </div>
  <ul class="grid" data-grid>{grid}</ul>
  <p class="grid-empty" data-f-empty hidden>Nada con esos filtros. <button class="link" type="button" data-f-reset>Quitar filtros</button></p>
</section>
'''
page('coleccion.html', 'Drop 01 · WEIMA', 'Colección Drop 01 de WEIMA.', col, 'coleccion.html')

# ---------- Producto ----------
SIZE_TABLE = '''<table class="size-table"><caption class="sr">Medidas en centímetros</caption>
<thead><tr><th scope="col">Talla</th><th scope="col">Pecho</th><th scope="col">Largo</th><th scope="col">Manga</th></tr></thead>
<tbody>''' + ''.join(f'<tr><th scope="row">{s}</th><td>[cm]</td><td>[cm]</td><td>[cm]</td></tr>' for s in ['S', 'M', 'L', 'XL']) + '</tbody></table>'

for p in PRODUCTOS:
    fotos = p['fotos']
    alts = {'prendas/sudadera-3d.webp': 'Sudadera cobalto con capucha crema, render 3D', 'prendas/tabla-3d.webp': 'Tabla con gráfico de WEIMA, render 3D por la base', 'weima-frente.webp': 'Weima con la sudadera, de frente', 'weima-espalda.webp': 'Weima con la sudadera, de espaldas',
            'weima-perfil.webp': 'Weima con la sudadera, de perfil'}
    main_alt = lambda f: alts.get(f, f'{p["nombre"]} {p["color"].lower()}, ilustración de muestra')
    thumbs = ''
    if len(fotos) > 1:
        thumbs = '<div class="thumbs">' + ''.join(
            f'<button type="button" class="thumb" aria-pressed="{"true" if i == 0 else "false"}" data-src="assets/img/{f}" data-alt="{main_alt(f)}"><img src="assets/img/{f}" alt="" width="80" height="80" loading="lazy"><span class="sr">Ver foto {i+1}</span></button>'
            for i, f in enumerate(fotos)) + '</div>'
    sizes = ''.join(
        f'<label class="size"><input type="radio" name="talla" value="{s}"{" checked" if len(p["tallas"]) == 1 else ""} required><span class="mono">{s}</span></label>'
        for s in p['tallas'])
    body = f'''
<div class="pdp">
  <section class="gallery" aria-label="Fotos">
    <div class="gallery-main"><img src="assets/img/{fotos[0]}" alt="{main_alt(fotos[0])}" width="600" height="600" style="view-transition-name: pieza-{p["id"]}" data-gallery-main></div>
    {thumbs}
    <p class="gallery-note mono">Imágenes de muestra. Faltan las fotos reales de la prenda.</p>
  </section>
  <section class="pdp-info" aria-labelledby="pdp-title">
    <p class="pdp-drop"><a href="coleccion.html">Drop 01</a></p>
    <h1 id="pdp-title" class="h1 pdp-title">{p["nombre"]}</h1>
    <p class="pdp-price mono">$[PRECIO] <span class="muted">MXN</span></p>
    <p class="pdp-folio mono">Folio No. ___/150. Se asigna al comprar.</p>
    <form class="pdp-form" data-add data-id="{p["id"]}" data-name="{p["nombre"]}" data-color="{p["color"]}">
      <fieldset class="sizes"><legend>Talla <span class="muted">· {p["color"]}</span></legend><div class="size-row">{sizes}</div></fieldset>
      <p class="form-error" data-size-error hidden>Elige una talla para agregarla.</p>
      <button class="link size-guide-btn" type="button" data-dialog-open="guia">Guía de tallas</button>
      <button class="btn btn-cream btn-wide" type="submit">Agregar al carrito</button>
    </form>
    <div class="pdp-details">
      <details open><summary>Descripción</summary><p>{TXT}</p></details>
      <details><summary>Materiales</summary><p>{P}</p></details>
      <details><summary>Cuidados</summary><p>{P}</p></details>
      <details><summary>Envíos y devoluciones</summary><p>{TXT} <a href="envios.html">Ver políticas</a></p></details>
    </div>
  </section>
</div>
<dialog class="dialog" id="guia" aria-labelledby="guia-title">
  <div class="dialog-in">
    <div class="dialog-head"><h2 id="guia-title" class="h3">Guía de tallas</h2><button class="tool" type="button" data-dialog-close>{icon("cerrar")}<span class="sr">Cerrar</span></button></div>
    {SIZE_TABLE}
    <p class="muted">Medidas de la prenda en plano. {P}</p>
  </div>
</dialog>
'''
    page(f'producto-{p["id"]}.html', f'{p["nombre"]} · Drop 01 · WEIMA', f'{p["nombre"]} {p["color"].lower()} del Drop 01 de WEIMA.', body, 'coleccion.html')


# ---------- Páginas de texto ----------
def text_page(fname, title, h1, inner):
    page(fname, f'{title} · WEIMA', f'{title} de WEIMA.', f'<article class="prose-page"><h1 class="h1">{h1}</h1>{inner}</article>', fname)


text_page('sobre.html', 'Sobre WEIMA', 'Sobre WEIMA', f'''
<div class="about-mark"><img src="assets/img/prendas/sudadera.svg" alt="La mancha de WEIMA: se lee como la cabeza de Weima y como una sudadera" width="400" height="400"></div>
<div class="prose">
<p class="lede">La W y la M de WEIMA son Weima. También son una sudadera.</p>
<p>{TXT}</p>
<h2 class="h3">Weima</h2>
<p>Un braco de Weimar con la capucha puesta. No se inmuta.</p>
<p>{TXT}</p>
</div>
<ul class="calcos" aria-label="Calcomanías de Weima">
<li>{marca.pic("c-weima-patina.webp", "Calcomanía de Weima patinando")}</li>
<li>{marca.pic("c-patineta-base.webp", "Calcomanía de la tabla por la base")}</li>
<li>{marca.pic("c-weima-baila.webp", "Calcomanía de Weima bailando")}</li>
<li>{marca.pic("c-weima-se-sacude.webp", "Calcomanía de Weima sacudiendo la cabeza")}</li>
<li>{marca.pic("c-weima-de-pie.webp", "Calcomanía de Weima de pie")}</li>
<li>{marca.pic("c-weima-barbilla.webp", "Calcomanía de Weima saludando con la barbilla")}</li>
</ul>
<div class="sobre-cine">{marca.video("pelicula", "cine-ancho", 1280, 720, "Película de WEIMA: Weima en patineta, en el andén y bailando")}</div>
<p class="sobre-link"><a class="btn btn-cream" href="marca.html">Ver el brandbook</a></p>''')

text_page('tallas.html', 'Guía de tallas', 'Guía de tallas', f'''
<div class="prose">
<p class="lede">Medidas de la prenda en plano, en centímetros.</p>
<h2 class="h3">Sudaderas y playeras</h2>
{SIZE_TABLE}
<h2 class="h3">Cómo medir</h2>
<p>{TXT}</p>
<p>¿Entre dos tallas? {TXT}</p>
</div>''')

text_page('envios.html', 'Envíos y devoluciones', 'Envíos y devoluciones', f'''
<div class="prose">
<h2 class="h3">Envíos</h2>
<dl class="facts mono"><dt>Cobertura</dt><dd>{P}</dd><dt>Tiempo</dt><dd>{P}</dd><dt>Costo</dt><dd>{P}</dd></dl>
<p>{TXT}</p>
<h2 class="h3">Cambios y devoluciones</h2>
<dl class="facts mono"><dt>Plazo</dt><dd>{P}</dd><dt>Condición</dt><dd>{P}</dd></dl>
<p>{TXT}</p>
</div>''')

text_page('contacto.html', 'Contacto', 'Contacto', f'''
<div class="prose">
<p class="lede">Escríbenos. Contestamos en {P}.</p>
<form class="contact" data-contact novalidate>
  <label>Nombre<input name="nombre" autocomplete="name" required></label>
  <label>Correo<input name="correo" type="email" autocomplete="email" required></label>
  <label>Número de pedido <span class="muted">(si aplica)</span><input name="pedido" inputmode="numeric"></label>
  <label>Mensaje<textarea name="mensaje" rows="5" required></textarea></label>
  <p class="form-error" data-contact-error hidden>Faltan nombre, un correo válido o el mensaje.</p>
  <button class="btn btn-cream" type="submit">Enviar mensaje</button>
  <p class="form-ok" data-contact-ok hidden role="status">Mensaje enviado. Te contestamos al correo que pusiste.</p>
</form>
<dl class="facts mono"><dt>Correo</dt><dd>{P}</dd><dt>Instagram</dt><dd>{P}</dd></dl>
</div>''')

# ---------- Marca (brandbook) ----------
pdf = ROOT / 'assets/WEIMA-brandbook.pdf'
page('marca.html', 'Brandbook · WEIMA', 'Brandbook de WEIMA: personaje, logo, color, letra, gráfica y movimiento, con descargas.', marca.pagina(logo, icon, round(pdf.stat().st_size / 1e6) if pdf.exists() else 0), 'marca.html',
     preload='<link rel="stylesheet" href="assets/marca.css">\n<script type="module" src="assets/marca.js"></script>\n')

print('ok')
