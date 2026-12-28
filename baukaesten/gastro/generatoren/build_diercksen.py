"""Generator: Restaurant Café Diercksen, Scharbeutz (Baukasten „gastro“).

Stil: klassisch (css/gastro.css, fonts-klassisch). Quellen: bestehende Website restaurant-cafe-diercksen.de (über die Asset-Bridge gespiegelt,
.preview-cache/diercksen) und das öffentliche Instagram-Profil restaurant_cafe_diercksen.
Nur belegte Angaben; Offenes steht als [PLATZHALTER] im Text und in UEBERGABE.md.

Aufruf:  python3 baukaesten/gastro/generatoren/bilder_diercksen.py   (einmal, Bilder)
         python3 baukaesten/gastro/generatoren/build_diercksen.py
"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KIT = ROOT / "baukaesten/gastro"
OUT = ROOT / "webseiten/cafe-diercksen"
SRC = ROOT / ".preview-cache/diercksen/mirror/restaurant-cafe-diercksen.de"

E = html.escape

# ───────────────────────── Stammdaten (alle von der bisherigen Website) ─────────────────────────
NAME = "Restaurant Café Diercksen"
STRASSE = "Strandallee 130"
ORT = "23683 Scharbeutz"
TEL = "+49 4503 75839"
TEL_LINK = "+49450375839"
TEL_ANZEIGE = "04503 75839"
MAIL = "info@restaurant-cafe-diercksen.de"
INSTAGRAM = "https://www.instagram.com/restaurant_cafe_diercksen/"
FACEBOOK = "https://www.facebook.com/Restaurantcafediercksen"
KARTE_EMBED = ("https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d1914.6093254602138!2d10.752205755121775"
               "!3d54.027899915218086!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x47b27410c9d0215d"
               "%3A0x4b4aa857d8618096!2sRestaurant%20Cafe%20Diercksen!5e0!3m2!1sde!2sde!4v1718189335718")
ROUTE = "https://www.google.com/maps/dir/?api=1&destination=Restaurant+Cafe+Diercksen+Strandallee+130+23683+Scharbeutz"

HAUS_DATEN = {
    # 0 = Sonntag … 6 = Samstag; Mittwoch Ruhetag
    "zeiten": {"0": ["11:30", "21:00"], "1": ["11:30", "21:00"], "2": ["11:30", "21:00"], "3": None,
               "4": ["11:30", "21:00"], "5": ["11:30", "21:00"], "6": ["11:30", "21:00"]},
    "mittagBis": "17:00",
    "sonder": [
        {"von": "2026-12-26", "bis": "2027-01-05", "typ": "offen", "auf": "11:30", "zu": "21:00"},
        {"von": "2027-01-06", "bis": "2027-02-12", "typ": "ferien"},
    ],
}

# ───────────────────────── Karten (Stand der bisherigen Website) ─────────────────────────
V = True  # vegetarisch laut Karte


def g(name, preis, info="", veg=False, extra=None):
    return {"name": name, "preis": preis, "info": info, "veg": veg, "extra": extra or []}


SPEISEKARTE = [
    ("vorspeisen", "Vorspeisen", "zum Anfang", [
        g("Hausgemachtes Schweineschmalz", 280, "Bauernbaguette oder Dip des Tages"),
        g("Knoblauchbrot (2 Stücke)", 590, "", V),
        g("Bruschetta", 810, "Tomatenwürfel, Frühlingslauch, Knoblauch, Baguette", V),
        g("Rote-Bete-Carpaccio", 1290, "Walnüsse, Feta, Rucola, Olivenöl, Baguette", V),
        g("Büffel-Mozzarella auf Tomatenscheiben", 1290, "Balsamicocreme, Rucolapesto, Baguette", V),
        g("Riesengarnelen (Black Tiger) in Kräuterbutter", 1570, "Knoblauchdip, Knoblauchbrot (7 bis 8 Stück, je nach Größe)"),
        g("Matjesfilet auf Körnerbrot", 890, "Butter, Zwiebeln, Tomaten-Gurken-Salat"),
        g("Zwei Reibekuchen mit Räucherlachs", 990, "Sahnemeerrettich"),
    ]),
    ("suppen", "Suppen", "heiß und hausgemacht", [
        g("Garnelensüppchen", 890, "Räucherlachsstreifen, Baguette"),
        g("Fischsuppe", 1190, "Safran, Dorsch, Riesengarnele, Baguette", extra=["Kleine Portion ohne Riesengarnele: 8,90 €"]),
        g("Tomatencremesuppe", 790, "Sahne, Baguette", V),
    ]),
    ("salate", "Salate", "frisch vom Brett", [
        g("Kleiner gemischter Salat", 690, "French Dressing", V),
        g("Gemischter Salat", 900, "Feldsalat, Blattsalat, Gurkensalat, Möhre, Tomate, Mais, French- oder Kräuterdressing, Baguette", V,
          ["+ Thunfisch 3,50 €", "+ Räucherlachs 5,00 €", "+ Putenstreifen 7,00 €", "+ 5 Riesengarnelen (Black Tiger) 9,00 €",
           "+ gebackener Tofu mit Walnüssen (vegetarisch) 7,00 €", "+ Feta (vegetarisch) 3,00 €"]),
        g("Bunte Blattsalate mit Rumpsteakstreifen (160 g) und Feta", 1950, "French Dressing, Baguette"),
    ]),
    ("klassiker", "Klassiker", "wie früher", [
        g("Drei Reibekuchen", 760, "Apfelmus", V),
        g("Toast Hawaii", 1270, "gekochter Saftschinken*, Ananas, Käse, Salat"),
        g("Gebackener Camembert", 1300, "Preiselbeeren, gebackene Petersilie, Baguette, Salat", V),
        g("Bauernfrühstück", 1440, "Bratkartoffeln, Zwiebeln, Speck, im Omelette, Gewürzgurke, Salat (ohne Speck vegetarisch)"),
        g("Gebackener Tofu mit Walnüssen", 1470, "Kartoffelwürfel, Pfannengemüse", V),
        g("Ofenkartoffel", 1090, "Sour Cream, Salat", V),
        g("Ofenkartoffel mit Putenbruststreifen", 1690, "Sour Cream, Salat"),
        g("Ofenkartoffel mit Räucherlachsstreifen", 1750, "Sour Cream, Salat"),
        g("Ofenkartoffel mit Riesengarnelen (Black Tiger)", 2290, "Sour Cream, 7 bis 8 Stück je nach Größe, Salat"),
    ]),
    ("nudeln", "Nudelgerichte", "al dente", [
        g("Penne Carbonara „Art des Hauses“", 1190, "Schinkenstreifen*, Tomate"),
        g("Spaghetti Bolognese", 1280, "geriebener Käse"),
        g("Pesto-Spaghetti", 1120, "hausgemachtes Rucolapesto, Tomate", V),
        g("Pesto-Spaghetti mit Riesengarnelen (Black Tiger)", 2290, "hausgemachtes Rucolapesto, Tomate, 7 bis 8 Stück je nach Größe"),
    ]),
    ("fisch", "Fischgerichte", "frisch von der Küste", [
        g("Backfisch vom Seelachsfilet (paniert)", 1350, "Remouladensoße, Bratkartoffeln mit Speck"),
        g("Matjesfilet mit Zwiebeln", 1620, "2 bis 3 Stück je nach Größe, Speckbohnen, Bratkartoffeln mit Speck"),
        g("Matjesfilet mit Hausfrauensoße", 1450, "2 bis 3 Stück je nach Größe, Petersilienkartoffeln von Pumps Kartoffelhof"),
        g("Gedünstetes Dorschfilet", 2520, "Senfsahnesoße, Petersilienkartoffeln von Pumps Kartoffelhof"),
        g("Kabeljaufilet", 2700, "gebraten, Kartoffelwürfel, Pfannengemüse"),
        g("Schollenfilet in Zitronenbutter", 2300, "gebraten, Petersilienkartoffeln von Pumps Kartoffelhof"),
        g("Gebratenes Lachsfilet", 2650, "Blattspinat in Rahm, Petersilienkartoffeln von Pumps Kartoffelhof, Sauce hollandaise"),
        g("Kutterscholle „Finkenwerder Art“", 2450, "gebratener Speck, Bratkartoffeln mit Speck"),
        g("Kutterscholle „Büsumer Art“", 2450, "gebratene Garnelen, Petersilienkartoffeln von Pumps Kartoffelhof"),
        g("Scharbeutzer Fischteller", 2720, "gebratener Lachs, Kabeljau, Schollenfilet auf Spaghetti mit hausgemachtem Rucolapesto, Sauce béarnaise"),
    ]),
    ("fleisch", "Fleischgerichte", "vom Grill und aus der Pfanne", [
        g("Currywurst", 1250, "hausgemachte Currysoße, Pommes"),
        g("Schlemmertoast mit Schweinerückensteak", 1520, "Pfirsich, Sauce hollandaise"),
        g("Putensteak", 1850, "Spaghetti, Champignons in Rahm"),
        g("Schnitzel „Wiener Art“", 1610, "paniertes Schweineschnitzel, Bratkartoffeln mit Speck, Preiselbeeren"),
        g("Schweinerückensteak „Schweizer Art“", 1710, "gekochter Schinken*, Käse gratiniert, Kräuterbutter, Pommes"),
        g("Jägerschnitzel", 1790, "paniertes Schweineschnitzel, Champignons in Rahmsoße, Kroketten"),
        g("Medaillons vom Schweinefilet", 1950, "Pfeffersoße, Zucchini, Rosmarinkartoffeln"),
        g("Grillteller", 2360, "Rumpsteak, Schweinefilet, Putenbrust, Kräuterbutter, Speckbohnen, Pommes frites"),
        g("Argentinisches Rumpsteak vom Grill, 220 g", 2790, "Kräuterbutter, Ofenkartoffel mit Sour Cream",
          extra=["300 g: 35,00 €", "Im Ofen gegarte Butterzwiebel mit Kräutern: + 3,50 €"]),
    ]),
]

MITTAGSKARTE = [
    g("Erbseneintopf", 980, "Bockwurst"),
    g("Kartoffelcremesuppe", 1080, "Gemüseeinlage, Bockwurst"),
    g("Bunter frischer Salatteller mit Thunfisch", 1190, "Kräuterdressing, Baguette"),
    g("Matjesfilet „Holsteiner Art“", 1220, "Hausfrauensoße, Bratkartoffeln"),
    g("Zwei Reibekuchen", 990, "Räucherlachs, Sahnemeerrettich"),
    g("Currywurst", 1250, "hausgemachte Currysoße, Pommes"),
    g("Portion gedünstetes Ostseedorschfilet", 1650, "Senfsahnesoße, „Pumps Gleschendorfer Kartoffeln“"),
    g("Backfisch vom Seelachs (paniert)", 1350, "Remouladensoße, Bratkartoffeln"),
    g("Paniertes Schweineschnitzel", 1350, "Pommes"),
]

KINDERKARTE = [
    g("Kinderschnitzel mit Pommes", 790),
    g("Rostbratwürstchen mit Pommes", 690),
    g("Chicken Nuggets mit Pommes", 790),
    g("Kinderspaghetti Bolognese", 690),
    g("Fischstäbchen mit Kartoffeln", 690),
    g("2 Kartoffelpuffer mit Apfelmus", 550, "", V),
    g("Portion Kartoffeln mit brauner Soße, Erbsen und Möhren", 590),
    g("Portion Erbsen und Möhren", 290, "", V),
]

SILVESTER = {
    "vor": ["Räucherlachs, Forellenfilet und Avocado-Apfel-Tatar mit Sahnemeerrettich und Baguette",
            "Garnelensüppchen mit Baguette",
            "Gemischter Salat mit French Dressing, Granatapfelkernen und Croutons"],
    "haupt": ["Gebratenes Lachsfilet auf Blattspinat in Rahm, Petersilienkartoffeln von Pumps Kartoffelhof",
              "Rumpsteak mit Kräuterbutter, Ofenzwiebel, Vichykarotten und Rosmarinkartoffeln",
              "Jägerschnitzel mit Champignons in Rahmsoße und Kroketten, Feldsalat mit Tomatenwürfeln"],
    "dessert": "Duett von Crème brûlée und Mousse au Chocolat",
    "preis": "48,50 €",
}

# ───────────────────────── Bausteine (Stil „klassisch“) ─────────────────────────
SEITEN = [  # (datei, menüname)
    ("index.html", "Start"),
    ("speisekarte.html", "Speisekarte"),
    ("mittagstisch.html", "Mittagstisch"),
    ("kinderkarte.html", "Kinderkarte"),
    ("aktuelles.html", "Öffnungszeiten"),
    ("haus.html", "Haus und Anfahrt"),
]
WEITER = {
    "index.html": ("speisekarte.html", "Speisekarte"),
    "speisekarte.html": ("mittagstisch.html", "Mittagstisch"),
    "mittagstisch.html": ("kinderkarte.html", "Kinderkarte"),
    "kinderkarte.html": ("aktuelles.html", "Öffnungszeiten"),
    "aktuelles.html": ("haus.html", "Haus und Anfahrt"),
    "haus.html": ("reservieren.html", "Reservierung"),
    "reservieren.html": ("haus.html", "Haus und Anfahrt"),
}
ROEMISCH = ["I", "II", "III", "IV", "V", "VI", "VII"]

ICON = {
    "tel": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18v14H3z" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="m3 6 9 7 9-7" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
    "ort": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 22s7-6.4 7-12a7 7 0 1 0-14 0c0 5.6 7 12 7 12z" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="10" r="2.4" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
    "uhr": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>',
    "pdf": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h9l5 5v15H6z" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M12 9v7m-3-3 3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>',
    "insta": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="17.5" cy="6.5" r="1.1" fill="currentColor"/></svg>',
    "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8.5c0-.3.2-.5.5-.5z" fill="currentColor"/></svg>',
}
ZIER = '<div class="zier" aria-hidden="true"><i></i></div>'
UHR = ('<svg class="uhr" data-uhr viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="56" fill="#fffdf9" stroke="#9c7c46" stroke-width="1.5"/>'
       '<circle cx="60" cy="60" r="51" fill="none" stroke="#d9c7a3" stroke-width="1"/>'
       + "".join(f'<line x1="60" y1="12" x2="60" y2="{19 if i % 3 == 0 else 16}" stroke="#231c19" stroke-width="{2.2 if i % 3 == 0 else 1}" transform="rotate({i * 30} 60 60)"/>' for i in range(12))
       + '<line class="zeiger h" x1="60" y1="60" x2="60" y2="34" stroke="#231c19" stroke-width="3.5" stroke-linecap="round"/>'
       '<line class="zeiger m" x1="60" y1="60" x2="60" y2="20" stroke="#6b1824" stroke-width="2" stroke-linecap="round"/>'
       '<circle cx="60" cy="60" r="3.5" fill="#231c19"/></svg>')


def euro(cent: int) -> str:
    return f"{cent / 100:.2f}".replace(".", ",") + " €"


def bild(name, alt, w, h, cls="", eager=False, sizes="(max-width: 900px) 100vw, 50vw"):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="img/{name}.webp" srcset="img/{name}-s.webp 640w, img/{name}.webp {w}w" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{E(alt)}" {load} decoding="async">')


def kopf(datei: str, titel: str, beschreibung: str) -> str:
    def cur(d):
        return ' aria-current="page"' if d == datei else ""
    navlinks = "".join(f'<a href="{d}"{cur(d)}>{label}</a>' for d, label in SEITEN)
    navlinks += f'<a class="reservieren" href="reservieren.html"{cur("reservieren.html")}>Reservierung</a>'
    mnav = "".join(f'<a href="{d}"{cur(d)}>{label}<span>{ROEMISCH[i]}</span></a>' for i, (d, label) in enumerate(SEITEN))
    ld = {
        "@context": "https://schema.org", "@type": "Restaurant", "name": NAME,
        "address": {"@type": "PostalAddress", "streetAddress": STRASSE, "postalCode": "23683", "addressLocality": "Scharbeutz", "addressCountry": "DE"},
        "telephone": TEL, "email": MAIL, "foundingDate": "1995",
        "openingHours": "Mo,Tu,Th,Fr,Sa,Su 11:30-21:00", "acceptsReservations": "True",
        "menu": "speisekarte.html", "servesCuisine": ["Traditionelle Küche", "Fisch"],
        "sameAs": [INSTAGRAM, FACEBOOK],
    }
    voll = f"{titel} · {NAME} in Scharbeutz" if datei != "index.html" else f"{NAME} · Scharbeutz an der Ostsee"
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(voll)}</title>
<meta name="description" content="{E(beschreibung)}">
<meta name="theme-color" content="#6b1824">
<meta property="og:title" content="{E(voll)}">
<meta property="og:description" content="{E(beschreibung)}">
<meta property="og:type" content="website">
<meta property="og:image" content="img/haus.webp">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/cormorant-garamond-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/eb-garamond-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/gastro.css">
<script>document.documentElement.classList.add('js')</script>
<script type="application/json" id="haus-daten">{json.dumps(HAUS_DATEN, separators=(",", ":"))}</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="sprung" href="#inhalt">Zum Inhalt springen</a>
<div class="infoleiste">
  <div class="wrap">
    <span class="status" data-status data-zustand="zu"><span class="punkt" aria-hidden="true"></span><span class="text">Donnerstag bis Dienstag 11.30 bis 21.00 Uhr</span></span>
    <span><a href="tel:{TEL_LINK}">Tel. {TEL_ANZEIGE}</a> <span class="trenner" aria-hidden="true">&nbsp;·&nbsp;</span> <a class="mail" href="mailto:{MAIL}">{MAIL}</a></span>
  </div>
</div>
<header class="kopf">
  <div class="wrap oben">
    <a class="logo" href="index.html" aria-label="{NAME}, zur Startseite"><small>Restaurant Café</small><span>Diercksen</span><em>Scharbeutz · seit 1995</em></a>
    <button class="menueknopf" type="button" aria-expanded="false" aria-controls="mnav"><span class="striche" aria-hidden="true"></span>Menü</button>
  </div>
  <nav class="hauptnav" aria-label="Hauptmenü"><div class="wrap">{navlinks}</div></nav>
</header>
<div class="mnav" id="mnav" role="dialog" aria-modal="true" aria-label="Menü">
  <div class="mnav-kopf"><a class="logo" href="index.html"><small>Restaurant Café</small><span>Diercksen</span></a>
  <button class="menueknopf zu" type="button" style="display:inline-flex">Schließen</button></div>
  <nav aria-label="Mobiles Menü">{mnav}</nav>
  <a class="knopf" href="reservieren.html">Tisch reservieren</a>
  <a class="knopf hell" href="tel:{TEL_LINK}">Anrufen · {TEL_ANZEIGE}</a>
  <p class="mnav-adresse">{STRASSE}, Scharbeutz · <a href="{ROUTE}" rel="noopener">Route planen</a></p>
</div>
<main id="inhalt">
"""


