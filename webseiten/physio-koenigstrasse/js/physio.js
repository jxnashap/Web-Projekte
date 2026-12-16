/* ============================================================
   Baukasten „Physio" · Script (Vanilla, ohne Bibliotheken)
   Jedes Modul läuft gekapselt: ein Fehler stoppt nie die Reveals.
   ============================================================ */
(() => {
  'use strict';
  const d = document, w = window;
  d.documentElement.classList.add('js');
  const RM = w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, c) => (c || d).querySelector(s);
  const $$ = (s, c) => Array.from((c || d).querySelectorAll(s));
  const run = fn => { try { fn(); } catch (e) { console.error(e); } };
  const pad = n => String(n).padStart(2, '0');

  /* ---- Header + Wirbelsäule (Scroll-Fortschritt in 24 Wirbeln) ---- */
  run(() => {
    const hd = $('.hd'), spine = $('.spine');
    const vert = spine ? $$('i', spine) : [];
    let tick = false;
    const upd = () => {
      tick = false;
      if (hd) hd.classList.toggle('is-scrolled', w.scrollY > 20);
      if (vert.length) {
        const max = d.documentElement.scrollHeight - w.innerHeight;
        const n = max > 0 ? Math.round((w.scrollY / max) * vert.length) : 0;
        vert.forEach((v, i) => v.classList.toggle('on', i < n));
      }
    };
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

  /* ---- Reveals und gezeichnete Bewegungslinien ---- */
  run(() => {
    const items = $$('.rv,.draw');
    if (!('IntersectionObserver' in w)) return items.forEach(e => e.classList.add('is-in'));
    const io = new IntersectionObserver(es => es.forEach(en => {
      if (!en.isIntersecting) return;
      en.target.classList.add('is-in'); io.unobserve(en.target);
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.1 });
    items.forEach(el => io.observe(el));
  });

  /* ---- Rezeption „jetzt besetzt" (Europe/Berlin, mehrere Zeitfenster je Tag) ---- */
  run(() => {
    const src = $('[data-hours-src]'), out = $$('[data-open]');
    if (!src || !out.length) return;
    const rows = $$('i[data-days]', src).map(r => ({ days: r.dataset.days.split(',').map(Number), from: r.dataset.from, to: r.dataset.to }));
    const toMin = s => { const m = /(\d{1,2}):(\d{2})/.exec(s); return m ? m[1] * 60 + +m[2] : 0; };
    const now = () => {
      const p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date());
      const g = t => (p.find(x => x.type === t) || {}).value;
      return { day: 'SunMonTueWedThuFriSat'.indexOf(g('weekday')) / 3, min: (+g('hour') % 24) * 60 + +g('minute') };
    };
    const update = () => {
      const n = now();
      const today = rows.filter(r => r.days.includes(n.day)).sort((a, b) => toMin(a.from) - toMin(b.from));
      let state = 'closed', text = 'Rezeption heute nicht besetzt';
      for (const r of today) {
        if (n.min >= toMin(r.from) && n.min < toMin(r.to)) { state = 'open'; text = `Rezeption jetzt besetzt bis ${r.to} Uhr`; break; }
        if (n.min < toMin(r.from)) { state = 'later'; text = `Rezeption heute wieder ab ${r.from} Uhr`; break; }
        text = 'Rezeption für heute nicht mehr besetzt';
      }
      out.forEach(b => { b.dataset.state = state; const t = $('[data-open-text]', b) || b; t.textContent = text; });
      $$('[data-hours] [data-days]').forEach(r => r.classList.toggle('is-today', r.dataset.days.split(',').map(Number).includes(n.day)));
    };
    update(); setInterval(update, 60000);
  });

  /* ---- Atem-Pause: 4 Sekunden ein, 2 halten, 6 aus ---- */
  run(() => {
    const box = $('[data-breath]'); if (!box) return;
    const btn = $('button', box), txt = $('.breath-txt', box), cnt = $('.breath-count', box);
    const PHASEN = [['ein', 'Einatmen', 4], ['halten', 'Halten', 2], ['aus', 'Ausatmen', 6]];
    let timer = null, runde = 0;
    const stop = () => {
      clearTimeout(timer); timer = null; box.classList.remove('ein', 'halten', 'aus');
      txt.textContent = 'Bereit?'; cnt.textContent = ''; btn.textContent = 'Atem-Pause starten'; btn.setAttribute('aria-pressed', 'false');
    };
    const phase = i => {
      const [cls, label, sek] = PHASEN[i];
      box.classList.remove('ein', 'halten', 'aus'); box.classList.add(cls);
      txt.textContent = label;
      let rest = sek;
      const tick = () => {
        cnt.textContent = `${rest} s · Runde ${runde + 1} von 5`;
        if (rest-- > 0) { timer = setTimeout(tick, 1000); return; }
        if (i === PHASEN.length - 1) { runde++; if (runde >= 5) { stop(); txt.textContent = 'Gut gemacht.'; return; } }
        phase((i + 1) % PHASEN.length);
      };
      tick();
    };
    btn.addEventListener('click', () => {
      if (timer) return stop();
      runde = 0; btn.textContent = 'Anhalten'; btn.setAttribute('aria-pressed', 'true'); phase(0);
    });
  });

  /* ---- Körperkarte: Bereich wählen, Anfrage vorbefüllen ---- */
  run(() => {
    const box = $('[data-bodymap]'); if (!box) return;
    const all = $$('[data-zone]', box), out = $('.zone-out', box), go = $('[data-zone-go]', box);
    const set = z => {
      all.forEach(b => b.setAttribute('aria-pressed', b.dataset.zone === z ? 'true' : 'false'));
      out.querySelector('strong').textContent = z;
      out.hidden = false;
      if (go) go.href = go.dataset.base + '?bereich=' + encodeURIComponent(z) + '#anfrage';
    };
    all.forEach(b => {
      b.addEventListener('click', () => set(b.dataset.zone));
      b.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); set(b.dataset.zone); } });
    });
  });
  /* Kontaktformular: Bereich aus der Adresse übernehmen */
  run(() => {
    const sel = $('#bereich'); if (!sel) return;
    const z = new URLSearchParams(location.search).get('bereich');
    if (z && Array.from(sel.options).some(o => o.value === z)) sel.value = z;
  });

  /* ---- Rezept-Rechner: Behandlungsbeginn innerhalb von 28 (dringlich 14) Kalendertagen ---- */
  run(() => {
    const box = $('[data-rezept]'); if (!box) return;
    const dat = $('#rz-datum', box), dr = $('#rz-dringlich', box), out = $('.rz-out', box);
    const fg = $('.fg', box), num = $('.num strong', box), sub = $('.num span', box);
    const L = 2 * Math.PI * 86;
    fg.style.strokeDasharray = L.toFixed(1);
    const heute = new Date(); heute.setHours(0, 0, 0, 0);
    dat.value = `${heute.getFullYear()}-${pad(heute.getMonth() + 1)}-${pad(heute.getDate())}`;
    dat.max = dat.value;
    const fmt = t => t.toLocaleDateString('de-DE', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
    const update = () => {
      const [y, m, t] = dat.value.split('-').map(Number);
      if (!y) return;
      const frist = dr.checked ? 14 : 28;
      const aus = new Date(y, m - 1, t);
      /* vorsichtig gerechnet: Ausstellungstag zählt als Tag 1 */
      const ende = new Date(aus); ende.setDate(ende.getDate() + frist - 1);
      const rest = Math.round((ende - heute) / 864e5);
      const k = Math.max(0, Math.min(1, rest / frist));
      fg.style.strokeDashoffset = (L * (1 - k)).toFixed(1);
      num.textContent = Math.max(0, rest);
      sub.textContent = rest === 1 ? 'Tag übrig' : 'Tage übrig';
      out.innerHTML = '';
      const s = d.createElement('strong');
      if (rest < 0) { s.textContent = 'Die Frist ist abgelaufen.'; out.append(s, d.createElement('br'), 'Bitte sprechen Sie mit Ihrer Ärztin oder Ihrem Arzt über eine neue Verordnung.'); }
      else { s.textContent = `Erster Termin bis spätestens ${fmt(ende)}`; out.append(s, d.createElement('br'), 'Rufen Sie uns am besten gleich an, damit wir rechtzeitig einen Termin finden.'); }
    };
    dat.addEventListener('change', update); dr.addEventListener('change', update);
    update();
  });

  /* ---- Zwei-Klick-Einbindung (Karte): lädt erst nach Klick ---- */
  run(() => $$('[data-embed]').forEach(box => {
    const b = $('button', box); if (!b) return;
    b.addEventListener('click', () => {
      const f = d.createElement('iframe');
      f.src = box.dataset.embed; f.title = box.dataset.title || 'Karte'; f.loading = 'lazy';
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      box.replaceChildren(f); f.focus();
    });
  }));

  run(() => $$('[data-year]').forEach(e => { e.textContent = new Date().getFullYear(); }));
})();
