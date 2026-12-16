# Physiotherapie Königstraße: Hinweise zur neuen Website

Stand: 16.12.2026 (Version 2) · Paket: `auslieferung/physio-koenigstrasse-netlify.zip` (≈ 3,5 MB, 12 Seiten)
Quelle: `baukaesten/physio/generatoren/build_physio_koenigstrasse.py` → `webseiten/physio-koenigstrasse/`

Alle Inhalte stammen aus der Bildschirmaufnahme der bisherigen Jimdo-Seite
(16.12.2026). Die Seite selbst blockt automatische Abrufe (Cloudflare bei Jimdo).

## 1 · Bei Netlify hochladen

1. ZIP auf **app.netlify.com/drop** ziehen (`index.html` liegt im Hauptordner),
   danach die Seite einem Team zuordnen („Claim site“).
2. **Formular einschalten:** Site configuration → Forms → *Enable form detection*,
   dann die ZIP noch einmal hochladen. Formularname: `anfrage`.
3. **Benachrichtigung:** Forms → Form notifications → Email an `physio97-99@gmx.de`.
   Eine Testanfrage schicken.
4. **Domain:** physiotherapiekönigstrasse.de ist eine Umlaut-Domain, technisch
   `xn--physiotherapieknigstrasse-dsc.de`. Liegt sie bei Jimdo, braucht es dort den
   Auth-Code für den Umzug oder Zugriff auf die DNS-Einstellungen. Das Postfach
   läuft über GMX und ist vom Umzug nicht betroffen.
5. `_redirects` leitet vermutete alte Adressen weiter (`/dienstleistungen`,
   `/stellenangebote`, `/kontakt-und-oeffnungszeiten`). **Beim Umzug die echten
   Jimdo-Pfade prüfen** (im Browser die Unterseiten öffnen und die Adresse ablesen).
6. Vertrag zur Auftragsverarbeitung mit Netlify abschließen (die Datenschutz-
   erklärung setzt ihn voraus). Sitemap in der Google Search Console einreichen.

## 2 · Bitte bei der Praxis anfordern

1. **Logo als Originaldatei** (SVG, PDF oder große PNG). Das Logo auf der Seite ist
   aus der Bildschirmaufnahme nachgezeichnet: der Ring exakt, der Fuchs gut genug
   für Kopfzeile und Favicon, für Druck oder große Darstellung nicht.
2. **Fotos im Original.** Inhaberinnen, Räume und Kirchturm sind Ausschnitte aus
   der Aufnahme (max. 588 Pixel breit). Mit den Originalen werden sie scharf.
3. Optional: Fotos weiterer Teammitglieder, ein Foto der Fußpflege, ein Foto vom
   Hauseingang. Echte Fotos können die KI-Symbolbilder Schritt für Schritt ersetzen;
   Platz ist genug (das Paket darf bis etwa 9 MB wachsen, aktuell 3,5 MB).

## 3 · Bitte bestätigen oder prüfen lassen

1. **Formulierungen nach Heilmittelwerbegesetz** leicht entschärft: „stärkt das
   Immunsystem“ (Lymphdrainage) und „besonders effektiv bei …“ (Manuelle Therapie)
   sind weggelassen, „ideal bei“ ist zu „etwa bei“ geworden.
2. **Impressum** jetzt nach § 5 DDG (statt TMG) und mit dem Hinweis auf das
   Masseur- und Physiotherapeutengesetz (MPhG). Die Haftungsausschlüsse der alten
   Seite sind entfallen (sie haben meist keine rechtliche Wirkung).
3. **Verbraucherstreitbeilegung (§ 36 VSBG):** Pflicht ab mehr als zehn Beschäftigten.
   Mit sechs Therapeut:innen und drei Rezeptionistinnen kann das zutreffen; bitte klären.
4. **Kontaktformular:** fragt ausdrücklich die Einwilligung für Gesundheitsdaten ab
   (Art. 9 DSGVO), weil Patienten dort Beschwerden schildern.
5. Der Button **„Vertrag widerrufen“** und der Cookie-Banner der alten Seite fallen
   weg: Die Praxis schließt keine Verträge online, und die neue Seite setzt keine
   Cookies.