def krumen(titel: str, klasse: str = "wrap") -> str:
    return (f'<nav class="krumen {klasse}" aria-label="Brotkrumen"><ol><li><a href="index.html">Start</a></li>'
            f'<li aria-current="page">{E(titel)}</li></ol></nav>')


def seitenkopf(vorzeile: str, titel: str, lead: str, extra: str = "", klasse: str = "") -> str:
    return f"""<section class="seitenkopf {klasse}">
  <div class="wrap">
    <p class="vorzeile rv">{E(vorzeile)}</p>
    <h1 class="rv d1">{titel}</h1>
    {ZIER}
    <p class="lead rv d2">{lead}</p>
    {extra}
  </div>
</section>
"""


def weiter(datei: str) -> str:
    ziel, text = WEITER[datei]
    return f"""<div class="wrap"><div class="weiter">
  <a class="textlink" href="tel:{TEL_LINK}">Tel. {TEL_ANZEIGE}</a>
  <a class="naechste" href="{ziel}"><small>Weiter</small><span>{E(text)}</span></a>
</div></div>
"""


def fuss() -> str:
    return f"""</main>
<footer class="fuss">
  <div class="wrap">
    <div class="mitte"><a class="logo" href="index.html"><small>Restaurant Café</small><span>Diercksen</span></a></div>
    {ZIER}
    <div class="spalten">
      <div>
        <h2>Anschrift</h2>
        <p>{STRASSE}<br>{ORT}</p>
        <a href="{ROUTE}" rel="noopener">Route planen</a>
      </div>
      <div>
        <h2>Öffnungszeiten</h2>
        <p>Donnerstag bis Dienstag<br>11.30 bis 21.00 Uhr, durchgehend warme Küche<br>Mittwoch Ruhetag</p>
        <a href="aktuelles.html">Sonderzeiten und Betriebsferien</a>
      </div>
      <div>
        <h2>Reservierung</h2>
        <p><a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p>
        <p style="font-style:italic;font-size:.95rem">Für Anfragen per E-Mail benötigen wir 24 Stunden Vorlauf.</p>
      </div>
    </div>
    <div class="sozial">
      <a href="{INSTAGRAM}" rel="noopener" aria-label="Instagram">{ICON['insta']}</a>
      <a href="{FACEBOOK}" rel="noopener" aria-label="Facebook">{ICON['fb']}</a>
    </div>
    <div class="unten">
      <span>© <span data-jahr>2026</span> {NAME}<span class="umbruch"> · </span>a friend of Förster &amp; Friends</span>
      <nav aria-label="Rechtliches"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></nav>
    </div>
  </div>
</footer>
<nav class="aktionsleiste" aria-label="Schnellzugriff">
  <a href="tel:{TEL_LINK}">{ICON['tel']}<span>Anrufen</span></a>
  <a href="reservieren.html#formular">{ICON['uhr']}<span>Reservieren</span></a>
</nav>
<script src="js/gastro.js" defer></script>
</body>
</html>
"""


