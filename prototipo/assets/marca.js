// WEIMA · JS de la página Marca: esquina que gira, letra a mancha, copiar color, probador de letra, patrones y tablero de calcomanías.
import { MORPH } from './morph.js';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
/** Deja marcado un solo botón del grupo. */
const press = (all, on) => all.forEach(b => b.setAttribute('aria-pressed', b === on));

/* esquina: 60 vistas, una vuelta cada 5 pantallas de scroll */
const esq = $('[data-esquina]');
// la hoja se pide al primer scroll, o unos segundos después de cargar, para no estorbar la primera pintura
const hoja = () => { if (esq) esq.style.setProperty('--hoja', `url(${new URL('img/marca/esquina.webp', import.meta.url)})`); };
addEventListener('scroll', hoja, { once: true, passive: true });
addEventListener('load', () => setTimeout(hoja, 4000));
if (esq && !reduced) {
  let busy = false;
  const turn = () => {
    busy = false;
    const k = Math.round(scrollY / innerHeight * 12) % 60;
    esq.style.setProperty('--c', k % 10); esq.style.setProperty('--r', Math.floor(k / 10));
  };
  addEventListener('scroll', () => { if (!busy) { busy = true; requestAnimationFrame(turn); } }, { passive: true });
}

/* la W y la M pasan de letra a mancha */
const range = $('[data-morfo]');
if (range) {
  const w = $('#l-w'), m = $('#l-m');
  const path = ([a, b], t) => {
    let d = '';
    for (let i = 0; i < a.length; i += 2) d += (i ? 'L' : 'M') + (a[i] + (b[i] - a[i]) * t).toFixed(1) + ' ' + (a[i + 1] + (b[i + 1] - a[i + 1]) * t).toFixed(1);
    return d + 'Z';
  };
  const draw = () => { const t = range.value / 100, s = t * t * (3 - 2 * t); w.setAttribute('d', path(MORPH.w, s)); m.setAttribute('d', path(MORPH.m, s)); };
  range.addEventListener('input', draw);
  // la primera vez que se ve, lo hace solo para enseñar de qué se trata
  if (!reduced) new IntersectionObserver(([e], io) => {
    if (!e.isIntersecting) return;
    io.disconnect();
    let t0 = 0, mine = true;
    range.addEventListener('pointerdown', () => { mine = false; }, { once: true });
    range.addEventListener('keydown', () => { mine = false; }, { once: true });
    const step = now => {
      t0 ||= now;
      const t = clamp((now - t0 - 400) / 1100, 0, 1);
      if (!mine) return;
      range.value = t * 100; draw();
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, { threshold: .8 }).observe($('.morfo'));
}

/* color: copiar el código */
const aviso = $('[data-hex-aviso]');
$$('[data-hex]').forEach(b => b.addEventListener('click', async () => {
  const txt = $('[data-hex-txt]', b), hex = b.dataset.hex;
  try { await navigator.clipboard.writeText(hex); } catch { return; }
  txt.textContent = 'Copiado'; b.classList.add('copiado'); aviso.textContent = `${hex} copiado`;
  clearTimeout(b.t); b.t = setTimeout(() => { txt.textContent = hex; b.classList.remove('copiado'); }, 1400);
}));

/* letra: cambia el corte de la fuente */
const cortes = $$('[data-corte]'), entrada = $('.letra-in');
// la fuente completa (73 KB) baja al acercarse
if (entrada) new IntersectionObserver(([e], io) => { if (e.isIntersecting) { io.disconnect(); entrada.classList.add('completa'); } }, { rootMargin: '600px' }).observe(entrada);
cortes.forEach(b => b.addEventListener('click', () => {
  press(cortes, b);
  const c = b.dataset.corte;
  entrada.style.fontFeatureSettings = c === 'normal' ? 'normal' : `"${c}"`;
  if (c !== 'normal') entrada.value = entrada.value.toUpperCase();   // esos cortes solo existen en mayúsculas
}));

/* patrones */
const pats = $$('[data-pat]'), patron = $('[data-patron]');
pats.forEach(b => b.addEventListener('click', () => { press(pats, b); patron.dataset.patron = b.dataset.pat; }));

/* tablero: arrastrar con el dedo o el cursor, o mover con las flechas */
const board = $('[data-tablero]');
let top = 1;
$$('[data-calco]').forEach(el => {
  let ox = 0, oy = 0;
  const place = (x, y) => {
    const B = board.getBoundingClientRect(), w = el.offsetWidth, h = el.offsetHeight;
    el.style.left = clamp(x, -w * .4, B.width - w * .6) + 'px';
    el.style.top = clamp(y, -h * .3, B.height - h * .6) + 'px';
  };
  el.addEventListener('pointerdown', e => {
    const B = board.getBoundingClientRect();
    el.style.height = el.offsetHeight + 'px';
    ox = e.clientX - B.left - el.offsetLeft; oy = e.clientY - B.top - el.offsetTop;
    el.setPointerCapture(e.pointerId); el.classList.add('agarrada'); el.style.zIndex = ++top;
  });
  el.addEventListener('pointermove', e => {
    if (!el.classList.contains('agarrada')) return;
    const B = board.getBoundingClientRect();
    place(e.clientX - B.left - ox, e.clientY - B.top - oy);
  });
  const drop = () => {
    if (!el.classList.contains('agarrada')) return;
    el.classList.remove('agarrada');
    el.style.setProperty('--g', (Math.random() * 16 - 8).toFixed(1) + 'deg');   // cada vez cae un poco chueca
  };
  el.addEventListener('pointerup', drop);
  el.addEventListener('pointercancel', drop);
  el.addEventListener('keydown', e => {
    const d = { ArrowLeft: [-20, 0], ArrowRight: [20, 0], ArrowUp: [0, -20], ArrowDown: [0, 20] }[e.key];
    if (!d) return;
    e.preventDefault(); el.style.zIndex = ++top;
    place(el.offsetLeft + d[0], el.offsetTop + d[1]);
  });
});
