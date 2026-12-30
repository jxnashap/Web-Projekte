/* Interaktionstest Baukasten „gastro“: node interact.js <site-dir> [out-dir]
   Prüft Öffnungsstatus zu Stichzeiten (?zeit=), Kalender, Speisekarten-Filter, Merkzettel,
   Zufallsteller, die Prüfungen im Reservierungsformular und die Handy-Bedienung
   (Schnellzugriff, Menü, Kapitelleiste, Merkzettel-Blatt). Exit 1 bei Fehlern. */
'use strict';
const http = require('http'), fs = require('fs'), path = require('path');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) {
  const g = require('child_process').execSync('npm root -g').toString().trim();
  ({ chromium } = require(path.join(g, 'playwright')));
}
const SITE = path.resolve(process.argv[2] || '.'), OUT = process.argv[3];
const typen = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.pdf': 'application/pdf' };
const srv = http.createServer((q, r) => {
  const p = path.join(SITE, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  fs.readFile(p, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': typen[path.extname(p)] || 'application/octet-stream' }); r.end(b); });
});
let fehler = 0;
function pruef(ok, text) { console.log((ok ? '  ok   ' : '  FEHLER ') + text); if (!ok) fehler++; }
srv.listen(0, '127.0.0.1', async () => {
  const B = 'http://127.0.0.1:' + srv.address().port + '/';
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  page.on('pageerror', e => pruef(false, 'JS-Fehler: ' + e.message));
  const faelle = [
    ['2026-12-28T13:00', 'offen', /bis 21.00/], ['2026-12-30T12:00', 'offen', /geöffnet/],   // Mi in der Sonderöffnung
    ['2026-12-28T10:30', 'bald', /11.30/], ['2026-12-28T22:00', 'zu', /morgen/],
    ['2027-01-20T12:00', 'ferien', /13.02.2027/], ['2027-02-17T12:00', 'ruhetag', /morgen um 11.30/],
    ['2027-02-16T21:30', 'zu', /Donnerstag/],
  ];
  for (const [t, z, re] of faelle) {
    await page.goto(B + 'index.html?zeit=' + t);
    const st = await page.$eval('.infoleiste [data-status]', el => [el.dataset.zustand, el.textContent.trim()]);
    pruef(st[0] === z && re.test(st[1]), `${t}: ${st[0]} „${st[1]}“`);
  }
  await page.goto(B + 'index.html?zeit=2027-01-02T12:00');
  pruef(!(await page.$eval('[data-bis="2027-02-12"]', el => el.hidden)), 'Ferien-Hinweis sichtbar am 02.01.');
  await page.goto(B + 'aktuelles.html?zeit=2027-01-02T12:00');
  pruef(await page.$eval('section[data-bis="2026-12-31"]', el => el.hidden), 'Silvester-Abschnitt nach Silvester ausgeblendet');
  await page.goto(B + 'aktuelles.html?zeit=2026-12-28T12:00');
  const kal = await page.$$eval('.tag', els => ({ n: els.length, ferien: els.filter(e => e.classList.contains('ferien')).length, sonder: els.filter(e => e.classList.contains('sonder')).length, heute: els.filter(e => e.classList.contains('heute')).length }));
  pruef(kal.n === 90 && kal.ferien === 38 && kal.sonder === 11 && kal.heute === 1, 'Kalender Dez bis Feb: ' + JSON.stringify(kal));
  if (OUT) await page.screenshot({ path: path.join(OUT, 'i-kalender.png'), fullPage: false, clip: { x: 0, y: 500, width: 1280, height: 700 } }).catch(() => {});

  await page.goto(B + 'speisekarte.html?zeit=2026-12-28T13:00');
  await page.evaluate(() => localStorage.clear());
  await page.fill('#suche', 'scholle');
  const sch = await page.$$eval('.gericht:not([hidden])', e => e.map(x => x.dataset.name));
  pruef(sch.length === 4 && sch.every(n => /scholle|fischteller/i.test(n)), 'Suche „scholle“: ' + sch.join(', '));
  await page.fill('#suche', '');
  await page.check('#nur-veg');
  const veg = await page.$$eval('.gericht:not([hidden])', e => e.every(x => x.hasAttribute('data-veg')) ? e.length : -1);
  pruef(veg > 10, 'Veggie-Filter: ' + veg + ' Gerichte, alle vegetarisch');
  await page.uncheck('#nur-veg');
  await page.click('#fisch-10 .merken'); await page.click('#fisch-10 .merken'); await page.click('#vorspeisen-2 .merken');
  pruef((await page.textContent('.bon-knopf .zahl')) === '3', 'Merkzettel zählt 3');
  await page.click('.bon-knopf');
  pruef((await page.textContent('.bon .summe b')).includes('60,30'), 'Summe 2×27,20 + 5,90 = 60,30 €');
  await page.waitForTimeout(700);
  if (OUT) await page.screenshot({ path: path.join(OUT, 'i-bon.png') });
  await page.reload();
  pruef((await page.textContent('.bon-knopf .zahl')) === '3', 'Merkzettel bleibt nach Neuladen');
  if (await page.$('[data-zufall]')) {
    await page.click('[data-zufall]');
    await page.waitForSelector('[data-zufall-text] a', { timeout: 5000 });
    pruef(true, 'Zufallsteller: ' + await page.textContent('[data-zufall-text]'));
  }

  await page.goto(B + 'reservieren.html?zeit=2026-12-28T13:00');
  const msg = () => page.$eval('.meldung', e => e.className + ' | ' + e.textContent);
  await page.fill('#datum', '2027-01-20');
  pruef(/stop.*Betriebsferien/.test(await msg()), 'Ferien-Datum wird abgelehnt');
  await page.fill('#datum', '2027-02-17');
  pruef(/stop.*Ruhetag/.test(await msg()), 'Mittwoch wird abgelehnt');
  await page.fill('#datum', '2026-12-29'); await page.selectOption('#uhrzeit', '12:00');
  pruef(/warn.*24 Stunden/.test(await msg()), 'Unter 24 h: Hinweis aufs Telefon');
  await page.fill('#datum', '2027-01-03'); await page.selectOption('#uhrzeit', '18:30');
  pruef(/gut/.test(await msg()), 'Gültige Anfrage');
  for (let i = 0; i < 9; i++) await page.click('[data-pers="1"]');
  pruef((await page.textContent('output[name=personen-anzeige]')) === '11', 'Personenzähler steht auf 11');
  if (await page.$('.stuehle')) pruef((await page.$$('.stuehle svg')).length === 11, '11 Stühle für 11 Personen');
  await page.fill('#name', 'Test'); await page.fill('#telefon', '0451 1');
  await page.click('button[type=submit]').catch(() => {});
  await page.waitForTimeout(600);
  pruef(!(await page.$eval('[data-zettel]', e => e.hidden)), 'Bestätigung nach dem Absenden erscheint');
  if (OUT) await page.screenshot({ path: path.join(OUT, 'i-reservieren.png'), fullPage: true });

  /* ── Handy: Schnellzugriff, Menü, Kapitelleiste, Merkzettel-Blatt, Formular ── */
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const m = await ctx.newPage();
  m.on('pageerror', e => pruef(false, 'JS-Fehler (Handy): ' + e.message));
  await m.goto(B + 'index.html?zeit=2026-12-28T13:00');
  if (await m.$('.aktionsleiste')) {
    const leiste = await m.$eval('.aktionsleiste', e => { const r = e.getBoundingClientRect(); return { sichtbar: getComputedStyle(e).display !== 'none', unten: Math.round(r.bottom), h: Math.round(r.height) }; });
    pruef(leiste.sichtbar && leiste.unten === 844 && leiste.h >= 56, 'Schnellzugriff unten sichtbar: ' + JSON.stringify(leiste));
    await m.evaluate(() => window.scrollTo(0, 3000));
    pruef(await m.$eval('.aktionsleiste', e => e.getBoundingClientRect().bottom === innerHeight), 'Schnellzugriff bleibt beim Scrollen');
    await m.click('.kopf .menueknopf');
    pruef(await m.$eval('.aktionsleiste', e => getComputedStyle(e).display === 'none'), 'Schnellzugriff weg bei offenem Menü');
    pruef(await m.$eval('main', e => e.hasAttribute('inert')), 'Hintergrund ist bei offenem Menü gesperrt (inert)');
    await m.keyboard.press('Escape');
    pruef(!(await m.$eval('main', e => e.hasAttribute('inert'))), 'Escape schließt Menü und gibt Seite frei');
  }
  const gem = await m.$eval('.gemaelde', e => Math.round(e.getBoundingClientRect().top + scrollY)).catch(() => null);
  if (gem !== null) pruef(gem < 700, 'Aquarell im ersten Bildschirm (oben bei ' + gem + ' px)');

  await m.goto(B + 'speisekarte.html?zeit=2026-12-28T13:00');
  await m.evaluate(() => localStorage.clear());
  const erstes = await m.$eval('.gericht', e => Math.round(e.getBoundingClientRect().top + scrollY));
  pruef(erstes < 1000, 'Erstes Gericht beginnt bei ' + erstes + ' px');
  if (await m.$('[data-nur-mittag]')) pruef(!(await m.$eval('[data-nur-mittag]', e => e.hidden)), 'Hinweis auf Mittagskarte um 13 Uhr sichtbar');
  const letzte = await m.$$eval('.gruppe', g => g[g.length - 1].id);
  await m.evaluate(id => document.getElementById(id).scrollIntoView(), letzte);
  await m.waitForTimeout(900);
  const kap = await m.$eval('.kapitel a.aktiv', a => { const r = a.getBoundingClientRect(); return { text: a.textContent.trim(), l: Math.round(r.left), r: Math.round(r.right) }; }).catch(() => null);
  pruef(kap && kap.l >= 0 && kap.r <= 390, 'Aktives Kapitel in der Leiste sichtbar: ' + JSON.stringify(kap));
  await m.evaluate(() => window.scrollTo(0, 0));
  await m.fill('#suche', 'xyzzy');
  pruef(!(await m.$eval('[data-leer]', e => e.hidden)), 'Leere Suche zeigt Hinweis');
  const alle = (await m.$$('.gericht')).length;
  await m.click('[data-zuruecksetzen]');
  pruef((await m.$$('.gericht:not([hidden])')).length === alle, 'Suche zurücksetzen zeigt wieder alle Gerichte');
  const plus = await m.$$('.merken');
  await plus[2].click(); await plus[2].click();
  pruef((await plus[2].textContent()).trim() === '2×', 'Merken-Knopf zeigt Anzahl 2×');
  await m.click('.bon-knopf');
  await m.waitForTimeout(500);
  const blatt = await m.$eval('.bon', e => { const r = e.getBoundingClientRect(); return { l: Math.round(r.left), r: Math.round(r.right), u: Math.round(r.bottom) }; });
  pruef(blatt.l === 0 && blatt.r === 390 && blatt.u === 844, 'Merkzettel als Blatt von unten: ' + JSON.stringify(blatt));
  const akt = await m.$eval('.bon .aktionen', e => e.getBoundingClientRect().bottom <= innerHeight);
  pruef(akt, 'Drucken/Leeren ohne Scrollen erreichbar');
  if (OUT) await m.screenshot({ path: path.join(OUT, 'i-handy-merkzettel.png') });
  await m.keyboard.press('Escape');
  pruef(await m.$eval('.bon', e => e.hidden), 'Escape schließt Merkzettel');
  await m.click('.bon-knopf');
  await m.touchscreen.tap(195, 120);
  pruef(await m.$eval('.bon', e => e.hidden), 'Tippen daneben schließt Merkzettel');

  await m.goto(B + 'reservieren.html?zeit=2026-12-28T13:00');
  await m.fill('#datum', '2026-12-28');
  const zeiten = await m.$$eval('#uhrzeit option', o => o.map(x => x.value).filter(Boolean));
  pruef(zeiten[0] === '13:30', 'Heute nur Uhrzeiten ab jetzt (erste: ' + zeiten[0] + ')');
  await m.fill('#datum', '2026-12-29'); await m.selectOption('#uhrzeit', '12:00');
  await m.fill('#name', 'Test'); await m.fill('#telefon', '0451 1');
  await m.click('button[type=submit]');
  pruef(/Trotzdem/.test(await m.textContent('button[type=submit]')) && await m.$eval('[data-zettel]', e => e.hidden), 'Kurzfristig: erst Hinweis, Knopf wird „Trotzdem per E-Mail anfragen“');
  const fs16 = await m.$$eval('.feld input, .feld select, .feld textarea', els => els.every(e => parseFloat(getComputedStyle(e).fontSize) >= 16));
  pruef(fs16, 'Alle Formularfelder ≥ 16 px (kein Zoom auf dem iPhone)');
  if (OUT) await m.screenshot({ path: path.join(OUT, 'i-handy-reservieren.png'), fullPage: false });
  await ctx.close();
  await browser.close(); srv.close();
  console.log(fehler ? `\nERGEBNIS: ${fehler} Fehler` : '\nERGEBNIS: alles grün');
  process.exit(fehler ? 1 : 0);
});