def gericht_html(i: str, x: dict, merken=True) -> str:
    veg = '<span class="veg">vegetarisch</span>' if x["veg"] else ""
    info = f'<span class="info">{E(x["info"])}</span>' if x["info"] else ""
    extra = ""
    if x["extra"]:
        extra = '<div class="extra"><ul>' + "".join(f"<li>{E(e)}</li>" for e in x["extra"]) + "</ul></div>"
    knopf = (f'<button class="merken" type="button" aria-pressed="false" aria-label="{E(x["name"])} merken">+</button>'
             if merken else "")
    vattr = " data-veg" if x["veg"] else ""
    return (f'<div class="gericht" id="{i}" data-name="{E(x["name"])}" data-preis="{x["preis"]}"{vattr}>'
            f'<span class="name">{E(x["name"])} {veg}</span><span class="preis">{euro(x["preis"])}</span>{knopf}'
            f'{info}{extra}</div>')


BON = """<button class="bon-knopf" type="button" aria-expanded="false" aria-controls="bon">Merkzettel <span class="zahl">0</span></button>
<section class="bon" id="bon" hidden aria-label="Merkzettel">
  <button class="bon-zu" type="button" data-schliessen aria-label="Merkzettel schließen">×</button>
  <h2 tabindex="-1">Merkzettel</h2>
  <p class="mitte">Restaurant Café Diercksen · Scharbeutz</p>
  <ul></ul>
  <p class="summe"><span>Summe</span><b>0,00 €</b></p>
  <p class="klein">Eine Gedankenstütze für Ihre Bestellung am Tisch. Bestellt wird bei uns im Restaurant. Der Zettel bleibt nur in Ihrem Browser.</p>
  <div class="aktionen"><button type="button" data-drucken>Drucken</button><button type="button" data-leeren>Leeren</button></div>
</section>
"""


