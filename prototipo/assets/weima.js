// WEIMA · JS del prototipo. Sin frameworks ni dependencias.
// Cada pieza es una función que recibe su elemento; al final se monta solo lo que existe en la página.

/* ---------- utilidades ---------- */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = t => t * t * (3 - 2 * t);
const mount = (sel, fn) => $$(sel).forEach(el => fn(el));

/** Avisa cuando el elemento entra o sale de la vista. Devuelve el observador. */
function watch(el, fn, opts) {
  const io = new IntersectionObserver(([e]) => fn(e.isIntersecting, io), opts);
  io.observe(el);
  return io;
}
/** Carga y decodifica una imagen antes de usarla como fondo, para que no parpadee. */
function preload(src) {
  const im = new Image();
  im.src = src;
  return im.decode().then(() => src);
}
/** Cambia el DOM con transición de vista cuando el navegador la tiene. */
function swap(fn) {
  if (reduced || !document.startViewTransition) fn();
  else document.startViewTransition(fn);
}

/* ---------- encabezado: línea al bajar y menú móvil ---------- */
function header(el) {
  const btn = $('.menu-btn', el), nav = $('#menu');
  const setOpen = open => {
    nav.classList.toggle('open', open);
    btn.setAttribute('aria-expanded', open);
    document.body.style.overflow = open ? 'hidden' : '';
  };
  btn.addEventListener('click', () => setOpen(!nav.classList.contains('open')));
  nav.addEventListener('click', e => { if (e.target.closest('a')) setOpen(false); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && nav.classList.contains('open')) { setOpen(false); btn.focus(); }
  });
  matchMedia('(min-width: 760px)').addEventListener('change', e => { if (e.matches) setOpen(false); });

  let low = false;
  const onScroll = () => {
    const now = scrollY > 8;
    if (now !== low) { low = now; el.classList.toggle('bajo', low); }
  };
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();
}