6. Auf der alten Fußpflege-Seite stand ein Knopf mit der Beschriftung „Button“
   ohne Ziel. Er ist ersetzt durch Anrufen und Terminanfrage.

7. **Neue Texte, die nicht von der alten Seite stammen** (allgemein formuliert, bitte
   von der Praxis gegenlesen lassen):
   - Leistungen: „Häufig angewendet bei“, „Gut zu wissen“ und die Hinweise
     „Ärztlich verordnungsfähig“ / „Ohne Verordnung“ je Leistung.
   - Körperkarte: kurze Sätze je Körperbereich mit passenden Leistungen.
   - Patienteninfo: Ablauf in vier Schritten, „Was Sie mitbringen“ (Verordnung,
     Befreiungsausweis, Befunde, bequeme Kleidung, großes Handtuch, etwas früher
     kommen) und die Fragen zu Privatversicherung, Absage und Hausbesuch. **Bitte
     prüfen:** Wird ein Handtuch erwartet? Gibt es eine Ausfallgebühr bei kurzfristiger
     Absage? Dann gehört sie auf diese Seite.
   - Zuzahlung (10 % + 10 € je Verordnung, unter 18 frei, Belastungsgrenze 2 % bzw.
     1 %) und Fristen (28/14 Tage, Unterbrechung über 14 Tage) sind gesetzlich
     belegt (§§ 32, 61, 62 SGB V; Heilmittel-Richtlinie §§ 15, 16).
   - Praxisgeschichte 1989 bis 2025 stammt aus dem Lebenslauf von Maren Reinicke.
8. **Hero-Video** ist ein KI-Symbolvideo (Higgsfield, Kling) und als „Symbolvideo“
   gekennzeichnet; es läuft stumm, lässt sich anhalten und startet bei reduzierter
   Bewegung gar nicht.

## 4 · Was neu ist (Version 2)

- **Leistungen ohne Kachelraster:** auf der Startseite ein nummerierter Index (01 bis
  10), daneben ein Bild, das mit der Zeile wechselt; auf der Leistungsseite zehn
  Kapitel mit mitlaufender Inhaltsangabe, Bild, „Häufig angewendet bei“ und
  „Gut zu wissen“, dazu die Schwerpunkte im Team (Vestibular-, Kopfschmerztherapie,
  Orthopädie).
- **Neue Seite Praxis:** echte Fotos als Polaroids mit Bildunterschrift,
  Praxisgeschichte 1989 bis 2025, Haltung der Praxis.
- **Neue Seite Patienteninfo:** Weg zum Termin, Mitbring-Liste, Rezept-Rechner,
  Zuzahlung als Formel, acht häufige Fragen.
- **Körperkarte** zeigt je Bereich passende Leistungen und verlinkt sie.
- **Hero-Video** im atmenden Rahmen; Zahlen als Typografie statt Karten; ruhigere
  Abschnittsauszeichnung (Linie und Kursivschrift statt Punkte).

## 5 · Was es seit Version 1 gibt

- Physio-Design in den Praxisfarben (Rot aus dem Logo, Creme, Altrosa), dazu
  Fraunces und Figtree, selbst gehostet; keine Fremd-Requests.
- Slogan „So beweglich wie ein Fuchs“ als Hauptzeile.
- **Wirbelsäule** als Scroll-Anzeige (24 Wirbel), Bewegungslinien wie im alten
  Seitenmotiv.
- **Körperkarte „Wo zwickt es?“:** Bereich antippen, er landet in der Anfrage.
- **Rezept-Rechner:** zeigt, bis wann die Behandlung beginnen muss (28 Tage,
  dringlich 14 Tage, Heilmittel-Richtlinie § 15).
- **Atem-Pause:** eine Minute geführtes Atmen.
- **Rezeption „jetzt besetzt“** nach den echten Zeiten.
- Therapie-Motive sind KI-Symbolbilder und als solche gekennzeichnet; Räume und
  Personen der Praxis werden nur mit echten Fotos gezeigt.
