"""Generator: Restaurant Café Diercksen, Scharbeutz (Baukasten „gastro“).

Quellen: bestehende Website restaurant-cafe-diercksen.de (über die Asset-Bridge gespiegelt,
.preview-cache/diercksen) und das öffentliche Instagram-Profil restaurant_cafe_diercksen.
Nur belegte Angaben; Offenes steht als [PLATZHALTER] im Text und in UEBERGABE.md.

Aufruf:  python3 baukaesten/gastro/generatoren/bilder_diercksen.py   (einmal, Bilder)
         python3 baukaesten/gastro/generatoren/build_diercksen.py
"""
from __future__ import annotations

import html
import json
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

# ───────────────────────── Bausteine ─────────────────────────
SEITEN = [  # (datei, menüname, titel)
    ("index.html", "Start", "Start"),
    ("speisekarte.html", "Speisekarte", "Speisekarte"),
    ("mittagstisch.html", "Mittagstisch", "Mittagstisch"),
    ("kinderkarte.html", "Kinderkarte", "Kinderkarte"),
    ("aktuelles.html", "Aktuelles", "Öffnungszeiten und Aktuelles"),
    ("haus.html", "Unser Haus", "Unser Haus"),
]
WEITER = {
    "index.html": ("speisekarte.html", "Zur Speisekarte"),
    "speisekarte.html": ("mittagstisch.html", "Mittagstisch bis 17 Uhr"),
    "mittagstisch.html": ("kinderkarte.html", "Kinderkarte"),
    "kinderkarte.html": ("aktuelles.html", "Öffnungszeiten und Aktuelles"),
    "aktuelles.html": ("haus.html", "Unser Haus"),
    "haus.html": ("reservieren.html", "Tisch anfragen"),
    "reservieren.html": ("index.html", "Zurück zum Start"),
}

ICON = {
    "tel": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" fill="currentColor"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18v14H3z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m3 6 9 7 9-7" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "ort": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 22s7-6.4 7-12a7 7 0 1 0-14 0c0 5.6 7 12 7 12z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="10" r="2.6" fill="currentColor"/></svg>',
    "uhr": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "pfeil": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "pdf": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h9l5 5v15H6z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M9 14h6M9 17h6M12 8v4m-2-2 2 2 2-2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "blatt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19C5 9 11 4 20 4c0 9-5 15-15 15zm0 0 8-8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    "insta": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor"/></svg>',
    "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8.5c0-.3.2-.5.5-.5z" fill="currentColor"/></svg>',
}
MOEWE = '<svg viewBox="0 0 60 24" aria-hidden="true"><path d="M2 14C10 4 20 4 30 14 40 4 50 4 58 14" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>'
KRABBE = ('<svg viewBox="0 0 64 44" aria-hidden="true"><g fill="#d9553f"><ellipse cx="32" cy="26" rx="17" ry="11"/>'
          '<path d="M8 10c-4 2-5 8-1 10l6-3c-3-1-4-4-2-6zM56 10c4 2 5 8 1 10l-6-3c3-1 4-4 2-6z"/></g>'
          '<g stroke="#d9553f" stroke-width="2.5" stroke-linecap="round"><path d="M17 24 9 19M47 24l8-5M18 31l-7 6M46 31l7 6M22 35l-4 7M42 35l4 7M26 17l-2-7M38 17l2-7"/></g>'
          '<circle cx="24" cy="9" r="3.4" fill="#fff"/><circle cx="40" cy="9" r="3.4" fill="#fff"/><circle cx="24.5" cy="9.4" r="1.8" fill="#2b2421"/><circle cx="40.5" cy="9.4" r="1.8" fill="#2b2421"/>'
          '<path d="M27 28q5 4 10 0" fill="none" stroke="#2b2421" stroke-width="2" stroke-linecap="round"/></svg>')
BURG = ('<svg viewBox="0 0 90 80" aria-hidden="true"><path d="M46 6v22" stroke="#5b504a" stroke-width="2"/>'
        '<path class="fahne" d="M46 6h20l-6 6 6 6H46z" fill="#7b1e2b"/>'
        '<path d="M10 80V44h8v-6h8v6h10V28h8v-6h8v6h8v16h10v-6h8v6h8v36z" fill="#d6bd8f"/>'
        '<path d="M38 80V62a7 7 0 0 1 14 0v18z" fill="#b99b68"/></svg>')
UHR = ('<svg class="uhr" data-uhr viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="56" fill="#fff" stroke="#2b2421" stroke-width="4"/>'
       + "".join(f'<line x1="60" y1="10" x2="60" y2="{18 if i % 3 == 0 else 15}" stroke="#2b2421" stroke-width="{3 if i % 3 == 0 else 1.6}" transform="rotate({i * 30} 60 60)"/>' for i in range(12))
       + '<path d="M60 60 L60 4 A56 56 0 0 1 108 88 Z" fill="#7b1e2b" opacity=".08"/>'
       '<line class="zeiger h" x1="60" y1="60" x2="60" y2="32" stroke="#2b2421" stroke-width="5" stroke-linecap="round"/>'
       '<line class="zeiger m" x1="60" y1="60" x2="60" y2="18" stroke="#7b1e2b" stroke-width="3" stroke-linecap="round"/>'
       '<circle cx="60" cy="60" r="4.5" fill="#2b2421"/></svg>')


def euro(cent: int) -> str:
    return f"{cent / 100:.2f}".replace(".", ",") + " €"