/* ---------- hero: giro de Weima con inercia + la W y la M que se vuelven mancha ---------- */
async function turn(el) {
  const VIEWS = ['De frente', 'Tres cuartos', 'Perfil', 'Tres cuartos de espaldas', 'De espaldas', 'Tres cuartos de espaldas', 'Perfil', 'Tres cuartos'];
  const STEP = 45;         // vistas principales, donde se acomoda al soltar
  const PX_TO_DEG = 0.9;   // grados por pixel arrastrado
  const FRICTION = 0.94;   // cuánto conserva la velocidad en cada cuadro

  const { MORPH } = await import('./morph.js');
  const pw = $('#l-w'), pm = $('#l-m');
  const lerpPath = ([a, b], t) => {
    let d = '';
    for (let i = 0; i < a.length; i += 2) {
      d += (i ? 'L' : 'M') + (a[i] + (b[i] - a[i]) * t).toFixed(1) + ' ' + (a[i + 1] + (b[i + 1] - a[i + 1]) * t).toFixed(1);
    }
    return d + 'Z';
  };
  // W: se vuelve mancha al llegar al perfil (90°). M: al quedar de espaldas (180°).
  const amount = (a, start, full) => smooth(clamp((Math.min(a, 360 - a) - start) / (full - start), 0, 1));

  let angle = 0, raf = 0, shown = -1, touched = false;
  function render() {
    const a = ((angle % 360) + 360) % 360;
    const k = Math.round(a / 6) % 60;
    if (k !== shown) {
      shown = k;
      el.style.setProperty('--c', k % 10);
      el.style.setProperty('--r', Math.floor(k / 10));
      const f = Math.round(a / STEP) % 8;
      el.setAttribute('aria-valuenow', f);
      el.setAttribute('aria-valuetext', VIEWS[f]);
    }
    pw.setAttribute('d', lerpPath(MORPH.w, amount(a, 50, 90)));
    pm.setAttribute('d', lerpPath(MORPH.m, amount(a, 140, 180)));
  }
  const stop = () => { cancelAnimationFrame(raf); raf = 0; };
  function glide(to, ms) {
    stop();
    const from = angle, t0 = performance.now();
    const step = now => {
      const t = clamp((now - t0) / ms, 0, 1);
      angle = from + (to - from) * (1 - Math.pow(1 - t, 3));
      render();
      if (t < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }
  render();

  // arrastre: sigue al dedo, conserva el impulso al soltar y se acomoda en la vista más cercana
  let dragging = false, lastX = 0, lastT = 0, speed = 0;
  el.addEventListener('pointerdown', e => {
    dragging = true; touched = true; lastX = e.clientX; lastT = e.timeStamp; speed = 0;
    el.setPointerCapture(e.pointerId); el.classList.add('dragging'); stop();
  });
  el.addEventListener('pointermove', e => {
    if (!dragging) return;
    const dx = e.clientX - lastX, dt = Math.max(1, e.timeStamp - lastT);
    angle -= dx * PX_TO_DEG;
    speed = speed * 0.6 + (-dx * PX_TO_DEG / dt) * 16 * 0.4; // grados por cuadro, suavizado
    lastX = e.clientX; lastT = e.timeStamp;
    render();
  });
  const release = () => {
    if (!dragging) return;
    dragging = false; el.classList.remove('dragging');
    if (reduced || Math.abs(speed) < 1) return glide(Math.round(angle / STEP) * STEP, 240);
    const coast = () => {
      angle += speed; speed *= FRICTION; render();
      if (Math.abs(speed) > 0.6) raf = requestAnimationFrame(coast);
      else glide(Math.round(angle / STEP) * STEP, 320);
    };
    raf = requestAnimationFrame(coast);
  };
  el.addEventListener('pointerup', release);
  el.addEventListener('pointercancel', release);

  el.addEventListener('keydown', e => {
    const base = Math.round(angle / STEP) * STEP;
    let to;
    if (e.key === 'ArrowRight' || e.key === 'ArrowUp') to = base - STEP;
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') to = base + STEP;
    else if (e.key === 'Home') to = 0;
    else return;
    e.preventDefault(); touched = true;
    if (reduced) { stop(); angle = to; render(); } else glide(to, 260);
  });

  // un solo momento al cargar: una vuelta completa y se detiene de frente
  function intro() {
    if (reduced || touched) return;
    const t0 = performance.now() + 250, dur = 2600;
    const step = now => {
      const t = clamp((now - t0) / dur, 0, 1);
      angle = 360 * (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
      render();
      if (t < 1) raf = requestAnimationFrame(step); else { angle = 0; render(); }
    };
    raf = requestAnimationFrame(step);
  }

  // la hoja completa se carga después de la primera pintura; en pantallas chicas va la ligera
  const big = matchMedia('(min-width: 760px), (min-resolution: 2dppx)').matches;
  preload(new URL(big ? 'img/turn.webp' : 'img/turn-sm.webp', import.meta.url).href)
    .then(src => { el.style.setProperty('--sprite', `url(${src})`); el.classList.add('ready'); intro(); })
    .catch(() => {});
}

/* ---------- cinta: se acelera con el scroll y vuelve sola a su paso ---------- */
function marquee(el) {
  if (reduced) return;
  const tracks = $$('.mq-track', el).map(t => t.getAnimations()[0]).filter(Boolean);
  if (!tracks.length) return;
  let rate = 1, lastY = scrollY, raf = 0;
  const tick = () => {
    rate += (1 - rate) * 0.06;
    if (Math.abs(rate - 1) < 0.01) { rate = 1; raf = 0; } else raf = requestAnimationFrame(tick);
    tracks.forEach(a => { a.playbackRate = rate; });
  };
  addEventListener('scroll', () => {
    const dy = scrollY - lastY; lastY = scrollY;
    rate = clamp(rate + dy * 0.02, -3, 5);
    if (!raf) raf = requestAnimationFrame(tick);
  }, { passive: true });
}

/* ---------- etiqueta del drop: se mece la primera vez que entra a la vista ---------- */
function tag(el) {
  if (reduced) return;
  watch(el, (seen, io) => {
    if (!seen) return;
    io.disconnect();
    el.classList.add('mece');
    el.addEventListener('animationend', () => el.classList.remove('mece'), { once: true });
  }, { threshold: 0.6 });
}

/* ---------- animaciones de Weima: la hoja se carga al acercarse y corre a 12 cuadros por segundo mientras se ve ---------- */
function sprite(el) {
  const n = +el.dataset.n, cols = 6, FPS = 12;
  el.style.setProperty('--rows', Math.ceil(n / cols));
  if (reduced) return;
  let k = 0, timer = 0, ready = false, asked = false;
  watch(el, seen => {
    clearInterval(timer);
    if (!seen) return;
    if (!asked) {
      asked = true;
      preload(new URL(el.dataset.sprite, location.href).href)
        .then(src => { el.style.setProperty('--sprite', `url(${src})`); el.classList.add('on'); ready = true; })
        .catch(() => {});
    }
    timer = setInterval(() => {
      if (!ready || document.hidden) return;
      k = (k + 1) % n;
      el.style.setProperty('--c', k % cols);
      el.style.setProperty('--r', Math.floor(k / cols));
    }, 1000 / FPS);
  }, { rootMargin: '120px' });
}

/* ---------- metro: el video corre solo cuando se ve; con movimiento reducido queda la imagen fija ---------- */
function metro(el) {
  const v = $('video', el);
  if (!v || reduced) return;
  v.addEventListener('playing', () => el.classList.add('playing'));
  watch(el, seen => {
    if (!seen) return v.pause();
    if (!v.src) v.src = matchMedia('(max-width: 759px)').matches ? v.dataset.srcMovil : v.dataset.src;
    v.play().catch(() => {});
  }, { threshold: 0.15 });
}

/* ---------- videos con botón: se reproducen al pedirlo y se pausan al salir de la vista ---------- */
function cine(el) {
  const v = $('video', el), b = $('[data-cine-btn]', el);
  const sync = () => { el.classList.toggle('corre', !v.paused); b.textContent = v.paused ? 'Reproducir' : 'Pausar'; };
  b.addEventListener('click', () => { if (v.paused) v.play().catch(() => {}); else v.pause(); });
  watch(el, (near, io) => { if (near) { io.disconnect(); v.poster = v.dataset.poster; } }, { rootMargin: '400px' });
  v.addEventListener('play', sync); v.addEventListener('pause', sync);
  watch(el, seen => { if (!seen) v.pause(); });
}

/* ---------- no se inmuta: voltea a verte con el cursor (o con el scroll en pantallas táctiles); la cara no cambia ---------- */
function calm(el) {
  const box = $('[data-calm-sprite]', el);
  if (!box || reduced) return;
  const FRAMES = 23, MID = 11, cols = 6;
  let target = MID, now = MID, shown = MID, raf = 0, loaded = false;
  const paint = k => {
    box.style.setProperty('--c', k % cols);
    box.style.setProperty('--r', Math.floor(k / cols));
  };
  const tick = () => {
    now += (target - now) * 0.14;   // la cabeza va detrás del cursor, sin prisa
    const k = Math.round(now);
    if (k !== shown) { shown = k; paint(k); }
    raf = Math.abs(target - now) > 0.05 ? requestAnimationFrame(tick) : 0;
  };
  const look = dx => {              // dx: -1 izquierda, 1 derecha
    target = MID + clamp(dx, -1, 1) * MID;
    if (!raf && loaded) raf = requestAnimationFrame(tick);
  };
  const center = () => { const r = box.getBoundingClientRect(); return r.left + r.width / 2; };

  watch(el, (seen, io) => {
    if (!seen) return;
    io.disconnect();
    preload(new URL(box.dataset.calmSprite, location.href).href)
      .then(src => { box.style.setProperty('--sprite', `url(${src})`); paint(MID); box.classList.add('on'); loaded = true; })
      .catch(() => {});
  }, { rootMargin: '200px' });

  if (matchMedia('(hover: hover)').matches) {
    addEventListener('pointermove', e => {
      const r = el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) return;
      look((e.clientX - center()) / (innerWidth * 0.4));
    }, { passive: true });
    el.addEventListener('pointerleave', () => look(0));
  } else {
    // sin cursor: sigue el paso de la sección por la pantalla
    addEventListener('scroll', () => {
      const r = el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) return;
      look(((r.top + r.height / 2) / innerHeight - 0.5) * -2.2);
    }, { passive: true });
  }
}

/* ---------- filtros de colección ---------- */
function filters(grid) {
  const state = { tipo: '', talla: '' };
  const count = $('[data-f-count]'), empty = $('[data-f-empty]');
  const tipos = $$('[data-f-tipo]'), tallas = $$('[data-f-talla]');
  const apply = () => swap(() => {
    let n = 0;
    $$('.card', grid).forEach(c => {
      const ok = (!state.tipo || c.dataset.tipo === state.tipo) && (!state.talla || c.dataset.tallas.split(' ').includes(state.talla));
      c.hidden = !ok; if (ok) n++;
    });
    tipos.forEach(b => b.setAttribute('aria-pressed', b.dataset.fTipo === state.tipo));
    tallas.forEach(b => b.setAttribute('aria-pressed', b.dataset.fTalla === state.talla));
    count.textContent = n === 1 ? '1 pieza' : `${n} piezas`;
    empty.hidden = n > 0;
  });
  tipos.forEach(b => b.addEventListener('click', () => { state.tipo = b.dataset.fTipo; apply(); }));
  tallas.forEach(b => b.addEventListener('click', () => { state.talla = state.talla === b.dataset.fTalla ? '' : b.dataset.fTalla; apply(); }));
  $('[data-f-reset]').addEventListener('click', () => { state.tipo = ''; state.talla = ''; apply(); });
}

/* ---------- galería de producto ---------- */
function gallery(main) {
  const thumbs = $$('.thumb');
  thumbs.forEach(t => t.addEventListener('click', () => {
    if (t.getAttribute('aria-pressed') === 'true') return;
    swap(() => {
      main.src = t.dataset.src; main.alt = t.dataset.alt;
      thumbs.forEach(x => x.setAttribute('aria-pressed', x === t));
    });
  }));
}

/* ---------- diálogos ---------- */
function dialogs() {
  mount('[data-dialog-open]', b => b.addEventListener('click', () => $('#' + b.dataset.dialogOpen).showModal()));
  mount('[data-dialog-close]', b => b.addEventListener('click', () => b.closest('dialog').close()));
  mount('dialog', d => d.addEventListener('click', e => { if (e.target === d) d.close(); }));
}

/* ---------- carrito (en Shopify lo reemplaza la Cart API) ---------- */
const store = {
  KEY: 'weima-cart',
  read() { try { return JSON.parse(localStorage.getItem(this.KEY)) || []; } catch { return []; } },
  write(items) { try { localStorage.setItem(this.KEY, JSON.stringify(items)); } catch { /* sin almacenamiento: el carrito dura lo que la página */ } },
};
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

function cart(el) {
  const outside = [$('.site-header'), $('main'), $('.calle'), $('.site-footer')].filter(Boolean);
  let lastFocus = null;

  function render() {
    const items = store.read();
    const n = items.reduce((s, i) => s + i.qty, 0);
    $$('[data-cart-count]').forEach(c => { c.textContent = n; });
    $('[data-cart-n]').textContent = n;
    $('[data-cart-empty]').hidden = n > 0;
    $('[data-cart-pay]').disabled = n === 0;
    $('[data-cart-folio]').textContent = 'No. ' + String(n).padStart(3, '0');
    $('[data-cart-items]').innerHTML = items.map((i, k) => `
    <li class="t-item">
      <b>${esc(i.name)}</b><span>$[PRECIO]</span>
      <span>${esc(i.color)} · Talla ${esc(i.size)}</span>
      <span class="t-qty">
        <button type="button" data-q="${k}" data-d="-1" aria-label="Quitar una ${esc(i.name)}"><svg class="icon" aria-hidden="true"><use href="#i-menos"/></svg></button>
        <span aria-label="Cantidad">${i.qty}</span>
        <button type="button" data-q="${k}" data-d="1" aria-label="Agregar una ${esc(i.name)}"><svg class="icon" aria-hidden="true"><use href="#i-mas"/></svg></button>
      </span>
    </li>`).join('');
  }
  function open(print) {
    lastFocus = document.activeElement;
    el.hidden = false;
    el.classList.toggle('printing', !!print && !reduced);
    outside.forEach(o => { o.inert = true; });
    document.body.style.overflow = 'hidden';
    $('.cart-x', el).focus();
  }
  function close() {
    el.hidden = true; el.classList.remove('printing');
    outside.forEach(o => { o.inert = false; });
    document.body.style.overflow = '';
    lastFocus?.focus();
  }
  function bump() {
    $$('[data-cart-count]').forEach(c => { c.classList.remove('bump'); void c.offsetWidth; c.classList.add('bump'); });
  }

  render();
  mount('[data-cart-open]', b => b.addEventListener('click', () => open(false)));
  $$('[data-cart-close]', el).forEach(b => b.addEventListener('click', close));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !el.hidden) close(); });
  $('[data-cart-items]').addEventListener('click', e => {
    const b = e.target.closest('[data-q]'); if (!b) return;
    const items = store.read(), k = +b.dataset.q, d = +b.dataset.d;
    items[k].qty += d;
    if (items[k].qty <= 0) items.splice(k, 1);
    store.write(items); render();
    // el foco vuelve al mismo botón si la pieza sigue en el ticket
    ($(`[data-q="${k}"][data-d="${d}"]`, el) || $('.cart-x', el)).focus();
  });
  addEventListener('storage', e => { if (e.key === store.KEY) render(); });   // otra pestaña cambió el carrito

  mount('[data-add]', form => {
    const err = $('[data-size-error]');
    form.addEventListener('change', () => { err.hidden = true; });
    form.addEventListener('submit', e => {
      e.preventDefault();
      const size = new FormData(form).get('talla');
      if (!size) { err.hidden = false; $('input[name=talla]', form).focus(); return; }
      const { id, name, color } = form.dataset;
      const items = store.read();
      const found = items.find(i => i.id === id && i.size === size);
      if (found) found.qty++; else items.push({ id, name, color, size, qty: 1 });
      store.write(items); render(); bump(); open(true);
    });
  });
}

/* ---------- contacto ---------- */
function contact(form) {
  const error = $('[data-contact-error]'), ok = $('[data-contact-ok]');
  const check = f => { const good = f.checkValidity(); f.setAttribute('aria-invalid', !good); return good; };
  // el aviso se quita en cuanto se corrige el campo
  form.addEventListener('input', e => { if (e.target.getAttribute('aria-invalid') === 'true') check(e.target); });
  form.addEventListener('submit', e => {
    e.preventDefault();
    const bad = $$('[required]', form).filter(f => !check(f));
    error.hidden = !bad.length; ok.hidden = true;
    if (bad.length) return bad[0].focus();
    form.reset(); ok.hidden = false;
  });
}

/* ---------- montaje ---------- */
mount('.site-header', header);
mount('[data-turn]', turn);
mount('.marquee', marquee);
mount('.tag', tag);
mount('.sprite', sprite);
mount('[data-metro]', metro);
mount('[data-cine]', cine);
mount('[data-calm]', calm);
mount('[data-grid]', filters);
mount('[data-gallery-main]', gallery);
mount('[data-cart]', cart);
mount('[data-contact]', contact);
dialogs();