# ───────────────────────── Seiten ─────────────────────────
def startseite() -> str:
    s = kopf("index.html", "Start", "Restaurant Café Diercksen an der Strandallee in Scharbeutz: traditionelle, frische Küche seit 1995, "
             "täglich außer Mittwoch von 11.30 bis 21.00 Uhr durchgehend warme Küche. Mittagstisch bis 17 Uhr.")
    empfehlungen = [("Scharbeutzer Fischteller", "gebratener Lachs, Kabeljau und Schollenfilet auf Spaghetti mit Rucolapesto", 2720),
                    ("Kutterscholle „Finkenwerder Art“", "mit gebratenem Speck und Bratkartoffeln", 2450),
                    ("Matjesfilet mit Hausfrauensoße", "Petersilienkartoffeln von Pumps Kartoffelhof", 1450),
                    ("Jägerschnitzel", "Champignons in Rahmsoße, Kroketten", 1790)]
    karte = "".join(f"<li><span>{E(n)}</span><b>{euro(p)}</b><small>{E(i)}</small></li>" for n, i, p in empfehlungen)
    idx = [("speisekarte.html", "Speisekarte", "Vorspeisen, Suppen, Salate, Fisch, Fleisch und Klassiker"),
           ("mittagstisch.html", "Mittagstisch", "Täglich bis 17.00 Uhr"),
           ("kinderkarte.html", "Kinderkarte", "Für unsere kleinen Gäste"),
           ("reservieren.html", "Reservierung", "Telefonisch, per E-Mail mit 24 Stunden Vorlauf")]
    index = "".join(f'<li><a href="{d}"><span class="nr">{ROEMISCH[i]}.</span><span class="titel">{t}<small>{u}</small></span><span class="pfeil" aria-hidden="true">→</span></a></li>'
                    for i, (d, t, u) in enumerate(idx))
    s += f"""
<section class="eingang">
  <div class="wrap">
    <p class="vorzeile rv">Strandallee 130 · Scharbeutz · seit&nbsp;1995</p>
    <h1 class="rv d1">Traditionelles Restaurant,<br><em>frisch und lecker.</em></h1>
    {ZIER}
    <p class="lead rv d2">Erleben Sie in Scharbeutz frische, hausgemachte Spezialitäten in gemütlicher Atmosphäre.</p>
    <div class="knopfzeile rv d3">
      <a class="knopf" href="reservieren.html">Tisch reservieren</a>
      <a class="knopf hell" href="speisekarte.html">Zur Speisekarte</a>
    </div>
    <figure class="gemaelde rv">
      <div class="rahmen">{bild("aquarell", "Aquarell: das Café Diercksen mit rot-weißer Markise, Terrassenstühlen und Baum davor", 703, 525, eager=True, sizes="(max-width: 900px) 100vw, 820px")}</div>
      <figcaption>Das Café Diercksen an der Strandallee, Aquarell von Gabi Dwars</figcaption>
    </figure>
  </div>
</section>

<section class="abschnitt eng" data-bis="2027-02-12">
  <div class="schmal">
    <div class="hinweis rv">
      <p class="vorzeile">Aktuelle Öffnungszeiten</p>
      <h3>Jahreswechsel und Betriebsferien</h3>
      <p>Vom <strong>26.12.2026</strong> bis einschließlich <strong>05.01.2027</strong> haben wir täglich ab 11.30 Uhr geöffnet, auch mittwochs. Vom <strong>06.01.</strong> bis einschließlich <strong>12.02.2027</strong> sind Betriebsferien. Reservierungen nehmen wir weiterhin gern telefonisch oder per E-Mail entgegen.</p>
      <p><a class="textlink" href="aktuelles.html">Alle Termine ansehen</a></p>
    </div>
  </div>
</section>

<section class="abschnitt eng">
  <div class="wrap">
    <div class="tafel rv" data-heute>
      <div>
        <span class="etikett">Heute</span>
        <p class="gross" data-heute-tag>Herzlich willkommen</p>
        <p class="klein status" data-status data-zustand="zu"><span class="punkt" aria-hidden="true"></span><span class="text">Donnerstag bis Dienstag geöffnet</span></p>
      </div>
      <div>
        <span class="etikett">Küche</span>
        <p class="gross" data-heute-zeiten>11.30 bis 21.00 Uhr</p>
        <p class="klein">durchgehend warme Küche</p>
      </div>
      <div data-mittag>
        <span class="etikett">Mittagstisch</span>
        <p class="gross">bis 17.00 Uhr</p>
        <p class="klein" data-mittag-text>täglich ab 11.30 Uhr</p>
        <div class="balken" aria-hidden="true"><i></i></div>
      </div>
    </div>
  </div>
</section>

<section class="abschnitt">
  <div class="wrap zwei">
    <div>
      <p class="vorzeile rv">Willkommen</p>
      <h2 class="rv d1">Willkommen im Restaurant <em>Café Diercksen</em></h2>
      <div class="zier links rv d1" aria-hidden="true"><i></i></div>
      <p class="rv d2">Unser Restaurant bietet Ihnen eine vielfältige Auswahl an traditionellen und frischen Gerichten, die mit viel Liebe und Sorgfalt zubereitet werden.</p>
      <p class="rv d2">Ob zum Mittagessen oder Abendessen: Wir verwöhnen Sie mit kulinarischen Köstlichkeiten und herzlicher Gastfreundschaft.</p>
    </div>
    <div class="karte-klein rv d1">
      <p class="vorzeile mitte" style="margin-bottom:.3rem">Aus unserer Karte</p>
      <h2>Empfehlungen</h2>
      {ZIER}
      <ul>{karte}</ul>
      <p class="mitte" style="margin:1.2rem 0 0"><a class="textlink" href="speisekarte.html">Ganze Speisekarte</a></p>
    </div>
  </div>
</section>

<section class="abschnitt papier">
  <div class="wrap">
    <div class="kopfzeile">
      <p class="vorzeile rv">Unsere Karten</p>
      <h2 class="rv d1">Speisen und Reservierung</h2>
    </div>
    <ol class="index schmal rv">{index}</ol>
  </div>
</section>

<section class="abschnitt">
  <div class="wrap">
    <div class="kopfzeile">
      <p class="vorzeile rv">Impressionen</p>
      <h2 class="rv d1">Gastraum und Terrasse</h2>
    </div>
    <div class="galerie">
      <figure class="rv"><div class="rahmen">{bild("gastraum", "Gastraum mit Holztischen, Hängeleuchten und Bildern von der Ostsee", 1080, 1350, sizes="(max-width: 900px) 50vw, 33vw")}</div><figcaption class="bildtext">Der Gastraum</figcaption></figure>
      <figure class="rv d1"><div class="rahmen">{bild("tisch-hoch", "Gedeckter Tisch mit Weingläsern und Windlicht", 680, 800, sizes="(max-width: 900px) 50vw, 33vw")}</div><figcaption class="bildtext">Gedeckter Tisch</figcaption></figure>
      <figure class="rv d2"><div class="rahmen">{bild("terrasse-oben", "Terrasse des Café Diercksen unter dem Glasdach, von oben gesehen", 1080, 1080, sizes="(max-width: 900px) 100vw, 33vw")}</div><figcaption class="bildtext">Die Terrasse an der Strandallee</figcaption></figure>
    </div>
    <p class="mitte rv" style="margin-top:2.4rem"><a class="knopf hell" href="haus.html">Haus und Anfahrt</a></p>
  </div>
</section>
"""
    s += weiter("index.html") + fuss()
    return s


