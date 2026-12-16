# Physiotherapie Königstraße: Hinweise zur neuen Website

Stand: 16.12.2026 · Paket: `auslieferung/physio-koenigstrasse-netlify.zip` (≈ 1 MB)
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
3. Optional: Fotos weiterer Teammitglieder, ein Foto der Fußpflege.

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

## 4 · Was neu ist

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
