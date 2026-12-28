# Übergabe: Restaurant Café Diercksen (Scharbeutz)

Statische Website im klassischen Stil (Garamond-Schriften, Bordeaux und Messing, gerahmte Bilder), 9 Seiten, ohne Server, ohne Cookies, ohne Tracking. Ordnerinhalt einfach auf den
Webspace laden (Startseite `index.html`). Größe etwa 4,4 MB, davon 3 MB Speisekarten-PDFs.

## Seiten
Start · Speisekarte · Mittagstisch · Kinderkarte · Öffnungszeiten (Termine, Kalender, Silvester) ·
Haus und Anfahrt (Gastraum, Terrasse, Anfahrt, Karte per Klick) · Reservierung · Impressum · Datenschutz

## Gadgets
- Live-Status „Jetzt geöffnet bis 21.00 Uhr“, kennt Mittwoch-Ruhetag, die Sonderöffnung 26.12.–05.01.
  und die Betriebsferien 06.01.–12.02.2027.
- Mittagstisch-Restzeit mit Balken und Uhr, Kalender mit allen Öffnungstagen.
- Speisekarte mit Suche, Veggie-Filter und Merkzettel (mit Summe, druckbar).
- Reservierung: prüft Ruhetag, Ferien und 24 Stunden Vorlauf, schreibt die E-Mail fertig vor.
- Silvester-Abschnitt und Ferien-Hinweise verschwinden nach ihrem Datum von selbst.

## Auf dem Handy
- Feste Leiste unten mit „Anrufen“ und „Reservieren“, auf jeder Seite in Daumenreichweite.
- Startseite: Aquarell direkt unter der Überschrift, Ferien-Hinweis vor der Heute-Tafel.
- Speisekarte: erstes Gericht früher sichtbar, Kapitelleiste läuft mit und zeigt das aktive Kapitel,
  Merkzettel öffnet als Blatt von unten (schließen per ×, Tippen daneben oder Escape).
- Öffnungszeiten: Terminliste statt drei Monatskalender, Kalender zum Aufklappen.
- Reservierung: heute nur noch Uhrzeiten ab jetzt, bei weniger als 24 Stunden erst der Hinweis aufs
  Telefon, Pflichtfelder markiert, Felder ab 16 px (kein Zoomen auf dem iPhone).
- Messing-Schrift und Feldränder dunkler für bessere Lesbarkeit (Kontrast nach WCAG AA).

## Pflege (für uns)
Öffnungszeiten, Sonderzeiten und Ferien stehen in `HAUS_DATEN` im Generator
(`baukaesten/gastro/generatoren/build_diercksen.py`), Karten als Listen darunter. Neu bauen, fertig.

## Offen ([PLATZHALTER])
1. Impressum: „Umsatzsteuer-ID DE25/025/02122“ von der alten Seite sieht nach Steuernummer aus. Echte USt-IdNr. (DE + 9 Ziffern) oder Steuernummer klären.
2. Datenschutz: Hoster und Logfile-Dauer eintragen, juristisch prüfen lassen.
3. Speisekarte: Bedeutung des Sternchens (*) und Allergene/Zusatzstoffe.
4. Aquarell des Hauses (signiert „Gabi Dwars“): Nutzungsrecht bestätigen.
5. Unser Haus: Plätze innen/Terrasse, Barrierefreiheit, Hunde, Parken, Bushaltestelle.
6. Silvester: Die alte Seite nennt zwei verschiedene Zeitangaben (17.30/20.00 und 18.00/20.00). Weil ausgebucht, sind keine Zeiten übernommen.
7. Logo: Es gibt nur eine kleine Rastergrafik (220 px). Die Wortmarke ist hier als Schrift gesetzt. Falls eine Vektordatei existiert, gern nachreichen.

## Quellen
Texte, Preise, Zeiten, Impressum: restaurant-cafe-diercksen.de (Stand 28.12.2026).
Fotos: bisherige Website und Instagram @restaurant_cafe_diercksen.