def speisekarte() -> str:
    s = kopf("speisekarte.html", "Speisekarte", "Die Speisekarte des Restaurant Café Diercksen in Scharbeutz: Vorspeisen, Suppen, Salate, Klassiker, "
             "Nudeln, Fisch und Fleisch.")
    s += krumen("Speisekarte")
    s += seitenkopf("Täglich ab 11.30 Uhr", "Speisekarte", "Traditionelle und frische Gerichte, mit viel Liebe und Sorgfalt zubereitet.", klasse="kompakt")
    s += f"""
<nav class="kapitel" aria-label="Kapitel der Speisekarte"><ol>
  {''.join(f'<li><a href="#{k}">{E(t)}</a></li>' for k, t, _, _ in SPEISEKARTE)}
</ol></nav>
<section class="abschnitt eng">
  <div class="schmal">
    <div class="filter">
      <label class="suche"><span class="sr">Gericht suchen</span><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="m20 20-4-4" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg><input id="suche" type="search" placeholder="Gericht suchen" autocomplete="off"></label>
      <label class="haken"><input id="nur-veg" type="checkbox"> nur vegetarische Gerichte</label>
    </div>
    <p class="filter-hinweis">Mit „+“ merken Sie sich Gerichte für Ihre Bestellung am Tisch. Bestellt wird bei uns im Restaurant.</p>
    <p class="mittag-hinweis" data-nur-mittag hidden><a href="mittagstisch.html">Bis 17.00 Uhr zusätzlich: unsere Mittagskarte →</a></p>
    <p class="treffer" aria-live="polite"></p>
    <p class="leer" data-leer hidden>Kein Gericht gefunden. <button class="textlink" type="button" data-zuruecksetzen>Suche zurücksetzen</button></p>
  </div>
  <div class="schmal" style="margin-top:1.4rem">
    <div class="karte-rahmen" data-karte>
"""
    for key, titel, _, liste in SPEISEKARTE:
        s += f'<section class="gruppe" id="{key}" aria-labelledby="h-{key}"><h2 id="h-{key}">{E(titel)}</h2>{ZIER}'
        s += "".join(gericht_html(f"{key}-{i}", x) for i, x in enumerate(liste, 1))
        if key in ("fisch", "fleisch"):
            s += '<p class="fussnote">Wir empfehlen zu allen Gerichten einen kleinen Beilagensalat oder Gurkensalat, je 3,60 €.</p>'
        s += "</section>"
    s += f"""
    </div>
    <p class="fussnote">Änderungen an unseren Gerichten berechnen wir mit 1,00 € pro Umbestellung. Alle Preise in Euro inklusive Mehrwertsteuer. * <span class="platzhalter">[PLATZHALTER: Bedeutung des Sternchens sowie Allergene und Zusatzstoffe ergänzen]</span></p>
    <p class="mitte" style="margin-top:1.6rem"><a class="textlink" href="pdf/speisekarte-restaurant-cafe-diercksen.pdf" download>Speisekarte als PDF</a></p>
  </div>
</section>
{BON}
"""
    s += weiter("speisekarte.html") + fuss()
    return s


def mittagstisch() -> str:
    s = kopf("mittagstisch.html", "Mittagstisch", "Mittagstisch im Restaurant Café Diercksen, Scharbeutz: bis 17 Uhr Eintopf, Matjes, Ostseedorsch, Backfisch und Schnitzel.")
    s += krumen("Mittagstisch")
    gerichte = "".join(gericht_html(f"mittag-{i}", x, merken=False) for i, x in enumerate(MITTAGSKARTE, 1))
    uhr = f"""<div class="uhr-zeile rv d3" data-mittag>
      {UHR}
      <div><p class="gross" data-mittag-text>Täglich ab 11.30 bis 17.00 Uhr</p><p class="klein status" data-status data-zustand="zu" style="margin:0"><span class="punkt" aria-hidden="true"></span><span class="text">Mittwoch Ruhetag</span></p><div class="balken" aria-hidden="true"><i></i></div></div>
    </div>"""
    s += seitenkopf("Bis 17.00 Uhr", "Mittagstisch",
                    "Täglich außer mittwochs von 11.30 bis 17.00 Uhr. Gern servieren wir Ihnen mittags auch alle Gerichte unserer Speisekarte.", uhr, klasse="kompakt")
    s += f"""
<section class="abschnitt eng">
  <div class="schmal">
    <div class="karte-rahmen">
      <div class="gruppe"><h2>Mittagskarte</h2>{ZIER}{gerichte}</div>
    </div>
    <p class="fussnote">Wir empfehlen zu allen Gerichten einen kleinen Beilagensalat oder Gurkensalat, je 3,60 €. Änderungen an unseren Gerichten berechnen wir mit 1,00 € pro Umbestellung.</p>
    <p class="knopfzeile" style="margin-top:1.8rem"><a class="knopf hell klein" href="pdf/mittagskarte-restaurant-cafe-diercksen.pdf" download>Mittagskarte als PDF</a><a class="knopf klein" href="speisekarte.html">Große Speisekarte</a></p>
  </div>
</section>
<section class="abschnitt papier">
  <div class="schmal"><figure class="rv" style="margin:0"><div class="rahmen">{bild("erbsensuppe", "Erbseneintopf mit Bockwurst und Brot im tiefen Teller", 680, 383)}</div><figcaption class="bildtext">Erbseneintopf mit Bockwurst</figcaption></figure></div>
</section>
"""
    s += weiter("mittagstisch.html") + fuss()
    return s