def bild(name, alt, w, h, cls="", eager=False, sizes="(max-width: 960px) 100vw, 50vw"):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="img/{name}.webp" srcset="img/{name}-s.webp 640w, img/{name}.webp {w}w" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{E(alt)}" {load} decoding="async">')


def kopf(datei: str, titel: str, beschreibung: str) -> str:
    navlinks = []
    for d, label, _ in SEITEN:
        cur = ' aria-current="page"' if d == datei else ""
        navlinks.append(f'<a href="{d}"{cur}>{label}</a>')
    res_cur = ' aria-current="page"' if datei == "reservieren.html" else ""
    mnav = "".join(
        f'<a href="{d}"{" aria-current=\"page\"" if d == datei else ""}>{label}<span>{i:02d}</span></a>'
        for i, (d, label, _) in enumerate(SEITEN, 1))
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
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(voll)}</title>
<meta name="description" content="{E(beschreibung)}">
<meta name="theme-color" content="#7b1e2b">
<meta property="og:title" content="{E(voll)}">
<meta property="og:description" content="{E(beschreibung)}">
<meta property="og:type" content="website">
<meta property="og:image" content="img/haus.webp">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/fraunces-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/gastro.css">
<script>document.documentElement.classList.add('js')</script>
<script type="application/json" id="haus-daten">{json.dumps(HAUS_DATEN, separators=(",", ":"))}</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="sprung" href="#inhalt">Zum Inhalt springen</a>
<div class="infoleiste">
  <div class="wrap">
    <span class="status" data-status data-zustand="zu"><span class="punkt" aria-hidden="true"></span><span class="text">Do. bis Di. 11.30 bis 21.00 Uhr, Mittwoch Ruhetag</span></span>
    <span><a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a> <span class="trenner" aria-hidden="true">·</span> <a class="mail" href="mailto:{MAIL}">{MAIL}</a></span>
  </div>
</div>
<header class="kopf">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="{NAME}, zur Startseite"><small>Restaurant Café</small><span>Diercksen</span></a>
    <nav class="hauptnav" aria-label="Hauptmenü">
      {''.join(navlinks)}
      <a class="knopf klein" href="reservieren.html"{res_cur}>Tisch anfragen</a>
    </nav>
    <button class="menueknopf" type="button" aria-expanded="false" aria-controls="mnav"><span class="striche" aria-hidden="true"></span>Menü</button>
  </div>
</header>
<div class="markise" aria-hidden="true"></div>
<div class="mnav" id="mnav" role="dialog" aria-modal="true" aria-label="Menü">
  <button class="menueknopf zu" type="button" style="display:inline-flex">Schließen</button>
  <nav aria-label="Mobiles Menü">{mnav}</nav>
  <a class="knopf" href="reservieren.html">Tisch anfragen</a>
  <p style="margin-top:1.25rem"><a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a></p>
</div>
<main id="inhalt">
"""


def krumen(titel: str) -> str:
    return (f'<nav class="krumen wrap" aria-label="Brotkrumen"><ol><li><a href="index.html">Start</a></li>'
            f'<li aria-current="page">{E(titel)}</li></ol></nav>')


def weiter(datei: str) -> str:
    ziel, text = WEITER[datei]
    return f"""<div class="wrap"><div class="weiter">
  <a class="knopf hell" href="tel:{TEL_LINK}">{ICON['tel']} {TEL_ANZEIGE}</a>
  <a class="naechste" href="{ziel}"><small>Weiter</small><span>{E(text)}</span></a>
</div></div>
"""


def fuss() -> str:
    return f"""</main>
<div class="wellen" aria-hidden="true"><i></i><i></i><i></i></div>
<footer class="fuss">
  <div class="wrap">
    <div class="spalten">
      <div>
        <a class="logo" href="index.html"><small>Restaurant Café</small><span>Diercksen</span></a>
        <p style="margin-top:1rem">Traditionelles Restaurant an der Strandallee in Scharbeutz. Frisch und lecker seit 1995.</p>
        <div class="sozial">
          <a href="{INSTAGRAM}" rel="noopener" aria-label="Instagram">{ICON['insta']}</a>
          <a href="{FACEBOOK}" rel="noopener" aria-label="Facebook">{ICON['fb']}</a>
        </div>
      </div>
      <div>
        <h2>Adresse</h2>
        <p>{NAME}<br>{STRASSE}<br>{ORT}</p>
        <a href="{ROUTE}" rel="noopener">Route planen</a>
      </div>
      <div>
        <h2>Öffnungszeiten</h2>
        <p>Donnerstag bis Dienstag<br>11.30 bis 21.00 Uhr<br>durchgehend warme Küche<br>Mittwoch Ruhetag</p>
        <a href="aktuelles.html">Sonderzeiten und Ferien</a>
      </div>
      <div>
        <h2>Reservierung</h2>
        <p><a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p>
        <p style="font-size:.88rem">Für Anfragen per E-Mail brauchen wir 24 Stunden Vorlauf.</p>
      </div>
    </div>
    <div class="unten">
      <span>© <span data-jahr>2026</span> {NAME} · a friend of Förster &amp; Friends</span>
      <nav aria-label="Rechtliches"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></nav>
    </div>
  </div>
