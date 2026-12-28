/* Baukasten „gastro“: kleine Helfer für Cafés und Restaurants. Vanilla, ohne Abhängigkeiten.
   Öffnungszeiten, Sonderzeiten und Betriebsferien stehen als JSON in #haus-daten:
   { "zeiten": {"0":["11:30","21:00"], …, "3":null}, "mittagBis":"17:00",
     "sonder":[{"von":"2026-12-26","bis":"2027-01-05","typ":"offen","auf":"11:30","zu":"21:00"},
               {"von":"2027-01-06","bis":"2027-02-12","typ":"ferien"}] }
   Wochentage nach JavaScript: 0 = Sonntag … 6 = Samstag. */
(function () {
  'use strict';
  var d = document;
  var root = d.documentElement;
  root.classList.add('js');
  var ruhig = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var datenEl = d.getElementById('haus-daten');
  var H = datenEl ? JSON.parse(datenEl.textContent) : null;
  var TAGE = ['Sonntag', 'Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag'];
  var MONATE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];

  function $(s, c) { return (c || d).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); }
  function iso(t) { return t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0'); }
  function minuten(hhmm) { var p = hhmm.split(':'); return +p[0] * 60 + +p[1]; }
  function uhr(hhmm) { return hhmm.replace(':', '.') + ' Uhr'; }
  function datumKurz(s) { var p = s.split('-'); return p[2] + '.' + p[1] + '.' + p[0]; }
  function jetzt() {
    var q = new URLSearchParams(location.search).get('zeit');
    return q ? new Date(q) : new Date();
  }

  /* ── Öffnungslogik ── */
  function tagInfo(t) {
    if (!H) return null;
    var k = iso(t);
    for (var i = 0; i < (H.sonder || []).length; i++) {
      var s = H.sonder[i];
      if (k >= s.von && k <= s.bis) {
        if (s.typ === 'ferien') return { art: 'ferien', bis: s.bis };
        return { art: 'offen', auf: s.auf, zu: s.zu, sonder: true };
      }
    }
    var z = H.zeiten[String(t.getDay())];
    if (!z) return { art: 'ruhetag' };
    return { art: 'offen', auf: z[0], zu: z[1] };
  }
  function naechsteOeffnung(t) {
    for (var i = 1; i < 80; i++) {
      var n = new Date(t.getFullYear(), t.getMonth(), t.getDate() + i);
      var info = tagInfo(n);
      if (info && info.art === 'offen') return { tag: n, info: info, abstand: i };
    }
    return null;
  }
  function zustand(t) {
    var info = tagInfo(t);
    if (!info) return null;
    var m = t.getHours() * 60 + t.getMinutes();
    var r = { info: info };
    if (info.art === 'offen') {
      var a = minuten(info.auf), z = minuten(info.zu);
      if (m >= a && m < z) { r.z = 'offen'; r.text = 'Jetzt geöffnet bis ' + uhr(info.zu); r.rest = z - m; return r; }
      if (m < a && a - m <= 90) { r.z = 'bald'; r.text = 'Öffnet heute um ' + uhr(info.auf); return r; }
      if (m < a) { r.z = 'zu'; r.text = 'Heute ab ' + uhr(info.auf) + ' geöffnet'; return r; }
    }
    var n = naechsteOeffnung(t);
    var wann = !n ? '' : n.abstand === 1 ? 'morgen' : n.abstand < 7 ? 'am ' + TAGE[n.tag.getDay()] : 'ab ' + datumKurz(iso(n.tag));
    var weiter = n ? 'Wieder für Sie da ' + wann + ' um ' + uhr(n.info.auf) : '';
    if (info.art === 'ferien') { r.z = 'ferien'; r.text = 'Betriebsferien. ' + weiter; }
    else if (info.art === 'ruhetag') { r.z = 'ruhetag'; r.text = 'Heute Ruhetag. ' + weiter; }
    else { r.z = 'zu'; r.text = 'Feierabend für heute. ' + weiter; }
    return r;
  }

  function statusAnzeigen() {
    var t = jetzt();
    var z = zustand(t);
    if (!z) return;
    $$('[data-status]').forEach(function (el) {
      el.setAttribute('data-zustand', z.z);
      var txt = $('.text', el);
      if (txt) txt.textContent = z.text;
    });
    /* Heute-Karte */
    var heute = $('[data-heute]');
    if (heute) {
      var g = $('[data-heute-zeiten]', heute);
      if (g) g.textContent = z.info.art === 'offen' ? uhr(z.info.auf).replace(' Uhr', '') + ' bis ' + uhr(z.info.zu) : z.info.art === 'ferien' ? 'Betriebsferien' : 'Ruhetag';
      var tg = $('[data-heute-tag]', heute);
      if (tg) tg.textContent = TAGE[t.getDay()] + ', ' + t.getDate() + '. ' + MONATE[t.getMonth()];
    }
    /* Mittagstisch-Fortschritt */
    $$('[data-mittag]').forEach(function (el) {
      var bar = $('.balken i', el), txt = $('[data-mittag-text]', el);
      var m = t.getHours() * 60 + t.getMinutes();
      if (z.info.art !== 'offen' || !H.mittagBis) { if (txt) txt.textContent = z.info.art === 'ferien' ? 'Nach den Betriebsferien wieder' : 'Am nächsten Öffnungstag wieder'; if (bar) bar.style.width = '0%'; return; }
      var a = minuten(z.info.auf), e = minuten(H.mittagBis);
      var p = Math.max(0, Math.min(1, (m - a) / (e - a)));
      if (bar) bar.style.width = (m < a ? 0 : (1 - p) * 100) + '%';
      if (!txt) return;
      if (m < a) txt.textContent = 'Ab ' + uhr(z.info.auf) + ' bis ' + uhr(H.mittagBis);
      else if (m < e) { var rest = e - m; var st = Math.floor(rest / 60), mi = rest % 60; txt.textContent = 'Heute noch ' + (st ? (mi >= 45 ? 'knapp ' + (st + 1) + (st + 1 === 1 ? ' Stunde' : ' Stunden') : (mi <= 15 ? 'rund ' : 'gut ') + st + (st === 1 ? ' Stunde' : ' Stunden')) : mi + ' Minuten'); }
      else txt.textContent = 'Für heute vorbei, morgen wieder ab ' + uhr((naechsteOeffnung(t) || { info: z.info }).info.auf);
    });
    /* Analoge Uhr */
    $$('[data-uhr]').forEach(function (el) {
      var h = t.getHours() % 12, mi = t.getMinutes();
      var hz = $('.zeiger.h', el), mz = $('.zeiger.m', el);
      if (hz) hz.style.transform = 'rotate(' + (h * 30 + mi / 2) + 'deg)';
      if (mz) mz.style.transform = 'rotate(' + (mi * 6) + 'deg)';
    });
  }

  /* Hinweise mit Ablaufdatum: data-bis="2027-01-01" wird danach ausgeblendet */
  function ablauf() {
    var k = iso(jetzt());
    $$('[data-bis]').forEach(function (el) { if (k > el.getAttribute('data-bis')) el.hidden = true; });
    $$('[data-ab]').forEach(function (el) { if (k < el.getAttribute('data-ab')) el.hidden = true; });
  }

  /* ── Kalender ── */
  function kalender() {
    var box = $('[data-kalender]');
    if (!box || !H) return;
    var t = jetzt();
    var anzahl = +(box.getAttribute('data-monate') || 2);
    box.innerHTML = '';
    for (var mo = 0; mo < anzahl; mo++) {
      var erster = new Date(t.getFullYear(), t.getMonth() + mo, 1);
      var tage = new Date(erster.getFullYear(), erster.getMonth() + 1, 0).getDate();
      var wrap = d.createElement('div');
      wrap.className = 'monat rv';
      var html = '<h3>' + MONATE[erster.getMonth()] + ' ' + erster.getFullYear() + '</h3><div class="tage" role="grid">';
      ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'].forEach(function (w) { html += '<span class="wt" aria-hidden="true">' + w + '</span>'; });
      var versatz = (erster.getDay() + 6) % 7;
      for (var v = 0; v < versatz; v++) html += '<span></span>';
      for (var tag = 1; tag <= tage; tag++) {
        var dt = new Date(erster.getFullYear(), erster.getMonth(), tag);
        var info = tagInfo(dt);
        var cls = info.art === 'offen' ? (info.sonder ? 'sonder' : 'offen') : info.art;
        var label = TAGE[dt.getDay()] + ', ' + tag + '. ' + MONATE[dt.getMonth()] + ': ' + (info.art === 'offen' ? uhr(info.auf).replace(' Uhr', '') + ' bis ' + uhr(info.zu) : info.art === 'ferien' ? 'Betriebsferien' : 'Ruhetag');
        if (iso(dt) === iso(t)) cls += ' heute';
        html += '<span class="tag ' + cls + '" title="' + label + '" aria-label="' + label + '">' + tag + '</span>';
      }
      wrap.innerHTML = html + '</div>';
      box.appendChild(wrap);
    }
    beobachten($$('.rv', box));
  }

  /* ── Reveal ── */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }) : null;
  function beobachten(els) { els.forEach(function (el) { if (io && !ruhig) io.observe(el); else el.classList.add('is-in'); }); }

  /* ── Mobil-Menü ── */
  function menue() {
    var knopf = $('.menueknopf'), nav = $('.mnav');
    if (!knopf || !nav) return;
    var zu = $('.zu', nav);
    function setze(offen) {
      nav.classList.toggle('offen', offen);
      knopf.setAttribute('aria-expanded', offen ? 'true' : 'false');
      d.body.style.overflow = offen ? 'hidden' : '';
      d.documentElement.classList.toggle('menue-offen', offen);
      $$('main, .kopf, .infoleiste, footer, .aktionsleiste, .bon-knopf').forEach(function (el) { if (offen) el.setAttribute('inert', ''); else el.removeAttribute('inert'); });
      if (offen) { var a = $('nav a', nav); if (a) a.focus(); } else knopf.focus();
    }
    knopf.addEventListener('click', function () { setze(true); });
    if (zu) zu.addEventListener('click', function () { setze(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('offen')) setze(false); });
  }

  /* ── Speisekarte: Suche, Veggie-Schalter, Kapitel, Merkzettel, Zufallsteller ── */
  function karte() {
    var liste = $('[data-karte]');
    if (!liste) return;
    var gerichte = $$('.gericht', liste);
    var suche = $('#suche'), veg = $('#nur-veg'), treffer = $('.treffer');
    function filtern() {
      var q = (suche && suche.value || '').trim().toLowerCase();
      var nurVeg = veg && veg.checked;
      var n = 0;
      gerichte.forEach(function (g) {
        var ok = (!q || g.textContent.toLowerCase().indexOf(q) > -1) && (!nurVeg || g.hasAttribute('data-veg'));
        g.hidden = !ok;
        if (ok) n++;
      });
      $$('.gruppe', liste).forEach(function (gr) { gr.hidden = !$$('.gericht', gr).some(function (g) { return !g.hidden; }); });
      if (treffer) treffer.textContent = (q || nurVeg) && n ? n + (n === 1 ? ' Gericht passt' : ' Gerichte passen') : '';
      var leer = $('[data-leer]'); if (leer) leer.hidden = n > 0;
      $$('.kapitel a').forEach(function (a) { var gr = $(a.getAttribute('href')); if (gr) a.parentNode.hidden = gr.hidden; });
    }
    var zurueck = $('[data-zuruecksetzen]');
    if (zurueck) zurueck.addEventListener('click', function () { if (suche) suche.value = ''; if (veg) veg.checked = false; filtern(); if (suche) suche.focus(); });
    if (suche) suche.addEventListener('input', filtern);
    if (veg) veg.addEventListener('change', filtern);

    /* Kapitel-Navigation markiert die aktuelle Gruppe */
    var links = $$('.kapitel a');
    if (links.length && 'IntersectionObserver' in window) {
      var spy = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (!e.isIntersecting) return;
          links.forEach(function (a) {
            var an = a.getAttribute('href') === '#' + e.target.id;
            a.classList.toggle('aktiv', an);
            if (an && a.scrollIntoView && window.innerWidth < 960) { var ol = a.closest('ol'); if (ol) ol.scrollTo({ left: a.parentNode.offsetLeft - ol.offsetLeft - 20, behavior: ruhig ? 'auto' : 'smooth' }); }
          });
        });
      }, { rootMargin: '-30% 0px -60% 0px' });
      $$('.gruppe', liste).forEach(function (g) { spy.observe(g); });
    }

    /* Merkzettel (bleibt nur in diesem Browser, kein Cookie) */
    var SCHLUESSEL = 'merkzettel:' + location.pathname.split('/').slice(0, -1).join('/');
    var bon = $('.bon'), bonKnopf = $('.bon-knopf');
    var merk = {};
    try { merk = JSON.parse(localStorage.getItem(SCHLUESSEL) || '{}'); } catch (e) { merk = {}; }
    function speichern() { try { localStorage.setItem(SCHLUESSEL, JSON.stringify(merk)); } catch (e) { /* privat */ } }
    function euro(c) { return (c / 100).toFixed(2).replace('.', ',') + ' €'; }
    function zeichnen() {
      var ids = Object.keys(merk).filter(function (k) { return merk[k] > 0; });
      var anzahl = ids.reduce(function (s, k) { return s + merk[k]; }, 0);
      if (bonKnopf) { bonKnopf.classList.toggle('da', anzahl > 0); $('.zahl', bonKnopf).textContent = anzahl; }
      gerichte.forEach(function (g) { var b = $('.merken', g); if (b) { var an = merk[g.id] > 0; b.classList.toggle('gemerkt', an); b.setAttribute('aria-pressed', an ? 'true' : 'false'); b.textContent = merk[g.id] > 1 ? merk[g.id] + '×' : '+'; } });
      if (!bon) return;
      var ul = $('ul', bon), summe = 0;
      ul.innerHTML = '';
      ids.forEach(function (k) {
        var g = d.getElementById(k);
        if (!g) return;
        var c = +g.getAttribute('data-preis') * merk[k];
        summe += c;
        var li = d.createElement('li');
        li.innerHTML = '<span>' + merk[k] + '×</span><span></span><span>' + euro(c) + '</span><span class="mengen"><button type="button" aria-label="Eins weniger">−</button><button type="button" aria-label="Eins mehr">+</button></span>';
        li.children[1].textContent = g.getAttribute('data-name');
        var bt = li.querySelectorAll('button');
        bt[0].addEventListener('click', function () { merk[k]--; if (merk[k] <= 0) delete merk[k]; speichern(); zeichnen(); });
        bt[1].addEventListener('click', function () { merk[k]++; speichern(); zeichnen(); });
        ul.appendChild(li);
      });
      $('.summe b', bon).textContent = euro(summe);
      if (!ids.length) bon.hidden = true;
    }
    gerichte.forEach(function (g) {
      var b = $('.merken', g);
      if (!b) return;
      b.addEventListener('click', function () {
        merk[g.id] = (merk[g.id] || 0) + 1;
        speichern(); zeichnen();
        if (!ruhig) { b.classList.remove('hopp'); void b.offsetWidth; b.classList.add('hopp'); if (bonKnopf) { bonKnopf.classList.remove('hopp'); void bonKnopf.offsetWidth; bonKnopf.classList.add('hopp'); } }
      });
    });
    if (bonKnopf && bon) {
      function bonZeigen(an, fokusZurueck) {
        bon.hidden = !an; bonKnopf.setAttribute('aria-expanded', an ? 'true' : 'false');
        d.documentElement.classList.toggle('bon-offen', an);
        if (an) { var h = $('h2', bon); if (h) h.focus({ preventScroll: true }); } else if (fokusZurueck) bonKnopf.focus();
      }
      bonKnopf.addEventListener('click', function () { bonZeigen(bon.hidden); });
      var leeren = $('[data-leeren]', bon), drucken = $('[data-drucken]', bon);
      if (leeren) leeren.addEventListener('click', function () { merk = {}; speichern(); zeichnen(); bonZeigen(false, true); });
      $$('[data-schliessen]', bon).forEach(function (x) { x.addEventListener('click', function () { bonZeigen(false, true); }); });
      d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !bon.hidden) bonZeigen(false, true); });
      d.addEventListener('pointerdown', function (e) { if (!bon.hidden && !bon.contains(e.target) && !bonKnopf.contains(e.target)) bonZeigen(false); });
      if (drucken) drucken.addEventListener('click', function () { window.print(); });
    }
    zeichnen();

    /* Zufallsteller: „Ich kann mich nicht entscheiden“ */
    var zKnopf = $('[data-zufall]'), zAnzeige = $('[data-zufall-text]');
    if (zKnopf && zAnzeige) {
      zKnopf.addEventListener('click', function () {
        var pool = gerichte.filter(function (g) { return !g.hidden && +g.getAttribute('data-preis') >= 700; });
        if (!pool.length) pool = gerichte.filter(function (g) { return !g.hidden; });
        if (!pool.length) return;
        var ziel = pool[Math.floor(Math.random() * pool.length)];
        var schritte = ruhig ? 0 : 16, i = 0;
        zKnopf.disabled = true;
        (function dreh() {
          if (i < schritte) {
            zAnzeige.textContent = pool[Math.floor(Math.random() * pool.length)].getAttribute('data-name');
            i++; setTimeout(dreh, 40 + i * 9); return;
          }
          zAnzeige.innerHTML = '';
          var a = d.createElement('a'); a.href = '#' + ziel.id; a.textContent = ziel.getAttribute('data-name');
          zAnzeige.appendChild(a);
          zKnopf.disabled = false;
          a.addEventListener('click', function () { ziel.classList.add('hopp'); });
        })();
      });
    }
  }

  /* ── Reservierung: Prüfung und E-Mail-Entwurf ── */
  function reservierung() {
    var f = $('form[data-reservierung]');
    if (!f || !H) return;
    var datum = f.elements.datum, zeit = f.elements.uhrzeit, meldung = $('.meldung', f);
    var personenOut = $('output[name=personen-anzeige]', f), personen = f.elements.personen, stuehle = $('.stuehle', f);
    var STUHL = '<svg viewBox="0 0 22 26" aria-hidden="true"><path d="M5 2v12h12V2M3 14h16v3H3zM5 17v8M17 17v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
    var t0 = jetzt();
    datum.min = iso(t0);
    function personenSetzen(n) {
      n = Math.max(1, Math.min(40, n));
      personen.value = n; personenOut.textContent = n;
      if (stuehle) {
        stuehle.innerHTML = '';
        for (var i = 0; i < Math.min(n, 12); i++) stuehle.insertAdjacentHTML('beforeend', STUHL);
        if (n > 12) stuehle.insertAdjacentHTML('beforeend', '<span class="mehr">+' + (n - 12) + '</span>');
      }
      pruefen();
    }
    $$('[data-pers]', f).forEach(function (b) { b.addEventListener('click', function () { personenSetzen(+personen.value + +b.getAttribute('data-pers')); }); });
    function zeitenFuellen() {
      var alt = zeit.value;
      var info = datum.value ? tagInfo(new Date(datum.value + 'T12:00')) : null;
      var auf = info && info.art === 'offen' ? minuten(info.auf) : 690, zu = info && info.art === 'offen' ? minuten(info.zu) : 1260;
      zeit.innerHTML = '<option value="">Bitte wählen</option>';
      if (datum.value === iso(jetzt())) { var nj = jetzt(); auf = Math.max(auf, Math.ceil((nj.getHours() * 60 + nj.getMinutes() + 30) / 30) * 30); }
      for (var m = auf; m <= zu - 60; m += 30) {
        var s = String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
        zeit.insertAdjacentHTML('beforeend', '<option value="' + s + '">' + uhr(s) + '</option>');
      }
      zeit.value = alt;
    }
    function pruefen() {
      meldung.className = 'meldung'; meldung.textContent = '';
      if (!datum.value) return true;
      var info = tagInfo(new Date(datum.value + 'T12:00'));
      if (info.art === 'ferien') { meldung.className = 'meldung stop'; meldung.textContent = 'An diesem Tag sind Betriebsferien (bis ' + datumKurz(info.bis) + '). Bitte wählen Sie einen anderen Tag.'; return false; }
      if (info.art === 'ruhetag') { meldung.className = 'meldung stop'; meldung.textContent = 'Mittwoch ist Ruhetag. Bitte wählen Sie einen anderen Tag.'; return false; }
      if (zeit.value) {
        var wann = new Date(datum.value + 'T' + zeit.value);
        var std = (wann - jetzt()) / 36e5;
        if (std < 0) { meldung.className = 'meldung stop'; meldung.textContent = 'Dieser Zeitpunkt liegt in der Vergangenheit.'; return false; }
        if (std < 24) { meldung.className = 'meldung warn'; meldung.innerHTML = 'Für E-Mail-Anfragen brauchen wir 24 Stunden Vorlauf. So kurzfristig rufen Sie bitte an: <a href="tel:+49450375839">04503 75839</a>.'; return 'kurz'; }
        if (+personen.value >= 10) { meldung.className = 'meldung gut'; meldung.textContent = 'Größere Runde, wie schön! Wir melden uns zur Abstimmung bei Ihnen.'; return true; }
        meldung.className = 'meldung gut'; meldung.textContent = 'Passt. Nach dem Absenden öffnet sich Ihr E-Mail-Programm mit der fertigen Anfrage.';
      }
      return true;
    }
    function zuruecksetzen() { f.removeAttribute('data-trotzdem'); var s = $('button[type=submit]', f); if (s && s.getAttribute('data-text')) s.textContent = s.getAttribute('data-text'); }
    datum.addEventListener('change', function () { zuruecksetzen(); zeitenFuellen(); pruefen(); });
    zeit.addEventListener('change', function () { zuruecksetzen(); pruefen(); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = pruefen();
      if (ok === false) { meldung.tabIndex = -1; meldung.focus(); return; }
      var senden = $('button[type=submit]', f);
      if (ok === 'kurz' && !f.hasAttribute('data-trotzdem')) {
        f.setAttribute('data-trotzdem', '');
        if (senden) { senden.setAttribute('data-text', senden.textContent); senden.textContent = 'Trotzdem per E-Mail anfragen'; }
        meldung.tabIndex = -1; meldung.focus(); return;
      }
      if (!f.reportValidity()) return;
      var dt = new Date(datum.value + 'T12:00');
      var zeilen = [
        'Guten Tag,', '', 'ich möchte gern einen Tisch anfragen:', '',
        'Datum: ' + TAGE[dt.getDay()] + ', ' + datumKurz(datum.value),
        'Uhrzeit: ' + uhr(zeit.value),
        'Personen: ' + personen.value,
        f.elements.anlass.value ? 'Anlass: ' + f.elements.anlass.value : '',
        f.elements.kinder.checked ? 'Mit Kindern (Kinderstuhl erwünscht)' : '',
        '', f.elements.nachricht.value ? 'Nachricht: ' + f.elements.nachricht.value : '',
        '', 'Name: ' + f.elements.name.value, 'Telefon: ' + f.elements.telefon.value, '',
        'Mir ist bewusst, dass die Reservierung erst mit Ihrer Bestätigung gilt.', '', 'Viele Grüße', f.elements.name.value
      ].filter(function (z, i, a) { return z !== '' || a[i - 1] !== ''; });
      var betreff = 'Reservierungsanfrage ' + datumKurz(datum.value) + ', ' + uhr(zeit.value) + ', ' + personen.value + ' Pers.';
      location.href = 'mailto:' + f.getAttribute('data-mail') + '?subject=' + encodeURIComponent(betreff) + '&body=' + encodeURIComponent(zeilen.join('\n'));
      var z = $('[data-zettel]');
      if (z) { z.hidden = false; $('[data-zettel-text]', z).textContent = TAGE[dt.getDay()] + ', ' + datumKurz(datum.value) + ' um ' + uhr(zeit.value) + ' für ' + personen.value + (personen.value === '1' ? ' Person' : ' Personen'); z.scrollIntoView({ behavior: ruhig ? 'auto' : 'smooth', block: 'center' }); z.focus({ preventScroll: true }); }
    });
    zeitenFuellen();
    personenSetzen(+personen.value || 2);
    meldung.className = 'meldung'; meldung.textContent = '';
  }

  /* ── Karte erst nach Klick laden (Zwei-Klick, keine Daten an Google vorher) ── */
  function karteLaden() {
    $$('[data-karte-laden]').forEach(function (b) {
      b.addEventListener('click', function () {
        var box = b.closest('[data-karte-box]');
        var f = d.createElement('iframe');
        f.src = b.getAttribute('data-karte-laden');
        f.title = 'Karte: Restaurant Café Diercksen';
        f.loading = 'lazy';
        f.referrerPolicy = 'no-referrer-when-downgrade';
        f.style.cssText = 'width:100%;height:100%;border:0';
        box.innerHTML = '';
        box.appendChild(f);
        f.tabIndex = -1; f.focus({ preventScroll: true });
      });
    });
  }

  /* ── Jahr im Fuß, Kopf beim Scrollen ── */
  function kleinkram() {
    $$('[data-jahr]').forEach(function (el) { el.textContent = jetzt().getFullYear(); });
    /* Hinweis „zusätzlich Mittagskarte“ nur während des Mittagstischs */
    if (H) $$('[data-nur-mittag]').forEach(function (el) {
      var t = jetzt(), info = tagInfo(t), m = t.getHours() * 60 + t.getMinutes();
      el.hidden = !(info.art === 'offen' && H.mittagBis && m >= minuten(info.auf) && m < minuten(H.mittagBis));
    });
    /* Kalender auf dem Handy eingeklappt, die Terminliste steht darüber */
    var kb = $('[data-kalender-box]');
    if (kb && window.matchMedia('(max-width: 560px)').matches) { kb.open = false; $$('.rv', kb).forEach(function (el) { el.classList.add('is-in'); }); }
    var seit = $('[data-seit]');
    if (seit) seit.textContent = jetzt().getFullYear() - +seit.getAttribute('data-seit');
  }

  ablauf();
  statusAnzeigen();
  setInterval(statusAnzeigen, 30000);
  kalender();
  menue();
  karte();
  reservierung();
  karteLaden();
  kleinkram();
  beobachten($$('.rv'));
})();