def kinderkarte() -> str:
    s = kopf("kinderkarte.html", "Kinderkarte", "Kinderkarte im Restaurant Café Diercksen, Scharbeutz: Kinderschnitzel, Fischstäbchen, Nuggets, Kartoffelpuffer.")
    s += krumen("Kinderkarte")
    gerichte = "".join(gericht_html(f"kind-{i}", x, merken=False) for i, x in enumerate(KINDERKARTE, 1))
    s += seitenkopf("Für unsere kleinen Gäste", "Kinderkarte",
                    "Für Kinder halten wir eine eigene Karte mit kleineren Portionen bereit.", klasse="kompakt")
    s += f"""
<section class="abschnitt eng">
  <div class="schmal">
    <div class="karte-rahmen rv">
      <div class="gruppe"><h2>Für Kinder</h2>{ZIER}{gerichte}</div>
    </div>
    <p class="knopfzeile" style="margin-top:1.8rem"><a class="knopf hell klein" href="pdf/kinderkarte.pdf" download>Kinderkarte als PDF</a></p>
  </div>
</section>
<section class="abschnitt papier">
  <div class="schmal mitte">
    <p class="vorzeile rv">Mit der Familie</p>
    <h2 class="rv d1">Kinderstuhl gewünscht?</h2>
    <p class="rv d2">Geben Sie es bei der Reservierung einfach mit an.</p>
    <p class="rv d3"><a class="knopf" href="reservieren.html#formular">Tisch reservieren</a></p>
  </div>
</section>
"""
    s += weiter("kinderkarte.html") + fuss()
    return s


def aktuelles() -> str:
    s = kopf("aktuelles.html", "Öffnungszeiten", "Öffnungszeiten, Sonderöffnung zum Jahreswechsel und Betriebsferien des Restaurant Café Diercksen in Scharbeutz.")
    s += krumen("Öffnungszeiten")
    vor = "".join(f"<li>{E(x)}</li>" for x in SILVESTER["vor"])
    haupt = "".join(f"<li>{E(x)}</li>" for x in SILVESTER["haupt"])
    s += seitenkopf("Aktuelles", "Öffnungszeiten",
                    "Donnerstag bis Dienstag von 11.30 bis 21.00 Uhr, durchgehend warme Küche. Mittwoch ist Ruhetag.",
                    '<p class="rv d3 status" data-status data-zustand="zu" style="margin-top:1.2rem;font-size:1.15rem"><span class="punkt" aria-hidden="true"></span><span class="text">Donnerstag bis Dienstag 11.30 bis 21.00 Uhr</span></p>')
    s += f"""
<section class="abschnitt eng">
  <div class="schmal">
    <div class="hinweis rv">
      <h3>Die nächsten Termine</h3>
      <ul class="termine">
        <li data-bis="2027-01-05"><b>26.12.2026 bis 05.01.2027</b><span>täglich ab 11.30 Uhr geöffnet, auch mittwochs</span></li>
        <li data-bis="2027-02-12"><b>06.01. bis 12.02.2027</b><span>Betriebsferien</span></li>
        <li data-bis="2027-03-31"><b>ab 13.02.2027</b><span>wieder Donnerstag bis Dienstag, 11.30 bis 21.00 Uhr</span></li>
      </ul>
      <p class="leise kursiv">Reservierungen nehmen wir auch während der Betriebsferien gern per E-Mail entgegen: <a href="mailto:{MAIL}">{MAIL}</a></p>
    </div>
  </div>
</section>
<section class="abschnitt eng">
  <div class="wrap">
    <details class="kalender-box" data-kalender-box open>
      <summary>Kalender ansehen</summary>
      <div class="kalender" data-kalender data-monate="3">
        <noscript><p>Der Kalender benötigt JavaScript. Die Termine stehen oben.</p></noscript>
      </div>
      <div class="legende" aria-label="Legende">
        <span><i class="l-offen"></i>geöffnet</span><span><i class="l-sonder"></i>Sonderöffnung</span>
        <span><i class="l-ruhe"></i>Ruhetag</span><span><i class="l-ferien"></i>Betriebsferien</span>
      </div>
    </details>
  </div>
</section>
<section class="abschnitt papier" data-bis="2026-12-31">
  <div class="schmal">
    <div class="kopfzeile">
      <p class="vorzeile rv">Feiern Sie mit uns</p>
      <h2 class="rv d1">Silvester 2026</h2>
      <p class="rv d2"><span class="ausgebucht">Ausgebucht</span></p>
      <p class="rv d2">Unsere Silvesterfeier ist vollständig ausgebucht. Herzlichen Dank für Ihre zahlreichen Reservierungen.</p>
    </div>
    <details class="menue-details rv"><summary>Silvestermenü ansehen</summary>
    <div class="karte-rahmen menue-karte">
      <h2>Silvestermenü</h2>
      {ZIER}
      <h3>Vorspeisen</h3><ul>{vor}</ul>
      <h3>Hauptgänge</h3><ul>{haupt}</ul>
      <h3>Dessert</h3><ul><li>{E(SILVESTER['dessert'])}</li></ul>
      <p class="preis">{SILVESTER['preis']}</p>
      <p class="leise kursiv" style="margin:0">Kinder essen nach der Kinderkarte. Veranstaltungsende 22.00 Uhr.</p>
    </div></details>
  </div>
</section>
"""
    s += weiter("aktuelles.html") + fuss()
    return s