</footer>
<script src="js/gastro.js" defer></script>
</body>
</html>
"""


def gericht_html(i: str, x: dict, merken=True) -> str:
    veg = f'<span class="veg">{ICON["blatt"]}vegetarisch</span>' if x["veg"] else ""
    info = f'<span class="info">{E(x["info"])}</span>' if x["info"] else ""
    extra = ""
    if x["extra"]:
        extra = '<div class="extra"><ul>' + "".join(f"<li>{E(e)}</li>" for e in x["extra"]) + "</ul></div>"
    knopf = (f'<button class="merken" type="button" aria-pressed="false" aria-label="{E(x["name"])} auf den Merkzettel">+</button>'
             if merken else "")
    vattr = " data-veg" if x["veg"] else ""
    return (f'<div class="gericht" id="{i}" data-name="{E(x["name"])}" data-preis="{x["preis"]}"{vattr}>'
            f'<span class="name">{E(x["name"])} {veg}</span><span class="preis">{euro(x["preis"])}</span>{knopf}'
            f'{info}{extra}</div>')


BON = """<button class="bon-knopf" type="button" aria-expanded="false" aria-controls="bon">Merkzettel <span class="zahl">0</span></button>
<section class="bon" id="bon" hidden aria-label="Merkzettel">
  <h2>MERKZETTEL</h2>
  <p class="mitte">Restaurant Café Diercksen<br>Strandallee 130 · Scharbeutz</p>
  <ul></ul>
  <p class="summe"><span>Summe</span><b>0,00 €</b></p>
  <p class="klein">Nur eine Gedankenstütze für Ihre Bestellung am Tisch. Bestellt wird bei uns im Restaurant. Der Zettel bleibt nur in Ihrem Browser.</p>
  <div class="aktionen"><button type="button" data-drucken>Drucken</button><button type="button" data-leeren>Leeren</button><button type="button" data-schliessen>Schließen</button></div>
</section>
"""


# ───────────────────────── Seiten ─────────────────────────
def startseite() -> str:
    s = kopf("index.html", "Start", "Restaurant Café Diercksen an der Strandallee in Scharbeutz: traditionelle, frische Küche seit 1995, "
             "täglich außer Mittwoch von 11.30 bis 21.00 Uhr durchgehend warme Küche. Mittagstisch bis 17 Uhr.")
    empfehlungen = [("Scharbeutzer Fischteller", "Lachs, Kabeljau und Scholle auf Pesto-Spaghetti", 2720),
                    ("Kutterscholle „Finkenwerder Art“", "mit gebratenem Speck und Bratkartoffeln", 2450),
                    ("Matjesfilet mit Hausfrauensoße", "Petersilienkartoffeln von Pumps Kartoffelhof", 1450),
                    ("Drei Reibekuchen", "mit Apfelmus", 760)]
    tafel = "".join(f"<li><span>{E(n)}<small>{E(i)}</small></span><b>{euro(p)}</b></li>" for n, i, p in empfehlungen)
    s += f"""
<section class="hero">
  <span class="moewe" aria-hidden="true">{MOEWE}</span><span class="moewe zwei" aria-hidden="true">{MOEWE}</span>
  <span class="seit" aria-hidden="true">1995</span>
  <div class="wrap">
    <div>
      <p class="vorzeile rv">Scharbeutz · Strandallee 130</p>
      <h1 class="rv d1">Frisch und lecker an der <em>Ostsee</em>, seit 1995.</h1>
      <p class="lead rv d2">Traditionelles Restaurant mit hausgemachten Spezialitäten, gemütlicher Stube und Terrasse an der Strandallee. Täglich außer Mittwoch ab 11.30 Uhr, warme Küche durchgehend bis 21 Uhr.</p>
      <div class="aktionen rv d3">
        <a class="knopf" href="reservieren.html">Tisch anfragen</a>
        <a class="knopf hell" href="speisekarte.html">Speisekarte ansehen</a>
      </div>
    </div>
    <figure class="bild-aquarell rv d2">
      <span class="klebe" aria-hidden="true"></span>
      <div class="papier">
        {bild("aquarell", "Aquarell: das Café Diercksen mit rot-weißer Markise, Terrassenstühlen und Baum davor", 703, 525, eager=True)}
        <figcaption>unser Haus, gemalt von Gabi Dwars</figcaption>
      </div>
      <div class="sticker" aria-hidden="true"><span><b data-seit="1995">31</b>Jahre frisch und lecker</span></div>
    </figure>
  </div>
</section>

<div class="wrap">
  <div class="heute rv" data-heute>
    <div>
      <span class="etikett">Heute</span>
      <p class="gross" data-heute-tag>Willkommen</p>
      <p class="klein status" data-status data-zustand="zu"><span class="punkt" aria-hidden="true"></span><span class="text">Do. bis Di. 11.30 bis 21.00 Uhr</span></p>
    </div>
    <div>
      <span class="etikett">Küche</span>
      <p class="gross" data-heute-zeiten>11.30 bis 21.00 Uhr</p>
      <p class="klein">durchgehend warme Küche, Mittwoch Ruhetag</p>
    </div>
    <div data-mittag>
      <span class="etikett">Mittagstisch</span>
      <p class="gross">bis 17.00 Uhr</p>
      <p class="klein" data-mittag-text>Kleine Gerichte zum kleinen Preis</p>
      <div class="balken" aria-hidden="true"><i></i></div>
    </div>
  </div>
</div>

