# Baukasten „Autohaus"

Für Autohäuser, Gebrauchtwagenhändler, Werkstätten. Dunkle Asphaltflächen, eine
Akzentfarbe aus der Marke des Kunden, Barlow (nach Verkehrsschildern) selbst
gehostet, null Fremd-Requests, Hosting auf Netlify (Formulare per Netlify Forms).
Erstes Projekt: Bruns Automobile, Lübeck (`generatoren/build_bruns.py`).

## Auto-Details (alle in `css/autohaus.css` + `js/autohaus.js`)

| Baustein | Markup | Verhalten |
|---|---|---|
| Kennzeichen | `.plate` mit `.plate-eu`, `.plate-seal` | statisch, z. B. „HL BA 1992" |
| Tacho | `figure[data-gauge][data-value][data-max]` + `gauge_svg()` | Nadel und Bogen fahren beim Einblenden auf den Wert, Zahl zählt hoch |
| Kilometerzähler | `[data-odo]` + `odometer("1992")` | Ziffernrollen drehen auf die Zahl |
| Kontrollleuchten | `.lamps[data-lamps] > .lamp` | „Zündung an": alle kurz an, dann nacheinander dauerhaft |
| Fahrbahn | `.lane` / `.lane-light` | Mittelstreifen läuft durch |
| H-Schaltung | `[data-gearbox]` mit `.gate`, `.step[data-gear]` | Knauf folgt dem Schritt im Blick |
| HU-Planer | `[data-hu]` + `hu_planer()` | Plakette in Jahresfarbe (StVZO Anl. IX: 2026 blau, 2027 gelb, 2028 braun, 2029 rosa, 2030 grün, 2031 orange), Resttage, .ics-Erinnerung, alles lokal |
| Parkschild | `.sign-p` | Zeichen 314 als Hinweis auf Kundenparkplätze |
| Scheinwerfer | `.hero::before` | Lichtkegel streicht einmal über das Hero-Bild |
| Tankanzeige | `.hd-progress` | Lesefortschritt an der Header-Kante |
| Zwei-Klick | `[data-embed]` | mobile.de-Bestand / Google Maps erst nach Klick |
| Öffnungszeiten | `[data-hours]`, `[data-open]`, Quelle `[data-hours-src]` | „Jetzt geöffnet" in Europe/Berlin |

Ohne JS und bei `prefers-reduced-motion` ist alles sichtbar und ruhig.

## Neues Projekt

1. Material über die Asset-Bridge holen (`mirror`, `shot`, `render`).
2. Logo: `python3 generatoren/trace_logo_einfarbig.py logo.webp assets/img/logo.svg`
   (einfarbiges Logo mit Transparenz → SVG mit `currentColor`).
3. Fotos zu klein? Über Higgsfield `media_import_url` (öffentliche URL des Kunden)
   und `upscale_image` (2K, 2 Credits). Bänder 4:1 lassen sich nicht hochskalieren.
4. `build_bruns.py` kopieren, Fakten oben austauschen, Akzentfarbe in `:root`.
5. QA: `node tools/shot.js <site> <out> index.html fahrzeuge/index.html …`
   (Unterordner-Seiten als Argumente übergeben). Reveals müssen n/n sein.
6. `--zip` baut das Netlify-Paket (`index.html` im Hauptordner).

Schriften: `npm i @fontsource/barlow @fontsource/barlow-condensed`, der Generator
kopiert die woff2 nach `assets/fonts/`.
