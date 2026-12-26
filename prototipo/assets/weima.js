// WEIMA · JS del prototipo. Sin frameworks. Cada bloque se activa solo si su sección existe.
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- menú móvil ---------- */
const menuBtn = $('.menu-btn');
if (menuBtn) {
  const nav = $('#menu');
  menuBtn.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    menuBtn.setAttribute('aria-expanded', open);
  });
}

/* ---------- hero: giro de Weima + W y M que se vuelven mancha ---------- */
const turn = $('[data-turn]');
if (turn) initTurn(turn);

async function initTurn(el) {
  // el sprite completo se carga después de la primera pintura; en pantallas chicas va la versión ligera
  const big = matchMedia('(min-width: 760px), (min-resolution: 2dppx)').matches;
  const src = new URL(big ? 'img/turn.webp' : 'img/turn-sm.webp', import.meta.url).href;
  const pre = new Image(); pre.src = src;
  pre.decode().then(() => { el.style.setProperty('--sprite', `url(${src})`); el.classList.add('ready'); intro(); }).catch(() => {});
  const { MORPH } = await import('./morph.js');
  const pw = $('#l-w'), pm = $('#l-m');
  const VIEWS = ['De frente', 'Tres cuartos', 'Perfil', 'Tres cuartos de espaldas', 'De espaldas', 'Tres cuartos de espaldas', 'Perfil', 'Tres cuartos'];
  let angle = 0; // grados, 0 = de frente
  const ease = t => t * t * (3 - 2 * t);
  const lerpPath = ([a, b], t) => {
    let d = '';
    for (let i = 0; i < a.length; i += 2) {
      d += (i ? 'L' : 'M') + (a[i] + (b[i] - a[i]) * t).toFixed(1) + ' ' + (a[i + 1] + (b[i + 1] - a[i + 1]) * t).toFixed(1);
    }
    return d + 'Z';
  };
  // W: se vuelve mancha al llegar al perfil (90°) y regresa al volver de frente.
  // M: se vuelve mancha al quedar de espaldas (180°).
  const amount = (a, start, full) => {
    const x = Math.min(a, 360 - a); // 0..180, simétrico
    return ease(Math.max(0, Math.min(1, (x - start) / (full - start))));
  };
  function render() {
    const a = ((angle % 360) + 360) % 360;
    const f = Math.round(a / 45) % 8;
    const k = Math.round(a / 6) % 60;
    el.style.setProperty('--c', k % 10);
    el.style.setProperty('--r', Math.floor(k / 10));
    el.setAttribute('aria-valuenow', f);
    el.setAttribute('aria-valuetext', VIEWS[f]);
    pw.setAttribute('d', lerpPath(MORPH.w, amount(a, 50, 90)));
    pm.setAttribute('d', lerpPath(MORPH.m, amount(a, 140, 180)));
  }
  render();

  // arrastre
  let startX = 0, startAngle = 0, dragging = false;
  el.addEventListener('pointerdown', e => {
    dragging = true; startX = e.clientX; startAngle = angle;
    el.setPointerCapture(e.pointerId); el.classList.add('dragging'); cancelIntro();
  });
  el.addEventListener('pointermove', e => {
    if (!dragging) return;
    angle = startAngle - (e.clientX - startX) * 0.9;
    render();
  });
  const end = () => {
    if (!dragging) return;
    dragging = false; el.classList.remove('dragging');
    // se acomoda en la vista principal más cercana
    const from = angle, to = Math.round(angle / 45) * 45, t0 = performance.now();
    const step = now => {
      const t = Math.min(1, (now - t0) / 220);
      angle = from + (to - from) * ease(t); render();
      if (t < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  };
  el.addEventListener('pointerup', end);
  el.addEventListener('pointercancel', end);
  // teclado
  el.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowUp') angle -= 45;
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') angle += 45;
    else if (e.key === 'Home') angle = 0;
    else return;
    e.preventDefault(); cancelIntro();
    angle = Math.round(angle / 45) * 45; render();
  });

  // un solo momento al cargar: una vuelta completa y se detiene de frente
  let raf = 0;
  function cancelIntro() { cancelAnimationFrame(raf); raf = 0; }
  let touched = false;
  el.addEventListener('pointerdown', () => { touched = true; }, { once: true });
  el.addEventListener('keydown', () => { touched = true; }, { once: true });
  function intro() {
    if (reduced || touched) return;
    const t0 = performance.now() + 250, dur = 2600;
    const step = now => {
      const t = Math.max(0, Math.min(1, (now - t0) / dur));
      angle = 360 * (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
      render();
      if (t < 1) raf = requestAnimationFrame(step); else { angle = 0; render(); }
    };
    raf = requestAnimationFrame(step);
  }
}

/* ---------- animaciones de Weima: la hoja se carga al acercarse y avanza a 12 cuadros por segundo mientras se ve ---------- */
$$('.sprite').forEach(el => {
  const n = +el.dataset.n, cols = 6;
  el.style.setProperty('--rows', Math.ceil(n / cols));
  if (reduced) return;
  let k = 0, timer = 0, ready = false, asked = false;
  new IntersectionObserver(([e]) => {
    clearInterval(timer);
    if (!e.isIntersecting) return;
    if (!asked) {
      asked = true;
      const src = new URL(el.dataset.sprite, location.href).href, im = new Image();
      im.src = src;
      im.decode().then(() => { el.style.setProperty('--sprite', `url(${src})`); el.classList.add('on'); ready = true; }).catch(() => {});
    }
    timer = setInterval(() => {
      if (!ready) return;
      k = (k + 1) % n;
      el.style.setProperty('--c', k % cols); el.style.setProperty('--r', Math.floor(k / cols));
    }, 83);
  }, { rootMargin: '120px' }).observe(el);
});

/* ---------- metro: el video corre solo cuando se ve; con movimiento reducido queda la imagen fija ---------- */
const metro = $('[data-metro]');
if (metro) {
  const v = $('video', metro);
  if (v && !reduced) {
    v.addEventListener('playing', () => metro.classList.add('playing'));
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) {
        if (!v.src) v.src = matchMedia('(max-width: 759px)').matches ? v.dataset.srcMovil : v.dataset.src;
        v.play().catch(() => {});
      } else v.pause();
    }, { threshold: 0.15 }).observe(metro);
  }
}