<section class="abschnitt">
  <div class="wrap">
    <div class="hinweis rv" data-bis="2027-02-12">
      <p class="vorzeile">Aktuell</p>
      <h3>Öffnungszeiten über den Jahreswechsel und Betriebsferien</h3>
      <p>Vom <mark>26.12.2026 bis einschließlich 05.01.2027</mark> haben wir täglich ab 11.30 Uhr für Sie geöffnet. Vom <mark>06.01. bis einschließlich 12.02.2027</mark> sind wir in den Betriebsferien. Reservierungen nehmen wir weiterhin gern telefonisch oder per E-Mail entgegen.</p>
      <p><a href="aktuelles.html">Alle Tage im Kalender ansehen</a></p>
    </div>
  </div>
</section>

<section class="abschnitt papier">
  <div class="wrap zwei links-schmal">
    <div>
      <p class="vorzeile rv">Unsere Karte</p>
      <h2 class="rv d1">Was darf es sein?</h2>
      <p class="rv d2">Von Matjes und Kutterscholle über Schnitzel und Rumpsteak bis zu Reibekuchen und Pesto-Spaghetti: Unsere Gerichte bereiten wir mit viel Liebe und Sorgfalt zu. Die Kartoffeln kommen von Pumps Kartoffelhof.</p>
    </div>
    <ol class="index rv d1">
      <li><a href="speisekarte.html"><span class="nr">01</span><span class="titel">Speisekarte<small>Vorspeisen, Suppen, Fisch, Fleisch, Klassiker. Mit Veggie-Filter und Merkzettel.</small></span><span class="pfeil">{ICON['pfeil']}</span></a></li>
      <li><a href="mittagstisch.html"><span class="nr">02</span><span class="titel">Mittagstisch<small>Bis 17 Uhr: Eintopf, Matjes, Backfisch und mehr.</small></span><span class="pfeil">{ICON['pfeil']}</span></a></li>
      <li><a href="kinderkarte.html"><span class="nr">03</span><span class="titel">Kinderkarte<small>Für kleine Gäste: Schnitzel, Nuggets, Fischstäbchen.</small></span><span class="pfeil">{ICON['pfeil']}</span></a></li>
      <li><a href="reservieren.html"><span class="nr">04</span><span class="titel">Tisch anfragen<small>Telefonisch oder per E-Mail, mit 24 Stunden Vorlauf.</small></span><span class="pfeil">{ICON['pfeil']}</span></a></li>
    </ol>
  </div>
</section>

<section class="abschnitt">
  <div class="wrap zwei">
    <div class="tafel rv">
      <h2>Aus unserer Karte</h2>
      <ul>{tafel}</ul>
      <span class="kreide" aria-hidden="true"></span>
    </div>
    <div>
      <p class="vorzeile rv">Willkommen</p>
      <h2 class="rv d1">Mittagessen oder Abendessen, wir verwöhnen Sie.</h2>
      <p class="rv d2">Genießen Sie bei uns täglich von 11.30 Uhr bis 21.00 Uhr durchgehend warme Küche (Mittwoch Ruhetag). Unser Restaurant bietet Ihnen eine vielfältige Auswahl an traditionellen und frischen Gerichten, die mit viel Liebe und Sorgfalt zubereitet werden.</p>
      <p class="rv d2">Ob nach dem Strandspaziergang, zum Mittagstisch oder zum Abendessen mit der Familie: Bei uns gibt es kulinarische Köstlichkeiten und herzliche Gastfreundschaft.</p>
      <p class="rv d3"><a class="knopf" href="speisekarte.html">Ganze Speisekarte</a></p>
    </div>
  </div>
</section>

<section class="abschnitt papier">
  <div class="wrap">
    <div class="kopfzeile">
      <div><p class="vorzeile rv">Einblicke</p><h2 class="rv d1">Stube, Terrasse, Strandallee</h2></div>
      <p class="rv d2">Drinnen gemütlich mit Bildern von der Küste, draußen die Terrasse an der Promenade.</p>
    </div>
    <div class="polaroids">
      <figure class="polaroid rv">{bild("terrasse-oben", "Terrasse des Café Diercksen von oben, mit Gästen unter dem Glasdach", 1080, 1080, sizes="(max-width: 960px) 50vw, 33vw")}<figcaption>unsere Terrasse</figcaption></figure>
      <figure class="polaroid rv d1">{bild("gastraum", "Gastraum mit Holztischen, Hängeleuchten und Bildern von der Ostsee", 1080, 1350, sizes="(max-width: 960px) 50vw, 33vw")}<figcaption>drinnen gemütlich</figcaption></figure>
      <figure class="polaroid rv d2">{bild("tisch-hoch", "Gedeckter Tisch mit Weingläsern und Windlicht", 680, 800, sizes="(max-width: 960px) 50vw, 33vw")}<figcaption>Ihr Tisch wartet</figcaption></figure>
    </div>
    <p class="rv" style="margin-top:2rem"><a class="knopf hell" href="haus.html">Mehr über unser Haus</a></p>
  </div>
</section>
"""
    s += weiter("index.html") + fuss()
    return s


def speisekarte() -> str:
    s = kopf("speisekarte.html", "Speisekarte", "Die Speisekarte des Restaurant Café Diercksen in Scharbeutz: Vorspeisen, Suppen, Salate, Klassiker, "
             "Nudeln, Fisch und Fleisch. Mit Suche, Veggie-Filter und Merkzettel.")
    s += krumen("Speisekarte")
    s += f"""
