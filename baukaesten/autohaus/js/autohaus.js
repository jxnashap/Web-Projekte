/* ============================================================
   Baukasten „Autohaus" · Script (Vanilla, ohne Bibliotheken)
   Jedes Modul läuft gekapselt: ein Fehler stoppt nie die Reveals.
   ============================================================ */
(() => {
  'use strict';
  const d = document, w = window, de = d.documentElement;
  de.classList.add('js');
  const RM = w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const CN = navigator.connection || {};
  const LOW = !!CN.saveData || /(^|-)2g$/.test(CN.effectiveType || '');
  const $ = (s, c) => (c || d).querySelector(s);
  const $$ = (s, c) => Array.from((c || d).querySelectorAll(s));
  const run = fn => { try { fn(); } catch (e) { console.error(e); } };
  const pad = n => String(n).padStart(2, '0');

  /* ---- Header: Hintergrund beim Scrollen, Fortschritt als Tankanzeige ---- */
  run(() => {
    const hd = $('.hd'); if (!hd) return;
    const bar = $('.hd-progress', hd);
    let tick = false;
    const upd = () => {
      tick = false;
      hd.classList.toggle('is-scrolled', w.scrollY > 24);
      if (bar) {
        const max = d.documentElement.scrollHeight - w.innerHeight;
        bar.style.setProperty('--p', max > 0 ? Math.min(1, w.scrollY / max).toFixed(4) : 0);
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

  /* ---- Reveals, Tachos, Kilometerzähler, Kontrollleuchten: ein Observer ---- */
  const gauge = el => {
    const v = +el.dataset.value, max = +el.dataset.max || 100;
    const k = Math.max(0, Math.min(1, v / max));
    const needle = $('.g-needle', el), fill = $('.g-fill', el), val = $('.g-val', el);
    if (needle) needle.style.transform = `rotate(${-135 + 270 * k}deg)`;
    if (fill) fill.style.setProperty('--len', (fill.getTotalLength() * k).toFixed(1));
    if (val && !RM) {
      const t0 = performance.now(), dur = 1600;
      const step = now => {
        const p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 3);
        val.textContent = Math.round(v * e) + (el.dataset.suffix || '');
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }
  };
  const odo = el => $$('.odo-d span', el).forEach(s => { s.style.transform = `translateY(${-1.3 * +s.dataset.to}em)`; });
  const lamps = el => {
    const all = $$('.lamp', el);
    if (RM) return all.forEach(l => l.classList.add('is-on'));
    /* Zündung an: alle Leuchten kurz an, dann nacheinander dauerhaft */
    all.forEach(l => l.classList.add('is-on'));
    setTimeout(() => all.forEach(l => l.classList.remove('is-on')), 420);
    all.forEach((l, i) => setTimeout(() => l.classList.add('is-on'), 760 + i * 200));
  };
  run(() => {
    const items = $$('.rv,[data-gauge],[data-odo],[data-lamps]');
    const act = el => {
      el.classList.add('is-in');
      if (el.hasAttribute('data-gauge')) gauge(el);
      if (el.hasAttribute('data-odo')) odo(el);
      if (el.hasAttribute('data-lamps')) lamps(el);
    };
    if (!('IntersectionObserver' in w)) return items.forEach(act);
    const io = new IntersectionObserver(es => es.forEach(en => {
      if (!en.isIntersecting) return;
      act(en.target); io.unobserve(en.target);
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
    items.forEach(el => io.observe(el));
  });

  /* ---- H-Schaltung: Knauf folgt dem Schritt, der gerade im Blick ist ---- */
  run(() => {
    const box = $('[data-gearbox]'); if (!box) return;
    const knob = $('.knob', box), steps = $$('.step', box), labels = $$('.gate text', box);
    const POS = { 1: [60, 60], 2: [60, 240], 3: [150, 60], N: [150, 150] };
    const set = g => {
      const [x, y] = POS[g] || POS.N;
      if (knob) knob.style.transform = `translate(${x - 150}px, ${y - 150}px)`;
      steps.forEach(s => s.classList.toggle('is-active', s.dataset.gear === String(g)));
      labels.forEach(t => t.classList.toggle('on', t.dataset.gear === String(g)));
    };
    set('N');
    if (!('IntersectionObserver' in w)) return set(1);
    const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) set(en.target.dataset.gear); }),
      { rootMargin: '-40% 0px -45% 0px' });
    steps.forEach(s => io.observe(s));
  });

  /* ---- Öffnungszeiten: heute markieren, „Jetzt geöffnet" (Europe/Berlin) ---- */
  run(() => {
    const lists = $$('[data-hours]'), out = $$('[data-open]');
    if (!lists.length && !out.length) return;
    const now = () => {
      const p = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Berlin', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date());
      const g = t => (p.find(x => x.type === t) || {}).value;
      return { day: 'SunMonTueWedThuFriSat'.indexOf(g('weekday')) / 3, min: (+g('hour') % 24) * 60 + +g('minute') };
    };
    const toMin = s => { const m = /(\d{1,2}):(\d{2})/.exec(s || ''); return m ? m[1] * 60 + +m[2] : null; };
    const update = () => {
      const n = now(); let state = 'closed', text = 'Heute geschlossen';
      const rows = $$('[data-days]', lists[0] || $('[data-hours-src]') || d);
      lists.forEach(l => $$('[data-days]', l).forEach(r => r.classList.toggle('is-today', r.dataset.days.split(',').map(Number).includes(n.day))));
      for (const r of rows) {
        if (!r.dataset.days.split(',').map(Number).includes(n.day)) continue;
        const o = toMin(r.dataset.from), c = toMin(r.dataset.to);
        if (o === null) { text = r.dataset.note || text; state = /geschlossen/i.test(text) ? 'closed' : 'later'; continue; }
        if (n.min >= o && n.min < c) { state = 'open'; text = `Jetzt geöffnet bis ${r.dataset.to} Uhr`; break; }
        if (n.min < o) { state = 'later'; text = `Heute ab ${r.dataset.from} Uhr geöffnet`; break; }
        text = 'Für heute geschlossen';
      }
      out.forEach(b => { b.dataset.state = state; const t = $('[data-open-text]', b) || b; t.textContent = text; });
    };
    update(); setInterval(update, 60000);
  });

  /* ---- HU-Planer: Plakette drehen, Tage zählen, Kalendereintrag ---- */
  run(() => {
    const box = $('[data-hu]'); if (!box) return;
    const mSel = $('#hu-monat', box), ySel = $('#hu-jahr', box), out = $('.hu-out', box);
    const ring = $('.ring', box), disc = $('.disc', box), yr = $('.hu-year', box), ics = $('[data-ics]', box);
    /* Farbfolge der Prüfplakette nach Fälligkeitsjahr (StVZO Anlage IX): 2026 blau, 2027 gelb … */
    const FARBEN = [['Blau', '#2f6fb5', '#fff'], ['Gelb', '#e7c63c', '#1a1a1a'], ['Braun', '#8a5a3b', '#fff'],
      ['Rosa', '#e79ab4', '#1a1a1a'], ['Grün', '#3f9a52', '#fff'], ['Orange', '#e0782a', '#1a1a1a']];
    const farbe = y => FARBEN[(((y - 2026) % 6) + 6) % 6];
    const MON = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];
    const today = new Date(); const y0 = today.getFullYear();
    for (let y = y0 - 1; y <= y0 + 3; y++) ySel.add(new Option(y, y, false, y === y0 + 1));
    mSel.value = String(today.getMonth() + 1);
    const update = () => {
      const m = +mSel.value, y = +ySel.value, [name, hex, ink] = farbe(y);
      /* Fällig bis Ende des Monats; Monatszahl steht oben (12 Uhr) */
      if (ring) ring.style.transform = `rotate(${-(m % 12) * 30}deg)`;
      if (disc) disc.setAttribute('fill', hex);
      if (yr) { yr.textContent = String(y).slice(-2); yr.setAttribute('fill', ink); }
      $$('.ring text', box).forEach(t => t.setAttribute('fill', ink));
      const ende = new Date(y, m, 0, 23, 59);
      const tage = Math.ceil((ende - today) / 864e5);
      const was = `HU fällig bis Ende ${MON[m - 1]} ${y}`;
      out.innerHTML = '';
      const s = d.createElement('strong'); s.textContent = was; out.append(s, d.createElement('br'));
      const t = d.createElement('span');
      if (tage < 0) { t.className = 'warn'; t.textContent = `Überzogen seit ${-tage} Tagen. Bitte zeitnah einen Termin vereinbaren.`; }
      else t.textContent = `Noch ${tage} Tage. Plakettenfarbe ${y}: ${name}.`;
      out.append(t);
      if (ics) {
        const pad8 = dt => `${dt.getFullYear()}${pad(dt.getMonth() + 1)}${pad(dt.getDate())}`;
        const start = new Date(y, m - 1, 1), next = new Date(y, m - 1, 2);
        const body = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Autohaus//HU-Planer//DE', 'BEGIN:VEVENT',
          `UID:hu-${y}${pad(m)}@hu-planer`, `DTSTAMP:${pad8(today)}T000000Z`,
          `DTSTART;VALUE=DATE:${pad8(start)}`, `DTEND;VALUE=DATE:${pad8(next)}`,
          `SUMMARY:${was}`, 'DESCRIPTION:Hauptuntersuchung bis Monatsende erledigen.',
          'BEGIN:VALARM', 'TRIGGER:-P14D', 'ACTION:DISPLAY', `DESCRIPTION:${was}`, 'END:VALARM',
          'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
        ics.href = 'data:text/calendar;charset=utf-8,' + encodeURIComponent(body);
        ics.download = `HU-${y}-${pad(m)}.ics`;
      }
    };
    mSel.addEventListener('change', update); ySel.addEventListener('change', update);
    update();
  });

  /* ---- Zwei-Klick-Einbettung (Fahrzeugbörse, Karte): lädt erst nach Klick ---- */
  run(() => $$('[data-embed]').forEach(box => {
    const b = $('button', box); if (!b) return;
    b.addEventListener('click', () => {
      const f = d.createElement('iframe');
      f.src = box.dataset.embed; f.title = box.dataset.title || 'Eingebetteter Inhalt';
      f.loading = 'lazy'; f.referrerPolicy = 'strict-origin-when-cross-origin';
      box.replaceChildren(f); f.focus();
    });
  }));

  /* ---- Hero-Video: nur mit erlaubter Bewegung, anhaltbar (WCAG 2.2.2) ---- */
  run(() => {
    const v = $('.hero-media video'), b = $('.hero-pause'); if (!v) return;
    if (RM || LOW) { v.removeAttribute('autoplay'); v.pause(); if (b) b.hidden = true; return; }
    v.muted = true; v.play().catch(() => {});
    if (!b) return;
    b.hidden = false;
    b.addEventListener('click', () => {
      const p = !v.paused; p ? v.pause() : v.play().catch(() => {});
      b.setAttribute('aria-pressed', p ? 'true' : 'false');
      $('span', b).textContent = p ? 'Video abspielen' : 'Video anhalten';
    });
  });

  /* ---- Jahr im Footer ---- */
  run(() => $$('[data-year]').forEach(e => { e.textContent = new Date().getFullYear(); }));
})();
