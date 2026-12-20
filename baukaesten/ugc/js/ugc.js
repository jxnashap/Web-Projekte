/* ============================================================
   Baukasten „UGC" · Script (Vanilla, ohne Bibliotheken)
   Module laufen gekapselt: ein Fehler stoppt nie die Reveals.
   ============================================================ */
(() => {
  'use strict';
  const d = document, w = window;
  d.documentElement.classList.add('js');
  const RM = w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, c) => (c || d).querySelector(s);
  const $$ = (s, c) => Array.from((c || d).querySelectorAll(s));
  const run = fn => { try { fn(); } catch (e) { console.error(e); } };
  if (RM) d.documentElement.classList.add('no-auto');

  /* ---- Kopfzeile ---- */
  run(() => {
    const hd = $('.hd'); if (!hd) return;
    let tick = false;
    const upd = () => { tick = false; hd.classList.toggle('is-scrolled', w.scrollY > 20); };
    w.addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(upd); } }, { passive: true });
    upd();
  });

  /* ---- Menü (mobil) ---- */
  run(() => {
    const btn = $('.menu-btn'), nav = $('#mnav'); if (!btn || !nav) return;
    const set = open => {
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? 'Menü schließen' : 'Menü öffnen');
      nav.hidden = !open; d.body.classList.toggle('nav-open', open);
    };
    btn.addEventListener('click', () => set(nav.hidden));
    d.addEventListener('keydown', e => { if (e.key === 'Escape' && !nav.hidden) { set(false); btn.focus(); } });
    $$('a', nav).forEach(a => a.addEventListener('click', () => set(false)));
  });

  /* ---- Reveals ---- */
  run(() => {
    const items = $$('.rv');
    if (!('IntersectionObserver' in w)) return items.forEach(e => e.classList.add('is-in'));
    const io = new IntersectionObserver(es => es.forEach(en => {
      if (!en.isIntersecting) return;
      en.target.classList.add('is-in'); io.unobserve(en.target);
    }), { rootMargin: '0px 0px -6% 0px', threshold: 0.08 });
    items.forEach(el => io.observe(el));
  });

  /* ---- Videos: spielen nur, wenn sichtbar. Bei reduzierter Bewegung nie automatisch. ---- */
  run(() => {
    const vids = $$('video[data-auto]');
    if (!vids.length) return;
    if (RM || !('IntersectionObserver' in w)) { vids.forEach(v => { v.removeAttribute('autoplay'); v.pause(); }); return; }
    const io = new IntersectionObserver(es => es.forEach(en => {
      const v = en.target;
      if (en.isIntersecting && !v.closest('.is-out')) { const p = v.play(); if (p && p.catch) p.catch(() => {}); }
      else v.pause();
    }), { threshold: 0.35 });
    vids.forEach(v => { v.muted = true; io.observe(v); });
    d.addEventListener('visibilitychange', () => { if (d.hidden) vids.forEach(v => v.pause()); });
  });

  /* ---- Portfolio-Filter ---- */
  run(() => {
    const bar = $('[data-filter]'), grid = $('[data-grid]'); if (!bar || !grid) return;
    const btns = $$('button[data-f]', bar), items = $$('[data-cat]', grid);
    const out = $('[data-filter-status]');
    btns.forEach(b => b.addEventListener('click', () => {
      const f = b.dataset.f; let n = 0;
      btns.forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
      items.forEach(it => {
        const show = f === 'alle' || it.dataset.cat.split(' ').includes(f);
        it.classList.toggle('is-out', !show);
        if (show) { n++; it.classList.add('is-in'); }
        const v = $('video', it); if (v && !show) v.pause();
      });
      if (out) out.textContent = n + (n === 1 ? ' Beitrag' : ' Beiträge') + ' sichtbar';
    }));
  });

  /* ---- Lightbox: großes Video mit Bedienelementen ---- */
  run(() => {
    const lb = $('#lb'); if (!lb) return;
    const vid = $('video', lb), ttl = $('[data-lb-t]', lb), txt = $('[data-lb-p]', lb), x = $('.lb-x', lb);
    let last = null;
    const close = () => {
      vid.pause(); vid.removeAttribute('src'); $$('source', vid).forEach(s => s.remove()); vid.load();
      lb.hidden = true; d.body.classList.remove('nav-open');
      if (last) last.focus();
    };
    $$('[data-lb]').forEach(b => b.addEventListener('click', () => {
      last = b;
      const s = d.createElement('source'); s.src = b.dataset.lb; s.type = 'video/mp4';
      $$('source', vid).forEach(o => o.remove()); vid.appendChild(s);
      vid.poster = b.dataset.poster || '';
      ttl.textContent = b.dataset.t || ''; txt.textContent = b.dataset.p || '';
      lb.hidden = false; d.body.classList.add('nav-open');
      vid.load(); if (!RM) { const p = vid.play(); if (p && p.catch) p.catch(() => {}); }
      x.focus();
    }));
    x.addEventListener('click', close);
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    d.addEventListener('keydown', e => {
      if (lb.hidden) return;
      if (e.key === 'Escape') close();
      if (e.key === 'Tab') { /* Fokus bleibt in der Lightbox */
        const f = [x, vid]; const i = f.indexOf(d.activeElement);
        e.preventDefault(); f[(i + (e.shiftKey ? f.length - 1 : 1)) % f.length].focus();
      }
    });
  });

  /* ---- Jahr ---- */
  run(() => $$('[data-year]').forEach(e => { e.textContent = new Date().getFullYear(); }));
})();