<section class="seitenkopf">
  <div class="wrap">
    <div>
      <p class="vorzeile rv">Speisekarte</p>
      <h1 class="rv d1">Unsere Karte</h1>
      <p class="lead rv d2">Traditionell, frisch und mit viel Liebe gekocht. Suchen Sie nach Lieblingsgerichten, filtern Sie vegetarisch oder setzen Sie Gerichte mit + auf Ihren Merkzettel.</p>
      <p class="rv d3" style="display:flex;flex-wrap:wrap;gap:.6rem"><a class="knopf hell klein" href="pdf/speisekarte-restaurant-cafe-diercksen.pdf" download>{ICON['pdf']} Karte als PDF</a></p>
    </div>
    <div class="foto rv d2">{bild("tisch-aperitivo", "Gedeckter Tisch mit Weingläsern und Tischaufsteller Restaurant Café Diercksen", 1200, 500, eager=True)}</div>
  </div>
</section>
<section class="abschnitt" style="padding-top:1rem">
  <div class="wrap kartenlayout">
    <nav class="kapitel" aria-label="Kapitel der Speisekarte"><ol>
      {''.join(f'<li><a href="#{k}">{E(t)}</a></li>' for k, t, _, _ in SPEISEKARTE)}
    </ol></nav>
    <div>
      <div class="filter">
        <label class="suche"><span class="sr">Gericht suchen</span><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="m20 20-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><input id="suche" type="search" placeholder="Matjes, Scholle, Schnitzel …" autocomplete="off"></label>
        <label class="schalter"><input id="nur-veg" type="checkbox"> nur vegetarisch</label>
      </div>
      <p class="treffer" aria-live="polite"></p>
      <div class="hinweis ostsee" style="margin-bottom:2rem">
        <p class="vorzeile" style="margin-bottom:.5rem">Entscheidungshilfe</p>
        <p style="display:flex;flex-wrap:wrap;align-items:center;gap:.75rem 1rem;margin:0"><button class="knopf klein" type="button" data-zufall>Ich kann mich nicht entscheiden</button><span class="hand" data-zufall-text aria-live="polite" style="font-size:1.6rem">Lassen Sie den Zufall wählen.</span></p>
      </div>
      <div data-karte>
"""
    for key, titel, hand, liste in SPEISEKARTE:
        s += f'<section class="gruppe" id="{key}" aria-labelledby="h-{key}"><h2 id="h-{key}">{E(titel)} <span class="hand">{E(hand)}</span></h2>'
        s += "".join(gericht_html(f"{key}-{i}", x) for i, x in enumerate(liste, 1))
        if key in ("fisch", "fleisch"):
            s += '<p class="fussnote" style="margin-top:1rem">Wir empfehlen zu allen Gerichten einen kleinen Beilagensalat oder Gurkensalat, je 3,60 €.</p>'
        s += "</section>"
    s += f"""
      </div>
      <p class="fussnote">Änderungen an unseren Gerichten berechnen wir mit 1,00 € pro Umbestellung. * Kennzeichnung laut Karte: <span class="platzhalter">[PLATZHALTER: Bedeutung des Sternchens und Allergene/Zusatzstoffe ergänzen]</span>. Alle Preise in Euro inkl. MwSt.</p>
    </div>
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
    s += f"""
<section class="seitenkopf">
  <div class="wrap">
    <div>
      <p class="vorzeile rv">Mittagstisch</p>
      <h1 class="rv d1">Mittags bis 17 Uhr</h1>
      <p class="lead rv d2">Ehrliche Mittagsgerichte zu kleinen Preisen. Gern servieren wir Ihnen mittags auch alles aus unserer großen Speisekarte.</p>
      <div class="uhr-karte rv d3" data-mittag>
        {UHR}
        <div><p class="gross" data-mittag-text>Täglich ab 11.30 bis 17.00 Uhr</p><p class="klein status" data-status data-zustand="zu" style="margin:0"><span class="punkt" aria-hidden="true"></span><span class="text">Mittwoch Ruhetag</span></p><div class="balken" aria-hidden="true"><i></i></div></div>
      </div>
    </div>
    <div class="foto dampf rv d2"><i></i>{bild("erbsensuppe", "Erbseneintopf mit Brot und Kresse im tiefen Teller", 680, 383, eager=True)}</div>
  </div>
</section>
<section class="abschnitt" style="padding-top:1rem">
  <div class="wrap" style="max-width:880px">
    <div class="gruppe"><h2>Mittagskarte <span class="hand">bis 17 Uhr</span></h2>{gerichte}</div>
    <p class="fussnote">Wir empfehlen zu allen Gerichten einen kleinen Beilagensalat oder Gurkensalat, je 3,60 €. Änderungen an unseren Gerichten berechnen wir mit 1,00 € pro Umbestellung.</p>
    <p style="display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1.5rem"><a class="knopf hell klein" href="pdf/mittagskarte-restaurant-cafe-diercksen.pdf" download>{ICON['pdf']} Mittagskarte als PDF</a><a class="knopf klein" href="speisekarte.html">Große Speisekarte</a></p>
  </div>
</section>
"""
    s += weiter("mittagstisch.html") + fuss()
    return s


