# Baukasten „UGC“ · Portfolio für Content Creator

Mehrseitiges Portfolio für UGC-Creatorinnen und -Creator (Start, Portfolio, Leistungen, Kooperationen, Preise, Über mich, Kontakt): Hochformat-Videos in Handy-Rahmen,
Filter nach Nische, Lightbox, Fallbeispiel einer Kooperation, Preis-Zettel mit Nutzungsrechten,
Anfrageformular für Marken (Netlify Forms). Vanilla HTML/CSS/JS, keine fremden Server, keine Cookies.

## Aufbau
- `css/ugc.css` – Gestaltung (Instrument Serif, DM Sans, Caveat; Creme/Rosé/Tinte)
- `js/ugc.js` – Kopfzeile, Menü, Reveals, Videos nur im Sichtbereich, Filter, Lightbox
- `fonts/` – selbst gehostete Schriften (OFL)
- `tools/shot.js` – Screenshot-QA (Reveal-Zählung n/n, Fremd-Hosts, Overflow)
- `generatoren/build_johanna_rotti.py` – erstes Projekt

## Neues Projekt in 5 Schritten
1. Inhalte der Person über die Asset-Bridge holen: TikTok `ytdlp-list` und `ytdlp`, Instagram
   über die öffentliche Ansicht `https://www.instagram.com/<handle>/embed/` im Modus `render`
   (Profilseiten selbst zeigen eine Login-Wand). Signierte Bild-URLs sofort laden, sie laufen ab.
2. Clips sichten (Kontaktabzug mit ffmpeg): keine erkennbaren Dritten, keine fremden Marken ohne
   Kennzeichnung, Kooperationen als Werbung markieren.
3. Generator kopieren, `CLIPS`, `FOTOS`, `ZAHLEN`, Texte anpassen. Videos werden ohne Tonspur
   kodiert (`-an`): Musik auf TikTok ist nur in der App lizenziert.
4. `python3 baukaesten/ugc/generatoren/build_<projekt>.py --zip`
5. QA: `node baukaesten/ugc/tools/shot.js webseiten/<projekt> <out> index.html …` plus
   Funktionstest (Filter, Lightbox, reduzierte Bewegung, Formular).

## Regeln
- Nur Zahlen nennen, die öffentlich belegt sind, mit Stand-Datum.
- Preise nur mit Freigabe der Person, sonst „auf Anfrage“.
- Menü: Seitenlinks mit `aria-current`, Mobil-Menü-Stile nur auf `.mnav nav a`, sonst überschreiben sie den Knopf.
- Lehre: gedrehte Elemente mit `rotate:` statt `transform`, sonst hebt der Reveal (`transform:none`) die Drehung auf.
