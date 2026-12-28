# Baukasten „gastro“

Für Cafés, Restaurants, Bistros und Imbisse. Warm, freundlich, mit kleinen Gadgets, die Gästen
wirklich helfen. Erstes Projekt: Restaurant Café Diercksen, Scharbeutz (`build_diercksen.py`).

## Design
- Aquarellpapier (Creme), Markise mit Bogenkante oben (wiegt sich im Wind), Wellen über dem Fuß,
  Möwen im Hero, Polaroids mit Klebestreifen, Kreidetafel, Handschrift (Caveat) als Akzent.
- Schriften lokal: Fraunces (Titel), Figtree (Text), Caveat (Hand). Lizenz in `fonts/OFL.txt`.
- Farben über `:root` in `css/gastro.css` (`--rot` = Markise/Marke, `--ostsee`, `--papier` …).

## Gadgets (alle in `js/gastro.js`, Daten als JSON in `#haus-daten`)
- **Live-Status** „Jetzt geöffnet bis …“ in der Infoleiste, mit Ruhetag, Sonderöffnung und Betriebsferien.
- **Heute-Karte** mit Mittagstisch-Restzeit und Balken, **analoge Uhr** auf der Mittagstisch-Seite.
- **Kalender** (aktueller + nächster Monat) mit offen/Sonderöffnung/Ruhetag/Ferien.
- **Ablaufende Hinweise**: `data-bis="JJJJ-MM-TT"` blendet Abschnitte danach automatisch aus (Silvester, Ferien).
- **Speisekarte**: Suche, Veggie-Schalter, Kapitel-Leiste mit Scrollspy, Merkzettel als Kassenbon
  (Local Storage, druckbar, kein Bestellsystem), „Ich kann mich nicht entscheiden“-Zufallsteller.
- **Reservierung ohne Server**: prüft Ruhetag, Ferien, 24-Stunden-Vorlauf, Stühle-Animation pro Person,
  baut eine fertige E-Mail (mailto). Ohne JavaScript: `action="mailto:"`.
- Kinderkarte mit krabbelnder Krabbe und Sandburg, Dampf über der Suppe.
- Google-Maps-Karte nur per Zwei-Klick. Keine Cookies, kein Tracking.

## Test
- `node tools/shot.js <site> <out>`: Screenshots, Reveals n/n, Overflow, DSGVO-Requests.
- `node tools/interact.js <site> [out]`: Status zu Stichzeiten (`?zeit=2027-01-20T12:00` geht auch im Browser),
  Kalender, Filter, Merkzettel-Summe, Zufallsteller, Reservierungsprüfungen.

## Neues Projekt
1. Bilder in `.preview-cache/<projekt>` holen (Asset-Bridge, Modus `mirror`), `bilder_<projekt>.py` anpassen.
2. `build_diercksen.py` kopieren: Stammdaten, `HAUS_DATEN` (Zeiten, Sonderzeiten), Karten als Listen.
3. Bauen, beide Tests grün, ZIP nach `auslieferung/`.