def kinderkarte() -> str:
    s = kopf("kinderkarte.html", "Kinderkarte", "Kinderkarte im Restaurant Café Diercksen, Scharbeutz: Kinderschnitzel, Fischstäbchen, Nuggets, Kartoffelpuffer.")
    s += krumen("Kinderkarte")
    gerichte = "".join(gericht_html(f"kind-{i}", x, merken=False) for i, x in enumerate(KINDERKARTE, 1))
    s += f"""
<section class="seitenkopf">
  <div class="wrap">
    <div>
      <p class="vorzeile rv">Für kleine Gäste</p>
      <h1 class="rv d1">Kinderkarte</h1>
      <p class="lead rv d2">Nach dem Buddeln am Strand kommt der große Hunger. Für unsere kleinen Gäste gibt es Lieblingsessen in Kinderportionen.</p>
    </div>
    <div class="foto rv d2">{bild("gastraum-weit", "Heller Gastraum mit Holztischen und Lederstühlen", 1200, 500, eager=True)}</div>
  </div>
</section>
<section class="abschnitt" style="padding-top:1rem">
  <div class="wrap" style="max-width:880px">
    <div class="kinder rv">
      <div class="gruppe" style="margin-bottom:0"><h2>Was essen wir heute? <span class="hand">für Kinder</span></h2>{gerichte}</div>
      <div class="strand" aria-hidden="true"><div class="sand"></div><div class="burg">{BURG}</div><div class="krabbe">{KRABBE}</div></div>
    </div>
    <p style="margin-top:1.5rem"><a class="knopf hell klein" href="pdf/kinderkarte.pdf" download>{ICON['pdf']} Kinderkarte als PDF</a></p>
  </div>
</section>
"""
    s += weiter("kinderkarte.html") + fuss()
    return s


def aktuelles() -> str:
    s = kopf("aktuelles.html", "Öffnungszeiten und Aktuelles", "Öffnungszeiten, Sonderöffnung zum Jahreswechsel und Betriebsferien des Restaurant Café Diercksen in Scharbeutz.")
    s += krumen("Aktuelles")
    vor = "".join(f"<li>{E(x)}</li>" for x in SILVESTER["vor"])
    haupt = "".join(f"<li>{E(x)}</li>" for x in SILVESTER["haupt"])
    s += f"""
<section class="seitenkopf">
  <div class="wrap">
    <div>
      <p class="vorzeile rv">Öffnungszeiten</p>
      <h1 class="rv d1">Wann wir für Sie da sind</h1>
      <p class="lead rv d2">Donnerstag bis Dienstag von 11.30 bis 21.00 Uhr, durchgehend warme Küche. Mittwoch ist Ruhetag. Sonderzeiten und Betriebsferien sehen Sie hier im Kalender.</p>
      <p class="rv d3 status" data-status data-zustand="zu" style="font-size:1.1rem"><span class="punkt" aria-hidden="true"></span><span class="text">Donnerstag bis Dienstag 11.30 bis 21.00 Uhr</span></p>
    </div>
    <div class="hinweis rv d2" data-bis="2027-02-12">
      <h3>Jahreswechsel und Betriebsferien</h3>
      <p>Vom <mark>26.12.2026 bis einschließlich 05.01.2027</mark> haben wir täglich ab 11.30 Uhr für Sie geöffnet und freuen uns auf Ihren Besuch.</p>
      <p>Vom <mark>06.01. bis einschließlich 12.02.2027</mark> befinden wir uns in den Betriebsferien. Reservierungen nehmen wir selbstverständlich weiterhin gern telefonisch oder per E-Mail entgegen: <a href="mailto:{MAIL}">{MAIL}</a></p>
    </div>
  </div>
</section>
<section class="abschnitt" style="padding-top:1rem">
  <div class="wrap">
    <div class="kalender" data-kalender data-monate="2">
      <noscript><p>Kalender braucht JavaScript. Die Zeiten stehen oben im Text.</p></noscript>
    </div>
    <div class="legende" aria-label="Legende">
      <span><i style="background:#e8f1e4"></i>geöffnet</span><span><i style="background:var(--ostsee-hell)"></i>Sonderöffnung</span>
      <span><i style="background:#f1ece4"></i>Ruhetag</span><span><i style="background:var(--rot-hell)"></i>Betriebsferien</span>
    </div>
  </div>
</section>
<section class="abschnitt papier" data-bis="2027-01-01">
  <div class="wrap zwei links-schmal">
    <div>
      <p class="vorzeile rv">Feiern Sie mit uns</p>
      <h2 class="rv d1">Silvester 2026 im Restaurant Café Diercksen</h2>
      <p class="rv d2"><span class="stempel rv">Ausgebucht</span></p>
      <p class="rv d2">Wir freuen uns sehr über die große Nachfrage und bedanken uns herzlich für Ihre zahlreichen Reservierungen. Unsere Silvesterveranstaltung ist bereits vollständig ausgebucht. Wir freuen uns darauf, gemeinsam mit unseren Gästen einen stimmungsvollen Jahreswechsel zu feiern.</p>
      <p class="rv d3">Veranstaltungsende 22.00 Uhr. Kinder essen nach der Kinderkarte.</p>
    </div>
    <div class="tafel rv d1">
      <h2>Silvestermenü</h2>
      <h3>Vorspeisen <small style="font-family:var(--sans);font-size:.9rem;opacity:.8">(zur Wahl)</small></h3>
      <ul>{vor}</ul>
      <h3 style="margin-top:1rem">Hauptgänge <small style="font-family:var(--sans);font-size:.9rem;opacity:.8">(zur Wahl)</small></h3>
      <ul>{haupt}</ul>
      <h3 style="margin-top:1rem">Dessert</h3>
      <ul><li>{E(SILVESTER['dessert'])}</li></ul>
      <p style="text-align:right;font:700 2rem var(--hand);margin:1rem 0 0">{SILVESTER['preis']}</p>
      <span class="kreide" aria-hidden="true"></span>
    </div>
  </div>
</section>
"""
    s += weiter("aktuelles.html") + fuss()
    return s