/* ---------- no se inmuta: la cabeza voltea, la cara no cambia ---------- */
const calm = $('[data-calm]');
if (calm) {
  const img = $('[data-calm-img]', calm);
  const heads = ['assets/img/head1.webp', 'assets/img/head2.webp', 'assets/img/head3.webp'];
  heads.forEach(src => { const i = new Image(); i.src = src; });
  let last = '';
  const look = x => {
    const r = img.getBoundingClientRect();
    const dx = (x - (r.left + r.width / 2)) / (innerWidth / 2); // -1 izq, 1 der
    const k = Math.min(2, Math.floor(Math.abs(dx) * 3));
    const key = k + (dx < 0 ? 'l' : 'r');
    if (key === last) return; last = key;
    img.src = heads[k];
    img.style.transform = dx < 0 && k > 0 ? 'scaleX(-1)' : '';
  };
  calm.addEventListener('pointermove', e => look(e.clientX));
  calm.addEventListener('pointerleave', () => { const r = img.getBoundingClientRect(); look(r.left + r.width / 2); });
}

/* ---------- filtros de colección ---------- */
const grid = $('[data-grid]');
if (grid) {
  const state = { tipo: '', talla: '' };
  const count = $('[data-f-count]'), empty = $('[data-f-empty]');
  const apply = () => {
    let n = 0;
    $$('.card', grid).forEach(c => {
      const ok = (!state.tipo || c.dataset.tipo === state.tipo) && (!state.talla || c.dataset.tallas.split(' ').includes(state.talla));
      c.hidden = !ok; if (ok) n++;
    });
    count.textContent = n === 1 ? '1 pieza' : `${n} piezas`;
    empty.hidden = n > 0;
  };
  $$('[data-f-tipo]').forEach(b => b.addEventListener('click', () => {
    state.tipo = b.dataset.fTipo;
    $$('[data-f-tipo]').forEach(x => x.setAttribute('aria-pressed', x === b));
    apply();
  }));
  $$('[data-f-talla]').forEach(b => b.addEventListener('click', () => {
    const on = b.getAttribute('aria-pressed') !== 'true';
    state.talla = on ? b.dataset.fTalla : '';
    $$('[data-f-talla]').forEach(x => x.setAttribute('aria-pressed', on && x === b));
    apply();
  }));
  $('[data-f-reset]').addEventListener('click', () => {
    state.tipo = ''; state.talla = '';
    $$('[data-f-tipo]').forEach(x => x.setAttribute('aria-pressed', x.dataset.fTipo === ''));
    $$('[data-f-talla]').forEach(x => x.setAttribute('aria-pressed', false));
    apply();
  });
}

