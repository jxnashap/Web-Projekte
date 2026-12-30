# Baukästen · Übersicht

Alle wiederverwendbaren Website-Kits an einem Ort. Jeder Baukasten hat ein eigenes README,
mindestens einen Generator (`generatoren/build_<projekt>.py`) als Vorlage und ein
QA-Werkzeug (`tools/shot.js`, Reveal-Zählung muss n/n sein). Diese Liste nutzt auch der
Bau-Agent in Scharp (Website-Aufträge), um den passenden Baukasten zu wählen.

| Baukasten | Für wen | Vorlage (Generator) | Hosting |
|---|---|---|---|
| `quiet-luxury` | Standard: Handwerk, Dienstleister, Studios | `build_innoweb.py`, `build_room23.py`, `build_bq.py` | statisch |
| `premium-estate` | teure Zielgruppen: Golf, Hotel, Immobilien, SaaS mit Premium-Anspruch | `build_strandgruen.py`, `build_myimmoapp.py` | statisch |
| `ruhig-modern` | breite, auch ältere Zielgruppe: Fahrschule, Praxis, Beratung; mit PHP-Redaktion inkl. Fotos | `build_letsdrive.py` | Webspace mit PHP (IONOS) |
| `physio` | Physio-, Ergo-, Massagepraxen (Heilmittelwerbegesetz beachten) | `build_physio_koenigstrasse.py` | Netlify (Forms) |
| `autohaus` | Autohäuser, Gebrauchtwagen, Werkstätten | `build_bruns.py` | Netlify (Forms) |
| `drehbuch` | Video-, Social-Media- und Kreativagenturen | `build_scm.py` | statisch |
| `neon` | Clubs, Partyreihen, Bars, Events | `build_cherry_moon.py` | statisch |
| `gastro` | Cafés, Restaurants, Bistros: Live-Öffnungsstatus, Speisekarte mit Filter und Merkzettel, Reservierung per E-Mail | `build_diercksen.py` | statisch |
| `ugc` | Content Creator, Influencer, UGC-Portfolios (mehrseitig) | `build_johanna_rotti.py` | Netlify (Forms) |
| `redaktion-php` | Zusatz: Kunde pflegt Hinweise, Zeiten, Termine, Stellen selbst (ohne Datenbank) | siehe README | Webspace mit PHP |
| `redaktion` | Zusatz: Redaktion mit Supabase (Vereins-Website SSV) | siehe README | Vercel + Supabase |

## Gemeinsame Regeln (aus den Projekten gelernt)

- Schriften immer selbst hosten (WOFF2 + Lizenz), keine Google Fonts, keine CDNs. **Achtung:** Die Generatoren von `quiet-luxury` und `premium-estate` laden noch Google Fonts; beim nächsten Bau auf lokale Dateien umstellen.
- Keine Cookies, kein Tracking, Karten und Videos nur per Zwei-Klick. Dann braucht es kein Cookie-Banner.
- Nur belegte Fakten, alles andere als `[PLATZHALTER]`. Design-Vorbilder nie kopieren.
- Gedrehte Elemente mit `rotate:` statt `transform`, sonst hebt der Reveal (`transform:none`) die Drehung auf.
- Ab etwa sieben Abschnitten mehrseitig bauen, mit Menüpunkten, Brotkrumen und Weiter-Link.
- Leistungen nicht als gleichförmige Icon-Kacheln („sieht nach KI aus“), lieber nummerierte Liste oder Index.
- Social-Media-Clips auf Websites immer ohne Ton (Musikrechte), keine erkennbaren Dritten.
- Touch-Ziele mindestens 44 px, `prefers-reduced-motion` und ein Stand ohne JavaScript.

Herkunft: quiet-luxury und premium-estate von `main`; drehbuch (SCM Creatives), neon (Cherry Moon),
ruhig-modern (Let's Drive Kiel, Stand mit Fotos-Redaktion vom 16.11.2026), redaktion-php
(Let's Drive Kiel), redaktion (SSV), autohaus (Bruns), physio (Physio Königstraße),
ugc (Johanna Rotti), jeweils vom Projektzweig übernommen; gastro neu gebaut für Café Diercksen.