def haus() -> str:
    s = kopf("haus.html", "Unser Haus", "Das Restaurant Café Diercksen an der Strandallee 130 in Scharbeutz: Gastraum, Terrasse, Anfahrt.")
    s += krumen("Unser Haus")
    s += seitenkopf("Strandallee 130", "Haus und Anfahrt",
                    "Seit 1995 an der Strandallee in Scharbeutz, nur wenige Schritte vom Ostseestrand.",
                    f'<p class="knopfzeile rv d3" style="margin-top:1.6rem"><a class="knopf" href="{ROUTE}" rel="noopener">Route planen</a><a class="knopf hell" href="#anfahrt">Zur Anfahrt</a></p>', klasse="kompakt")
    s += f"""
<section class="abschnitt eng">
  <div class="wrap"><figure class="rv" style="margin:0"><div class="rahmen">{bild("haus", "Außenansicht: Restaurant Café Diercksen mit Terrasse und Hecke an der Strandallee", 1200, 675, eager=True, sizes="100vw")}</div><figcaption class="bildtext">Das Restaurant an der Strandallee</figcaption></figure></div>
</section>
<section class="abschnitt">
  <div class="wrap zwei">
    <div class="rahmen rv hochkant">{bild("gastraum", "Gastraum mit Holztischen und maritimen Bildern an der Wand", 1080, 1350)}</div>
    <div>
      <p class="vorzeile rv">Der Gastraum</p>
      <h2 class="rv d1">Gemütliche <em>Atmosphäre</em></h2>
      <div class="zier links rv d1" aria-hidden="true"><i></i></div>
      <p class="rv d2">Bei uns sitzen Sie gemütlich, ob zu zweit, mit der Familie oder in größerer Runde.</p>
      <p class="rv d2">Unsere Kartoffeln beziehen wir von Pumps Kartoffelhof in Gleschendorf.</p>
      <p class="rv d3"><span class="platzhalter">[PLATZHALTER: Anzahl der Plätze innen und auf der Terrasse, Barrierefreiheit, Hunde]</span></p>
    </div>
  </div>
</section>
<section class="abschnitt papier">
  <div class="wrap zwei">
    <div>
      <p class="vorzeile rv">Die Terrasse</p>
      <h2 class="rv d1">An der <em>Strandallee</em></h2>
      <div class="zier links rv d1" aria-hidden="true"><i></i></div>
      <p class="rv d2">Vor dem Haus liegt unsere Terrasse. Unter dem Glasdach sitzen Sie auch bei wechselhaftem Ostseewetter geschützt.</p>
    </div>
    <div class="rahmen rv d1">{bild("terrasse", "Terrasse mit Holzbänken und Pflanzkübeln vor der Glasfront", 1080, 810)}</div>
  </div>
</section>
<section class="abschnitt" id="anfahrt">
  <div class="wrap zwei">
    <div>
      <p class="vorzeile rv">Anfahrt</p>
      <h2 class="rv d1">So finden Sie uns</h2>
      <ul class="kontaktliste rv d2">
        <li>{ICON['ort']}<span>{NAME}<br>{STRASSE}, {ORT}<br><a href="{ROUTE}" rel="noopener">Route planen</a></span></li>
        <li>{ICON['uhr']}<span>Donnerstag bis Dienstag 11.30 bis 21.00 Uhr<br>Mittwoch Ruhetag</span></li>
        <li>{ICON['tel']}<a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a></li>
        <li>{ICON['mail']}<a href="mailto:{MAIL}">{MAIL}</a></li>
      </ul>
      <p class="rv d3"><span class="platzhalter">[PLATZHALTER: Parkmöglichkeiten, nächste Bushaltestelle]</span></p>
    </div>
    <div class="rv d1" data-karte-box style="aspect-ratio:4/3;border:3px double var(--messing);background:var(--weiss);display:grid;place-items:center;text-align:center;padding:1.5rem">
      <div>
        <p style="font:500 2rem var(--anzeige);margin-bottom:.4rem">Strandallee 130</p>
        <p class="leise kursiv" style="max-width:34ch;margin-inline:auto">Die Karte wird von Google Maps geladen. Erst mit Ihrem Klick werden Daten an Google übertragen.</p>
        <p class="knopfzeile"><button class="knopf" type="button" data-karte-laden="{KARTE_EMBED}">Karte laden</button><a class="knopf hell" href="{ROUTE}" rel="noopener">Route planen</a></p>
      </div>
    </div>
  </div>
</section>
"""
    s += weiter("haus.html") + fuss()
    return s


def reservieren() -> str:
    s = kopf("reservieren.html", "Reservierung", "Tisch im Restaurant Café Diercksen in Scharbeutz reservieren: telefonisch unter 04503 75839 oder per E-Mail mit 24 Stunden Vorlauf.")
    s += krumen("Reservierung")
    s += seitenkopf("Tisch reservieren", "Reservierung",
                    "Reservierungen nehmen wir gern telefonisch oder per E-Mail entgegen. Für Anfragen per E-Mail benötigen wir 24 Stunden Vorlauf.",
                    f'<p class="knopfzeile rv d3" style="margin-top:1.6rem"><a class="knopf" href="tel:{TEL_LINK}">{ICON["tel"]} {TEL_ANZEIGE}</a><a class="knopf hell" href="#formular">Online anfragen</a></p>', klasse="kompakt")
    s += f"""
<section class="abschnitt eng">
  <div class="wrap zwei" style="align-items:start">
    <div>
      <ul class="kontaktliste rv">
        <li class="nur-gross">{ICON['tel']}<span><a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a><br><small>während der Öffnungszeiten</small></span></li>
        <li>{ICON['mail']}<span><a href="mailto:{MAIL}">{MAIL}</a><br><small>mit 24 Stunden Vorlauf</small></span></li>
        <li>{ICON['uhr']}<span>Donnerstag bis Dienstag 11.30 bis 21.00 Uhr<br><small>Mittwoch Ruhetag</small></span></li>
      </ul>
      <p class="leise kursiv rv" style="margin-top:1.4rem">Mit diesem Formular schreiben Sie uns bequem eine E-Mail. Verbindlich ist Ihre Reservierung mit unserer Bestätigung.</p>
    </div>
    <div id="formular">
    <form class="formular rv d1" data-reservierung data-mail="{MAIL}" action="mailto:{MAIL}" method="post" enctype="text/plain">
      <div class="reihe">
        <div class="feld"><label for="datum">Datum *</label><input id="datum" name="datum" type="date" required></div>
        <div class="feld"><label for="uhrzeit">Uhrzeit *</label><select id="uhrzeit" name="uhrzeit" required><option value="">Bitte wählen</option></select></div>
      </div>
      <div class="feld">
        <span class="label" id="pers-label">Personen</span>
        <div class="personen" role="group" aria-labelledby="pers-label">
          <button type="button" data-pers="-1" aria-label="Eine Person weniger">−</button>
          <output name="personen-anzeige" aria-live="polite">2</output>
          <button type="button" data-pers="1" aria-label="Eine Person mehr">+</button>
          <input type="hidden" name="personen" value="2">
        </div>
      </div>
      <div class="meldung" role="status" aria-live="polite"></div>
      <div class="reihe">
        <div class="feld"><label for="name">Name *</label><input id="name" name="name" autocomplete="name" autocapitalize="words" enterkeyhint="next" required></div>
        <div class="feld"><label for="telefon">Telefon *</label><input id="telefon" name="telefon" type="tel" autocomplete="tel" inputmode="tel" enterkeyhint="next" required><span class="hilfe">für Rückfragen</span></div>
      </div>
      <div class="feld"><label for="anlass">Anlass</label><select id="anlass" name="anlass"><option value="">ohne Angabe</option><option>Geburtstag</option><option>Jubiläum</option><option>Familienfeier</option><option>Geschäftsessen</option></select></div>
      <label class="haken" style="margin-bottom:1.1rem"><input name="kinder" type="checkbox"> mit Kindern, Kinderstuhl erwünscht</label>
      <div class="feld"><label for="nachricht">Nachricht</label><textarea id="nachricht" name="nachricht" placeholder="Terrasse oder Gastraum, Unverträglichkeiten, Wünsche"></textarea></div>
      <p class="pflicht">* Pflichtangabe</p>
      <button class="knopf" type="submit" style="width:100%">E-Mail-Anfrage erstellen</button>
    </form>
    <div class="bestaetigung" data-zettel hidden tabindex="-1">
      <p>Vielen Dank. Ihre Anfrage für <strong data-zettel-text></strong> liegt in Ihrem E-Mail-Programm bereit. Bitte senden Sie die E-Mail noch ab.</p>
      <p style="margin:0" class="leise kursiv">Hat sich kein E-Mail-Programm geöffnet? Rufen Sie uns an unter <a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a> oder schreiben Sie an <a href="mailto:{MAIL}">{MAIL}</a>.</p>
    </div>
    </div>
  </div>
</section>
"""
    s += weiter("reservieren.html") + fuss()
    return s


