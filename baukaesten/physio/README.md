# Baukasten „Physio"

Für Physiotherapie-, Ergo- und Massagepraxen. Warm und ruhig (Creme, Praxisfarbe,
Altrosa, Salbei), Fraunces + Figtree aus `fonts/` (OFL), null Fremd-Requests,
Hosting auf Netlify mit Netlify Forms. Erstes Projekt: Physiotherapie Königstraße,
Lübeck (`generatoren/build_physio_koenigstrasse.py`).

## Physio-Details

| Baustein | Markup | Verhalten |
|---|---|---|
| Wirbelsäule | `.spine` mit 24 `i` (7 Hals-, 12 Brust-, 5 Lendenwirbel) | füllt sich beim Scrollen, ab 1300 px Breite sichtbar |
| Bewegungslinie | `wave()` → `svg.wave.draw` | zeichnet sich beim Einblenden, Wirbel-Punkte erscheinen |
| Atem-Blob | `.blob` | Bildmaske, die langsam „atmet“ (border-radius) |
| Körperkarte | `[data-bodymap]` mit `.zone[data-zone]` und Liste | Auswahl übernimmt den Bereich per `?bereich=` ins Formular |
| Rezept-Rechner | `[data-rezept]` | 28 bzw. 14 Kalendertage (HeilM-RL § 15), vorsichtig gerechnet |
| Atem-Pause | `[data-breath]` | 4 s ein, 2 s halten, 6 s aus, fünf Runden |
| Rezeption | `[data-open]`, Quelle `[data-hours-src]` | mehrere Zeitfenster pro Tag, Europe/Berlin |
| Wellen | `welle("zu-blush")` | weiche Übergänge zwischen Abschnitten |

Ohne JS und bei `prefers-reduced-motion` ist alles sichtbar und ruhig.

## Neues Projekt

1. Material über die Asset-Bridge. Blockt die Seite (Cloudflare, z. B. Jimdo), den
   Kunden um eine Bildschirmaufnahme bitten: Frames mit ffmpeg ziehen
   (`fps=1`), Texte lesen, Fotos und Logo aus den Frames schneiden.
2. Logo aus kleinen Vorlagen: Ring als exakter SVG-Kreis, Inneres mit potrace aus
   gemittelten Frames (siehe Projektnotiz in der Vault), Original anfordern.
3. Generator kopieren, Fakten und Farben (`--red`, `--blush`) tauschen.
4. Heilmittelwerbegesetz: keine Heilversprechen („stärkt“, „besonders effektiv“).
5. Kontaktformular: Einwilligung für Gesundheitsdaten (Art. 9 DSGVO).
6. QA: `node tools/shot.js <site> <out> index.html leistungen/index.html …`