def haus() -> str:
    s = kopf("haus.html", "Unser Haus", "Das Restaurant Café Diercksen an der Strandallee 130 in Scharbeutz: Stube, Terrasse, Anfahrt.")
    s += krumen("Unser Haus")
    s += f"""
<section class="seitenkopf">
  <div class="wrap">
    <div>
      <p class="vorzeile rv">Unser Haus</p>
      <h1 class="rv d1">Seit 1995 an der Strandallee</h1>
      <p class="lead rv d2">Ein traditionelles Restaurant mitten in Scharbeutz, ein paar Schritte vom Ostseestrand. Mit gemütlicher Stube, Terrasse unter dem Glasdach und einer Küche, die frisch kocht.</p>
    </div>
    <div class="foto rv d2">{bild("haus", "Außenansicht: Restaurant Café Diercksen mit Terrasse und Hecke an der Strandallee", 1200, 675, eager=True)}</div>
  </div>
</section>
<section class="abschnitt" style="padding-top:1rem">
  <div class="wrap zwei">
    <figure class="polaroid rv" style="rotate:-1.5deg">{bild("gastraum", "Gastraum mit Holztischen und maritimen Bildern an der Wand", 1080, 1350)}<figcaption>Bilder von der Küste an der Wand</figcaption></figure>
    <div>
      <p class="vorzeile rv">Drinnen</p>
      <h2 class="rv d1">Gemütlich wie zu Hause</h2>
      <p class="rv d2">Holztische, warme Hängeleuchten und Bilder von der Küste: In unserer Stube sitzen Sie gemütlich, ob zu zweit, mit der Familie oder in größerer Runde.</p>
      <p class="rv d2">Unsere Kartoffeln kommen von Pumps Kartoffelhof aus Gleschendorf, der Ostseedorsch landet als Mittagsgericht auf dem Teller.</p>
      <p class="rv d3"><span class="platzhalter">[PLATZHALTER: Anzahl Plätze innen und auf der Terrasse, Barrierefreiheit, Hunde willkommen?]</span></p>
    </div>
  </div>
</section>
<section class="abschnitt papier">
  <div class="wrap zwei">
    <div>
      <p class="vorzeile rv">Draußen</p>
      <h2 class="rv d1">Terrasse an der Promenade</h2>
      <p class="rv d2">Vor dem Haus liegt unsere Terrasse an der Strandallee. Unter dem Glasdach sitzen Sie auch bei Ostseewetter geschützt und schauen dem Treiben auf der Promenade zu.</p>
    </div>
    <div class="polaroids" style="grid-template-columns:1fr 1fr">
      <figure class="polaroid rv">{bild("terrasse", "Terrasse mit Holzbänken, Pflanzkübeln und Erika vor der Glasfront", 1080, 810, sizes="(max-width: 960px) 50vw, 25vw")}<figcaption>Bänke an der Strandallee</figcaption></figure>
      <figure class="polaroid rv d1">{bild("terrasse-oben", "Terrasse unter dem Glasdach von oben", 1080, 1080, sizes="(max-width: 960px) 50vw, 25vw")}<figcaption>von oben</figcaption></figure>
    </div>
  </div>
</section>
<section class="abschnitt">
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
      <p class="rv d3"><span class="platzhalter">[PLATZHALTER: Parken in der Nähe, nächste Bushaltestelle]</span></p>
    </div>
    <div class="rv d1" data-karte-box style="aspect-ratio:4/3;border-radius:var(--radius);overflow:hidden;box-shadow:var(--schatten);background:var(--ostsee-hell);display:grid;place-items:center;text-align:center;padding:1.5rem">
      <div>
        <p class="hand" style="font-size:2rem;color:var(--ostsee)">Strandallee 130</p>
        <p style="max-width:34ch;margin-inline:auto">Die Karte kommt von Google Maps. Erst mit Klick werden Daten an Google übertragen.</p>
        <button class="knopf" type="button" data-karte-laden="{KARTE_EMBED}">Karte laden</button>
      </div>
    </div>
  </div>
</section>
"""
    s += weiter("haus.html") + fuss()
    return s


