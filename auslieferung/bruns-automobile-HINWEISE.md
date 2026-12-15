# Bruns Automobile: Hinweise zur neuen Website

Stand: 15.12.2026 · Paket: `auslieferung/bruns-automobile-netlify.zip` (≈ 5 MB)
Quelle: `baukaesten/autohaus/generatoren/build_bruns.py` → `webseiten/bruns-automobile/`

## 1 · Bei Netlify hochladen

1. Auf **app.netlify.com/drop** die ZIP-Datei in das Feld ziehen. `index.html` liegt
   direkt im Hauptordner der ZIP, so wie Netlify Drop es braucht.
2. Danach im Netlify-Konto **„Claim site“** bzw. die Seite einem Team zuordnen,
   sonst verfällt sie nach einer Stunde.
3. **Formulare einschalten** (sonst kommen keine Anfragen an):
   Site configuration → Forms → **Enable form detection**, danach die ZIP **noch
   einmal** hochladen (Deploys → Drag and drop). Netlify erkennt dann die drei
   Formulare `kontakt`, `ankauf` und `suchauftrag`.
4. **Benachrichtigung**: Forms → Form notifications → Add notification → Email →
   `info@bruns-automobile.de`. Testanfrage über jedes Formular schicken.
5. **Domain** `bruns-automobile.de` und `www.` unter Domain management verbinden.
   Die bisherige Seite (TYPO3) hat die Johannes J. Matthies GmbH & Co. KG erstellt;
   wahrscheinlich liegt die Domain auch dort. **Wichtig:** nur die Einträge für die
   Website ändern (A/AAAA bzw. CNAME), die MX-Einträge für das Postfach bleiben.
   Ablauf je Anbieter: Vault `03 - InnoWeb/Prozess/Domain-verbinden.md`.
6. `_redirects` leitet die alten Adressen weiter (`/kontakt-anfahrt` → `/kontakt/`,
   `/fahrzeuge/gebrauchtwagen-verkauf` → `/fahrzeuge/` usw.), `_headers` setzt
   Sicherheits-Header und eine Content-Security-Policy.
7. Sitemap in der Google Search Console einreichen: `/sitemap.xml`.
8. **AV-Vertrag**: Netlify bietet einen Vertrag zur Auftragsverarbeitung (DPA) an,
   den bitte im Netlify-Konto abschließen. Die Datenschutzerklärung setzt ihn voraus.

Kosten: Netlify Free reicht für die Seite; Netlify Forms enthält im Free-Tarif
nur eine begrenzte Zahl an Einsendungen pro Monat (aktuellen Stand vor dem
Angebot prüfen).

## 2 · Bitte beim Kunden bestätigen

1. **Samstag:** Die Website sagt „nur nach Terminvereinbarung“. Auf AutoScout24 steht
   „Sa. 10 bis 13 Uhr“, das Schild am Büro nennt ebenfalls Samstagszeiten. Was gilt?
2. **Zeitleiste „Über uns“:** 1966 bis 1991 Stephan Bruns bei Opel, 1992 Gründung,
   2013 Übernahme der Geschäftsführung durch Christian Bruns, heute Inhaber Maximo
   Bruns. Quelle: das eigene Händlerprofil auf AutoScout24 und das Impressum. Stimmt
   das so, und darf es auf die Seite?
3. **Werkstatt:** Im alten Menü stand „Zur Werkstatt“ mit Link auf
   bruns-autofit.de. Die Seite ist zurzeit leer, deshalb ist sie nicht verlinkt.
   Gibt es die Werkstatt noch, und soll sie eine eigene Seite bekommen?
4. **HU-Erinnerung:** Die alte Seite hat Kennzeichen und E-Mail gespeichert und
   Erinnerungen verschickt. Die neue Seite rechnet nur im Browser und bietet eine
   Kalender-Erinnerung zum Herunterladen, ohne Daten zu speichern. Passt das?
5. **Marken im Band:** Volkswagen, Audi, BMW, Ford, Škoda (so auf der alten Seite).
6. **Bewertungen:** Auf AutoScout24 gibt es nur fünf ältere Bewertungen. Gibt es ein
   Google-Unternehmensprofil, dessen Bewertungen wir verlinken sollen?
7. **AutoScout24-Profil** läuft noch unter „Stephan Bruns Automobile e.K., Inh.
   Christian Bruns“. Sollte aktualisiert werden.
8. **Team-Fotos** für „Über uns“ wären ein großer Gewinn.

## 3 · Was neu ist

- Dunkles Design in den Farben des Firmenschilds (Nachtblau, Gold), Logo als Vektor.
- Hero-Video: das echte Hoffoto, mit KI dezent animiert (Fahnen, Kamerafahrt).
  Alle Fotos sind echte Aufnahmen vom Hof, einige mit KI hochskaliert (im
  Impressum vermerkt).
- Auto-Details: Kennzeichen „HL BA 1992“, Tacho mit Jahren am Markt, Kilometerzähler
  „1992“, Kontrollleuchten, die beim Scrollen „Zündung an“ spielen, Fahrbahn-
  markierungen, H-Schaltung für die drei Schritte beim Ankauf, Parkschild,
  HU-Planer mit Prüfplakette in der Farbe des Jahres.
- Eigene Seite **Ankauf** mit Bewertungsformular, **Suchauftrag** auf der
  Fahrzeugseite, mobile Aktionsleiste (Anrufen, WhatsApp, Route).
- Fahrzeugbestand von mobile.de und Google Maps erst nach Klick (DSGVO),
  keine Cookies, keine externen Schriften.