/* ---------- galería de producto ---------- */
const main = $('[data-gallery-main]');
if (main) {
  $$('.thumb').forEach(t => t.addEventListener('click', () => {
    main.src = t.dataset.src; main.alt = t.dataset.alt;
    $$('.thumb').forEach(x => x.setAttribute('aria-pressed', x === t));
  }));
}

/* ---------- diálogos ---------- */
$$('[data-dialog-open]').forEach(b => b.addEventListener('click', () => $('#' + b.dataset.dialogOpen).showModal()));
$$('[data-dialog-close]').forEach(b => b.addEventListener('click', () => b.closest('dialog').close()));
$$('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d) d.close(); }));

/* ---------- carrito (en Shopify lo reemplaza la Cart API) ---------- */
const cartEl = $('[data-cart]');
const KEY = 'weima-cart';
const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };
const write = items => localStorage.setItem(KEY, JSON.stringify(items));
let lastFocus = null;

function renderCart() {
  const items = read();
  const n = items.reduce((s, i) => s + i.qty, 0);
  $$('[data-cart-count]').forEach(c => { c.textContent = n; });
  $('[data-cart-n]').textContent = n;
  $('[data-cart-empty]').hidden = n > 0;
  $('[data-cart-pay]').disabled = n === 0;
  $('[data-cart-folio]').textContent = 'No. ' + String(n).padStart(3, '0');
  $('[data-cart-items]').innerHTML = items.map((i, k) => `
    <li class="t-item">
      <b>${i.name}</b><span>$[PRECIO]</span>
      <span>${i.color} · Talla ${i.size}</span>
      <span class="t-qty">
        <button type="button" data-q="${k}" data-d="-1" aria-label="Quitar una ${i.name}"><svg class="icon" aria-hidden="true"><use href="#i-menos"/></svg></button>
        <span aria-label="Cantidad">${i.qty}</span>
        <button type="button" data-q="${k}" data-d="1" aria-label="Agregar una ${i.name}"><svg class="icon" aria-hidden="true"><use href="#i-mas"/></svg></button>
      </span>
    </li>`).join('');
}
function openCart(print) {
  lastFocus = document.activeElement;
  cartEl.hidden = false;
  cartEl.classList.toggle('printing', !!print && !reduced);
  document.body.style.overflow = 'hidden';
  $('.cart-x', cartEl).focus();
}
function closeCart() {
  cartEl.hidden = true; cartEl.classList.remove('printing');
  document.body.style.overflow = '';
  lastFocus?.focus();
}
if (cartEl) {
  renderCart();
  $$('[data-cart-open]').forEach(b => b.addEventListener('click', () => openCart(false)));
  $$('[data-cart-close]', cartEl).forEach(b => b.addEventListener('click', closeCart));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !cartEl.hidden) closeCart(); });
  // mantener el foco dentro del carrito
  cartEl.addEventListener('keydown', e => {
    if (e.key !== 'Tab') return;
    const f = $$('button:not(:disabled), a[href]', cartEl);
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
  $('[data-cart-items]').addEventListener('click', e => {
    const b = e.target.closest('[data-q]'); if (!b) return;
    const items = read(); const it = items[+b.dataset.q];
    it.qty += +b.dataset.d; if (it.qty <= 0) items.splice(+b.dataset.q, 1);
    write(items); renderCart();
    $('.cart-x', cartEl).focus();
  });
}

const addForm = $('[data-add]');
if (addForm) {
  const err = $('[data-size-error]');
  addForm.addEventListener('change', () => { err.hidden = true; });
  addForm.addEventListener('submit', e => {
    e.preventDefault();
    const size = new FormData(addForm).get('talla');
    if (!size) { err.hidden = false; $('input[name=talla]', addForm).focus(); return; }
    const { id, name, color } = addForm.dataset;
    const items = read();
    const found = items.find(i => i.id === id && i.size === size);
    if (found) found.qty++; else items.push({ id, name, color, size, qty: 1 });
    write(items); renderCart();
    $$('[data-cart-count]').forEach(c => { c.classList.remove('bump'); void c.offsetWidth; c.classList.add('bump'); });
    openCart(true);
  });
}

/* ---------- contacto ---------- */
const contact = $('[data-contact]');
if (contact) {
  contact.addEventListener('submit', e => {
    e.preventDefault();
    let bad = null;
    $$('[required]', contact).forEach(f => {
      const ok = f.checkValidity(); f.setAttribute('aria-invalid', !ok); if (!ok && !bad) bad = f;
    });
    $('[data-contact-error]').hidden = !bad;
    if (bad) { bad.focus(); return; }
    contact.reset(); $('[data-contact-ok]').hidden = false;
  });
}