def reservieren() -> str:
    s = kopf("reservieren.html", "Tisch anfragen", "Tisch im Restaurant Café Diercksen in Scharbeutz anfragen: telefonisch unter 04503 75839 oder per E-Mail mit 24 Stunden Vorlauf.")
    s += krumen("Tisch anfragen")
    s += f"""
<section class="seitenkopf" style="padding-bottom:1rem">
  <div class="wrap">
    <div>
      <p class="vorzeile rv">Reservierung</p>
      <h1 class="rv d1">Tisch anfragen</h1>
      <p class="lead rv d2">Am schnellsten geht es telefonisch. Per E-Mail brauchen wir 24 Stunden Vorlauf. Das Formular schreibt Ihre Anfrage fertig vor, Sie schicken sie mit Ihrem E-Mail-Programm ab.</p>
    </div>
    <div class="rv d2"><a class="knopf" href="tel:{TEL_LINK}" style="font-size:1.2rem">{ICON['tel']} {TEL_ANZEIGE} anrufen</a></div>
  </div>
</section>
<section class="abschnitt" style="padding-top:1.5rem">
  <div class="wrap zwei links-schmal" style="align-items:start">
    <div>
      <ul class="kontaktliste rv">
        <li>{ICON['tel']}<span><a href="tel:{TEL_LINK}">{TEL_ANZEIGE}</a><br><small>während der Öffnungszeiten</small></span></li>
        <li>{ICON['mail']}<span><a href="mailto:{MAIL}">{MAIL}</a><br><small>mit 24 Stunden Vorlauf</small></span></li>
        <li>{ICON['uhr']}<span>Do. bis Di. 11.30 bis 21.00 Uhr<br>Mittwoch Ruhetag</span></li>
      </ul>
      <div class="zettel" data-zettel hidden style="margin-top:2rem">
        Fast geschafft! Ihre Anfrage für <span data-zettel-text></span> liegt in Ihrem E-Mail-Programm. Bitte noch auf Senden tippen. Verbindlich wird die Reservierung mit unserer Bestätigung.
      </div>
    </div>
    <form class="formular rv d1" data-reservierung data-mail="{MAIL}" action="mailto:{MAIL}" method="post" enctype="text/plain">
      <div class="reihe">
        <div class="feld"><label for="datum">Datum</label><input id="datum" name="datum" type="date" required></div>
        <div class="feld"><label for="uhrzeit">Uhrzeit</label><select id="uhrzeit" name="uhrzeit" required><option value="">Bitte wählen</option></select></div>
      </div>
      <div class="feld">
        <span class="label" id="pers-label">Personen</span>
        <div class="personen" role="group" aria-labelledby="pers-label">
          <button type="button" data-pers="-1" aria-label="Eine Person weniger">−</button>
          <output name="personen-anzeige" aria-live="polite">2</output>
          <button type="button" data-pers="1" aria-label="Eine Person mehr">+</button>
          <input type="hidden" name="personen" value="2">
          <span class="stuehle" aria-hidden="true"></span>
        </div>
      </div>
      <div class="meldung" role="status" aria-live="polite"></div>
      <div class="reihe">
        <div class="feld"><label for="name">Name</label><input id="name" name="name" autocomplete="name" required></div>
        <div class="feld"><label for="telefon">Telefon</label><input id="telefon" name="telefon" type="tel" autocomplete="tel" required><span class="hilfe">für Rückfragen</span></div>
      </div>
      <div class="feld"><label for="anlass">Anlass (optional)</label><select id="anlass" name="anlass"><option value="">kein besonderer</option><option>Geburtstag</option><option>Jubiläum</option><option>Familienfeier</option><option>Geschäftsessen</option><option>Einfach so</option></select></div>
      <label class="schalter" style="margin-bottom:1.1rem"><input name="kinder" type="checkbox"> mit Kindern, Kinderstuhl erwünscht</label>
      <div class="feld"><label for="nachricht">Nachricht (optional)</label><textarea id="nachricht" name="nachricht" placeholder="Terrasse oder drinnen, Unverträglichkeiten, Wünsche …"></textarea></div>
      <button class="knopf" type="submit" style="width:100%">Anfrage vorbereiten</button>
      <p class="hilfe" style="font-size:.88rem;color:var(--tinte-weich);margin:.8rem 0 0">Es wird nichts über diese Website gespeichert oder gesendet. Ihr E-Mail-Programm öffnet sich mit der fertigen Nachricht an uns.</p>
    </form>
  </div>
</section>
"""
    s += weiter("reservieren.html") + fuss()
    return s


def impressum() -> str:
    s = kopf("impressum.html", "Impressum", f"Impressum {NAME}, Scharbeutz.")
    s += krumen("Impressum")
    s += f"""
<section class="abschnitt" style="padding-top:1.5rem"><div class="wrap recht">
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
    s += krumen("Datenschutz")
    s += f"""
<section class="abschnitt" style="padding-top:1.5rem"><div class="wrap recht">
<h1>Datenschutzerklärung</h1>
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


def main() -> None:
    for sub in ("css", "js", "fonts"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy(KIT / "css/gastro.css", OUT / "css/gastro.css")
    shutil.copy(KIT / "js/gastro.js", OUT / "js/gastro.js")
    for f in (KIT / "fonts").glob("*.woff2"):
        shutil.copy(f, OUT / "fonts" / f.name)
    shutil.copy(KIT / "fonts/OFL.txt", OUT / "fonts/OFL.txt")
    shutil.copy(SRC / "favicon-32x32.png", OUT / "favicon-32x32.png")
    shutil.copy(SRC / "apple-icon-180x180.png", OUT / "apple-touch-icon.png")
    seiten = {
        "index.html": startseite(), "speisekarte.html": speisekarte(), "mittagstisch.html": mittagstisch(),
        "kinderkarte.html": kinderkarte(), "aktuelles.html": aktuelles(), "haus.html": haus(),
        "reservieren.html": reservieren(), "impressum.html": impressum(), "datenschutz.html": datenschutz(),
    }
    for name, inhalt in seiten.items():
        assert " – " not in inhalt and " — " not in inhalt, f"Gedankenstrich in {name}"
        (OUT / name).write_text(inhalt, encoding="utf-8")
    print("geschrieben:", ", ".join(seiten))


if __name__ == "__main__":
    main()
