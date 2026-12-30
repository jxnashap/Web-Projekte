# Baukasten „gastro“

Für Cafés, Restaurants, Bistros und Imbisse. Warm, freundlich, mit kleinen Gadgets, die Gästen
wirklich helfen. Erstes Projekt: Restaurant Café Diercksen, Scharbeutz (`build_diercksen.py`).

## Zwei Stile
- **klassisch** (Standard, `css/gastro.css`, Schriften `fonts-klassisch/`: Cormorant Garamond + EB Garamond):
  traditionelles Restaurant. Wortmarke mittig, Menü zwischen Doppellinien, Kapitälchen-Zeilen,
  Zierlinie mit Raute, gerahmte Bilder mit Passepartout, Speisekarte wie gedruckt, rechteckige
  Knöpfe, nur sanftes Einblenden. Kundenstimme zu Diercksen v1: „edler und traditioneller, nicht so KI-lastig“.
- **verspielt** (`css/gastro-verspielt.css`, Schriften `fonts/`: Fraunces, Figtree, Caveat): Markise,
  Möwen, Wellen, Polaroids, Kreidetafel, Handschrift. Für Strandcafés, Eisdielen, junge Bistros.
  Markup dazu: Diercksen-Generator im Git-Stand 56b506d.

Was „KI-lastig“ wirkt: Pillen-Knöpfe, Karten mit weichen Schatten, Strich-Vorzeilen links,
Handschrift-Akzente, Sticker, wackelnde Deko, Kachelraster, verspielte Mikrotexte.

## Gadgets (alle in `js/gastro.js`, Daten als JSON in `#haus-daten`)
- **Live-Status** „Jetzt geöffnet bis …“ in der Infoleiste, mit Ruhetag, Sonderöffnung und Betriebsferien.
- **Heute-Karte** mit Mittagstisch-Restzeit und Balken, **analoge Uhr** auf der Mittagstisch-Seite.
- **Kalender** (`data-monate`, Standard 2) mit offen/Sonderöffnung/Ruhetag/Ferien; in `details[data-kalender-box]`
  klappt er auf dem Handy automatisch zu (Terminliste `.termine` darüber).
- **Ablaufende Hinweise**: `data-bis="JJJJ-MM-TT"` blendet Abschnitte danach automatisch aus (Silvester, Ferien).
- **Speisekarte**: Suche, Veggie-Filter, Kapitel-Leiste mit Scrollspy, Merkzettel mit Summe
  (Local Storage, druckbar, kein Bestellsystem). Optional: Zufallsteller (`data-zufall`).
- **Reservierung ohne Server**: prüft Ruhetag, Ferien, 24-Stunden-Vorlauf (optional Stühle-Animation `.stuehle`),
  baut eine fertige E-Mail (mailto). Ohne JavaScript: `action="mailto:"`.
- Nur im verspielten Stil: Krabbe und Sandburg, Dampf über der Suppe.
- Google-Maps-Karte nur per Zwei-Klick. Keine Cookies, kein Tracking.
- **Handy** (aus drei UX-Reviews): feste `.aktionsleiste` (Anrufen/Reservieren, safe-area), Menü mit
  Wortmarke und `inert`-Sperre, Merkzettel als Bottom-Sheet (×, Escape, Tippen daneben), Kapitelleiste mit
  Verlauf und mitlaufendem aktiven Kapitel, leere Suche mit „Suche zurücksetzen“ (`[data-leer]`),
  Mittagskarten-Hinweis `[data-nur-mittag]`, Uhrzeiten heute erst ab jetzt, „Trotzdem per E-Mail“ bei < 24 h,
  `--messing-text` (#7d6030) für Schrift, `--messing` nur für Linien und Ornamente.
- **Geschützte Leerzeichen**: `zusammenhalten()` im Generator hält „21.00 Uhr“, „8,90 €“, „seit 1995“ zusammen.

## Test
- `node tools/shot.js <site> <out>`: Screenshots, Reveals n/n, Overflow, DSGVO-Requests.
- `node tools/interact.js <site> [out]`: Status zu Stichzeiten (`?zeit=2027-01-20T12:00` geht auch im Browser),
  Kalender, Filter, Merkzettel-Summe, Zufallsteller, Reservierungsprüfungen und ein Handy-Durchlauf
  (Schnellzugriff, Menü, Kapitelleiste, Merkzettel-Blatt, Formular).

## Neues Projekt
1. Bilder in `.preview-cache/<projekt>` holen (Asset-Bridge, Modus `mirror`), `bilder_<projekt>.py` anpassen.
2. `build_diercksen.py` kopieren: Stammdaten, `HAUS_DATEN` (Zeiten, Sonderzeiten), Karten als Listen.
3. Bauen, beide Tests grün, ZIP nach `auslieferung/`.