def impressum() -> str:
    s = kopf("impressum.html", "Impressum", f"Impressum {NAME}, Scharbeutz.")
    s += krumen("Impressum", "schmal links")
    s += f"""
<section class="abschnitt eng"><div class="schmal recht">
<h1>Impressum</h1>
<p><strong>{NAME}</strong><br>Christian Diercksen<br>{STRASSE}<br>{ORT}</p>
<h2>Kontakt</h2>
<p>Telefon: <a href="tel:{TEL_LINK}">{TEL}</a><br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2>Umsatzsteuer</h2>
<p>Umsatzsteuer-Identifikationsnummer gemäß § 27 a Umsatzsteuergesetz: <span class="platzhalter">[PLATZHALTER: bitte prüfen. Auf der bisherigen Website steht „DE25/025/02122“, das sieht nach einer Steuernummer aus. Eine USt-IdNr. hat das Format DE + 9 Ziffern.]</span></p>
<h2>Redaktionell verantwortlich</h2>
<p>Christian Diercksen<br>{STRASSE}<br>{ORT}</p>
<h2>Verbraucherstreitbeilegung</h2>
<p>Wir sind nicht bereit oder verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
<h2>Bildnachweis</h2>
<p>Fotos: {NAME} (bisherige Website und Instagram-Auftritt). Aquarell des Hauses: Gabi Dwars <span class="platzhalter">[PLATZHALTER: Nutzungsrecht bestätigen]</span>.</p>
</div></section>
"""
    s += fuss()
    return s


def datenschutz() -> str:
    s = kopf("datenschutz.html", "Datenschutz", f"Datenschutzerklärung {NAME}, Scharbeutz.")
    s += krumen("Datenschutz", "schmal links")
    s += f"""
<section class="abschnitt eng"><div class="schmal recht">
<h1>Datenschutz&shy;erklärung</h1>
<p class="platzhalter">[PLATZHALTER: Vor dem Livegang juristisch prüfen lassen, zum Beispiel mit dem bisherigen eRecht24-Generator, und den Hoster eintragen.]</p>
<h2>Verantwortlicher</h2>
<p>Christian Diercksen, {NAME}, {STRASSE}, {ORT}. Telefon {TEL}, E-Mail <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Kurz gesagt</h2>
<p>Diese Website setzt keine Cookies, nutzt kein Tracking und keine Analysewerkzeuge. Schriften und Bilder liegen auf unserem eigenen Webspace, es werden beim Aufruf keine Daten an Dritte übertragen. Deshalb gibt es auch kein Cookie-Banner.</p>
<h2>Hosting und Server-Logfiles</h2>
<p>Die Website wird bei <span class="platzhalter">[PLATZHALTER: Hoster, Anschrift]</span> betrieben. Beim Aufruf speichert der Server technisch notwendige Angaben (IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Browser) in Logfiles. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO, unser berechtigtes Interesse an einem sicheren Betrieb. Die Logfiles werden nach <span class="platzhalter">[PLATZHALTER: Tage]</span> Tagen gelöscht.</p>
<h2>Reservierungsanfragen per E-Mail und Telefon</h2>
<p>Das Reservierungsformular sendet selbst nichts. Es bereitet eine E-Mail vor, die Sie mit Ihrem eigenen E-Mail-Programm an uns schicken. Ihre Angaben (Name, Telefon, Datum, Personenzahl, Nachricht) nutzen wir nur, um Ihre Reservierung zu bearbeiten (Art. 6 Abs. 1 lit. b DSGVO), und löschen sie, wenn sie dafür nicht mehr gebraucht werden.</p>
<h2>Merkzettel auf der Speisekarte</h2>
<p>Wenn Sie Gerichte auf den Merkzettel setzen, speichert Ihr Browser diese Auswahl lokal (Local Storage). Die Daten verlassen Ihr Gerät nicht und Sie können sie mit „Leeren“ jederzeit löschen.</p>
<h2>Google Maps (nur nach Klick)</h2>
<p>Auf der Seite „Unser Haus“ können Sie eine Karte von Google Maps laden. Erst wenn Sie auf „Karte laden“ klicken, wird eine Verbindung zu Google (Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland) aufgebaut und Ihre IP-Adresse übertragen. Rechtsgrundlage ist Ihre Einwilligung durch den Klick (Art. 6 Abs. 1 lit. a DSGVO).</p>
<h2>Links zu Instagram und Facebook</h2>
<p>Wir verlinken auf unsere Profile bei Instagram und Facebook. Es handelt sich um einfache Links, beim Aufruf unserer Website werden keine Daten an Meta übertragen.</p>
<h2>Ihre Rechte</h2>
<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch sowie das Recht, sich bei einer Datenschutz-Aufsichtsbehörde zu beschweren, etwa beim Unabhängigen Landeszentrum für Datenschutz Schleswig-Holstein.</p>
</div></section>
"""
    s += fuss()
    return s


def zusammenhalten(html_text: str) -> str:
    """Geschützte Leerzeichen im sichtbaren Text (nicht in Tags, Skripten): 21.00 Uhr, 8,90 €, 160 g …"""
    teile = re.split(r"(<script.*?</script>|<[^>]+>)", html_text, flags=re.S)
    for i, t in enumerate(teile):
        if i % 2 == 1 or not t.strip():
            continue
        t = re.sub(r"(\d) (Uhr|€|g\b|Stunden|Std\.|Min\.|Stück|Personen)", "\\1\u00a0\\2", t)
        t = re.sub(r"\b(Mittwoch|seit|bis) (Ruhetag|1995|einschließlich)", "\\1\u00a0\\2", t)
        t = t.replace("E-Mail", "E\u2011Mail")
        teile[i] = t
    return "".join(teile)


def main() -> None:
    if OUT.exists():  # sauber neu bauen, alte Schriften und Stile entfernen
        for sub in ("css", "js", "fonts"):
            shutil.rmtree(OUT / sub, ignore_errors=True)
    for sub in ("css", "js", "fonts"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy(KIT / "css/gastro.css", OUT / "css/gastro.css")
    shutil.copy(KIT / "js/gastro.js", OUT / "js/gastro.js")
    for f in (KIT / "fonts-klassisch").iterdir():
        shutil.copy(f, OUT / "fonts" / f.name)
    shutil.copy(SRC / "favicon-32x32.png", OUT / "favicon-32x32.png")
    shutil.copy(SRC / "apple-icon-180x180.png", OUT / "apple-touch-icon.png")
    seiten = {
        "index.html": startseite(), "speisekarte.html": speisekarte(), "mittagstisch.html": mittagstisch(),
        "kinderkarte.html": kinderkarte(), "aktuelles.html": aktuelles(), "haus.html": haus(),
        "reservieren.html": reservieren(), "impressum.html": impressum(), "datenschutz.html": datenschutz(),
    }
    for name, inhalt in list(seiten.items()):
        inhalt = zusammenhalten(inhalt)
        seiten[name] = inhalt
        assert " – " not in inhalt and " — " not in inhalt, f"Gedankenstrich in {name}"
        (OUT / name).write_text(inhalt, encoding="utf-8")
    print("geschrieben:", ", ".join(seiten))


if __name__ == "__main__":
    main()
