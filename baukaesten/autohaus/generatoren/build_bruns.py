#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator: Bruns Automobile e.K., Lübeck — Baukasten „Autohaus".

Schreibt alle Seiten nach webseiten/bruns-automobile/ (Netlify-Hauptordner):
HTML, _redirects, _headers, robots.txt, sitemap.xml, Manifest, Icons.
Kopiert css/ und js/ aus dem Baukasten und bereitet die Medien aus
.preview-cache/bruns/ auf (WebP in zwei Breiten, Hero-Video H.264 + VP9).

Fakten nur aus der bisherigen Website (Spiegelung 15.12.2026, .preview-cache/
bruns/mirror) und dem Händlerprofil auf AutoScout24 (r2/as24-ueber.html).
Was der Kunde noch bestätigen soll, steht in HINWEISE.md.

Aufruf (vom Repo-Root):
    python3 baukaesten/autohaus/generatoren/build_bruns.py          # Seiten + Medien
    python3 baukaesten/autohaus/generatoren/build_bruns.py --zip    # zusätzlich ZIP
"""
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KIT = ROOT / "baukaesten" / "autohaus"
SITE = ROOT / "webseiten" / "bruns-automobile"
CACHE = ROOT / ".preview-cache" / "bruns"
FONTS_SRC = Path("/tmp/claude-0/s/279512918598/scratchpad/fonts/node_modules/@fontsource")
BASE = "https://www.bruns-automobile.de/"
TODAY = "2026-12-15"

# ------------------------------------------------------------------
# Fakten (Impressum und Seiten der bisherigen Website)
# ------------------------------------------------------------------
FIRMA = "Bruns Automobile e.K."
INHABER = "Maximo Bruns"
STRASSE = "Geniner Straße&nbsp;239"
ORT = "23560&nbsp;Lübeck"
TEL = "0451&nbsp;581818"
TEL_HREF = "tel:+49451581818"
FAX = "0451&nbsp;581819"
MAIL = "info@bruns-automobile.de"
WA = "https://wa.me/491749245669"
WA_NR = "0174&nbsp;9245669"
IG = "https://www.instagram.com/brunsautomobile/"
FB = "https://www.facebook.com/bruns.automobile/"
MOBILE_EMBED = "https://home.mobile.de/home/index.html?partnerHead=false&customerId=10748121"
MOBILE_LINK = "https://home.mobile.de/home/index.html?customerId=10748121"
AS24 = "https://www.autoscout24.de/haendler/stephan-bruns-automobile-e-k"
ROUTE = "https://www.google.com/maps/dir/?api=1&destination=Geniner+Stra%C3%9Fe+239%2C+23560+L%C3%BCbeck"
MAP_EMBED = "https://www.google.com/maps?q=Geniner+Stra%C3%9Fe+239,+23560+L%C3%BCbeck&output=embed"
USTID = "DE290505938"
REGISTER = "Amtsgericht Lübeck, HRA&nbsp;3516"
GEGRUENDET = 1992
MARKEN = ["Volkswagen", "Audi", "BMW", "Ford", "Škoda"]

# Öffnungszeiten: (Label, JS-Wochentage 0 = So … 6 = Sa, von, bis, Hinweis)
ZEITEN = [
    ("Montag bis Freitag", "1,2,3,4,5", "10:00", "17:00", None),
    ("Samstag", "6", None, None, "Nur nach Terminvereinbarung"),
    ("Sonntag", "0", None, None, "Geschlossen"),
]

NAV = [("", "Start"), ("fahrzeuge/", "Fahrzeuge"), ("ankauf/", "Ankauf"), ("service/", "Service"),
       ("ueber-uns/", "Über uns"), ("kontakt/", "Kontakt")]

# ------------------------------------------------------------------
# Icons (Linien-SVG, 24er Raster)
# ------------------------------------------------------------------
def svg(path, fill=False, extra=""):
    attr = 'fill="currentColor"' if fill else 'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg viewBox="0 0 24 24" {attr} aria-hidden="true"{extra}>{path}</svg>'


I = {
    "pfeil": svg('<path d="M4 12h15M13 6l6 6-6 6"/>', extra=' class="pfeil"'),
    "tel": svg('<path d="M5 3.5h3.2l1.6 4.4-2 1.3a11.5 11.5 0 0 0 7 7l1.3-2 4.4 1.6V19a1.6 1.6 0 0 1-1.7 1.6A16.3 16.3 0 0 1 3.4 5.2 1.6 1.6 0 0 1 5 3.5Z"/>'),
    "wa": svg('<path d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.3 20.7l4.4-1.1A8.8 8.8 0 1 0 12 3.2Z"/><path d="M8.6 8.2c.2-.5.5-.5.8-.5h.5c.2 0 .4 0 .6.5l.8 1.9c.1.2 0 .4-.1.6l-.5.6c-.1.1-.2.3 0 .5a6.6 6.6 0 0 0 3 2.6c.2.1.4 0 .5-.1l.7-.8c.2-.2.4-.2.6-.1l1.8.9c.3.1.4.2.4.4 0 .8-.6 1.7-1.5 1.8-1 .2-2.3 0-4.4-1.4a10.5 10.5 0 0 1-3.2-3.6c-.6-1.3-.3-2.6 0-3.3Z"/>'),
    "mail": svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 7 8.5-7"/>'),
    "pin": svg('<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21Z"/><circle cx="12" cy="10" r="2.4"/>'),
    "uhr": svg('<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>'),
    "route": svg('<path d="M6 20V9a3 3 0 0 1 3-3h7"/><path d="m13 3 3 3-3 3"/><circle cx="6" cy="20" r="1.2" fill="currentColor"/>'),
    "fax": svg('<path d="M7 9V3.5h8l2 2V9"/><rect x="3.5" y="9" width="17" height="9" rx="2"/><path d="M7 15h10v5.5H7z"/>'),
    "ig": svg('<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".9" fill="currentColor"/>'),
    "fb": svg('<path d="M14 21v-7.5h2.6l.4-3H14V8.8c0-.9.3-1.5 1.6-1.5H17V4.6a20 20 0 0 0-2.3-.1c-2.3 0-3.8 1.4-3.8 3.9v2.1H8.3v3H11V21"/>'),
    # Kontrollleuchten
    "motor": svg('<path d="M4 10v5M4 12.5h2M6 8.5h4l1-2h4v2h2.5l1.5 2h1.5v5H19l-1.5 2H9l-3-3V8.5Z"/><path d="M11 12h4"/>'),
    "euro": svg('<path d="M17.5 6.6A7 7 0 1 0 17.5 17.4"/><path d="M4 10.2h9M4 13.8h9"/>'),
    "prozent": svg('<path d="M18.5 5.5 5.5 18.5"/><circle cx="7.5" cy="7.5" r="2.2"/><circle cx="16.5" cy="16.5" r="2.2"/>'),
    "schild": svg('<path d="M12 3.2 19 6v5.3c0 4.3-2.9 8-7 9.5-4.1-1.5-7-5.2-7-9.5V6l7-2.8Z"/><path d="m8.8 12 2.2 2.2 4.4-4.6"/>'),
    "kennz": svg('<rect x="2.5" y="7" width="19" height="10" rx="2"/><path d="M5.5 7v10"/><path d="M8.5 12h3M13.5 10.5v3M15.5 10.5v3M17.5 10.5v3"/>'),
    "schluessel": svg('<circle cx="8" cy="15" r="4"/><path d="m11 12 8.5-8.5M16.5 6.5l2 2M14 9l1.8 1.8"/>'),
    "wagen": svg('<path d="M3.5 15.5v-3l2-5a2 2 0 0 1 1.9-1.3h9.2a2 2 0 0 1 1.9 1.3l2 5v3"/><path d="M3.5 12.5h17"/><rect x="2.5" y="15.5" width="19" height="3" rx="1.2"/><path d="M5.5 18.5V20M18.5 18.5V20"/>'),
    "lupe": svg('<circle cx="10.5" cy="10.5" r="6"/><path d="m15 15 5 5"/>'),
    "dokument": svg('<path d="M7 3.5h7l4 4V20a.5.5 0 0 1-.5.5h-10A.5.5 0 0 1 7 20V3.5Z"/><path d="M14 3.5V8h4M9.5 12h6M9.5 15.5h6"/>'),
    "bank": svg('<path d="m3.5 9 8.5-5 8.5 5"/><path d="M5 9.5v8M9.5 9.5v8M14.5 9.5v8M19 9.5v8M3.5 20h17"/>'),
    "hand": svg('<path d="M7 12.5 10.5 9a2 2 0 0 1 2.8 0l3.2 3.2"/><path d="M3 11l4 4 2-1 3 3a1.5 1.5 0 0 0 2.1 0l4.4-4.4L21 11"/><path d="m13 7 2-2h4l2 2"/>'),
    "kalender": svg('<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>'),
    "pause": svg('<path d="M8 5v14M16 5v14"/>'),
    "p": svg('<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M9.5 17V7.5h3.5a3 3 0 0 1 0 6H9.5"/>'),
    "glanz": svg('<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18"/>'),
}

# ------------------------------------------------------------------
# Helfer
# ------------------------------------------------------------------
P = ""  # Pfad-Präfix der aktuellen Seite ("", "../" oder "/" für 404)


def r(target):
    """Relativer Link zur Zielseite oder Datei, ausgehend von der aktuellen Seite."""
    return P + target if target else (P or "./")


def btn(href, label, kind="gold", icon="pfeil", ext=False):
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    ic = I.get(icon, "") if icon else ""
    return f'<a class="btn btn-{kind}" href="{href}"{tgt}>{label}{ic}</a>'


def img(name, alt, sizes="100vw", lazy=True, cls="", w=1600, h=1067):
    srcset = f'{r("assets/img/" + name + "-960.webp")} 960w, {r("assets/img/" + name + "-1920.webp")} 1920w'
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{r("assets/img/" + name + "-960.webp")}" srcset="{srcset}" sizes="{sizes}" '
            f'alt="{alt}" width="{w}" height="{h}" {load}>')


def plate(left, right):
    return (f'<span class="plate" aria-hidden="true"><span class="plate-eu">D</span>'
            f'<span class="plate-txt">{left}<span class="plate-seal"></span>{right}</span></span>')


def eyebrow(t, cls="rv"):
    return f'<p class="eyebrow {cls}">{t}</p>'


def hours_html():
    rows = []
    for label, days, a, b, note in ZEITEN:
        attrs = f' data-days="{days}"' + (f' data-from="{a}" data-to="{b}"' if a else f' data-note="{note}"')
        val = f"{a}&nbsp;bis {b}&nbsp;Uhr" if a else note
        rows.append(f"<div{attrs}><span>{label}</span><span>{val}</span></div>")
    return '<div class="hours" data-hours>' + "".join(rows) + "</div>"


def hours_src():
    """Unsichtbare Zeiten-Quelle für die „Jetzt geöffnet"-Anzeige auf jeder Seite."""
    out = []
    for label, days, a, b, note in ZEITEN:
        out.append(f'<i data-days="{days}"' + (f' data-from="{a}" data-to="{b}"' if a else f' data-note="{note}"') + "></i>")
    return "".join(out)


def contact_list(fax=True):
    items = [
        f'<a href="{ROUTE}" target="_blank" rel="noopener">{I["pin"]}<span>{FIRMA}<br>{STRASSE}<br>{ORT}</span></a>',
        f'<a href="{TEL_HREF}">{I["tel"]}<span>{TEL}</span></a>',
        f'<a href="{WA}" target="_blank" rel="noopener">{I["wa"]}<span>WhatsApp {WA_NR}</span></a>',
        f'<a href="mailto:{MAIL}">{I["mail"]}<span>{MAIL}</span></a>',
    ]
    if fax:
        items.append(f'<div>{I["fax"]}<span>Fax {FAX}</span></div>')
    return '<div class="contact-list">' + "".join(items) + "</div>"


# ------------------------------------------------------------------
# Seitengerüst
# ------------------------------------------------------------------
def logo():
    return f'<img src="{r("assets/img/logo-hell.svg")}" alt="" width="1800" height="420">'


def head(path, title, desc, noindex=False, ld=None, preload=""):
    url = BASE + path
    canon = "" if noindex else f'<link rel="canonical" href="{url}">\n'
    robots = '<meta name="robots" content="noindex, follow">\n' if noindex else ""
    full = f"{title} · Bruns Automobile Lübeck"
    ldj = (f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' if ld else "")
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{desc}">
{robots}{canon}<meta name="theme-color" content="#0d1317">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Bruns Automobile">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/img/og-image.jpg">
<meta property="og:locale" content="de_DE">
<link rel="icon" href="{r('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{r('favicon-32.png')}" sizes="32x32">
<link rel="apple-touch-icon" href="{r('apple-touch-icon.png')}">
<link rel="manifest" href="{r('site.webmanifest')}">
<link rel="preload" href="{r('assets/fonts/barlow-condensed-800-italic.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r('assets/fonts/barlow-400.woff2')}" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="{r('css/autohaus.css')}">
{ldj}<script>document.documentElement.classList.add('js')</script>
</head>
"""


def header(active):
    def cur(u):
        return ' aria-current="page"' if u == active else ""
    nav = "".join(f'<li><a href="{r(u)}"{cur(u)}>{n}</a></li>' for u, n in NAV)
    return f"""<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<header class="hd">
  <div class="wrap hd-in">
    <a class="brand" href="{r('')}" aria-label="Bruns Automobile, zur Startseite">{logo()}</a>
    <nav class="nav" aria-label="Hauptnavigation"><ul>{nav}</ul></nav>
    <a class="hd-tel" href="{TEL_HREF}" aria-label="Anrufen: {TEL}">{I["tel"]}<span>{TEL}</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Menü öffnen"><span></span><span></span><span></span></button>
  </div>
  <span class="hd-progress" aria-hidden="true"></span>
</header>
<div class="mnav" id="mnav" hidden>
  <nav aria-label="Mobile Navigation"><ul>{nav}</ul></nav>
  <div class="mnav-meta">
    <a class="btn btn-gold" href="{TEL_HREF}">{TEL} anrufen{I["tel"]}</a>
    <a class="btn btn-ghost" href="{WA}" target="_blank" rel="noopener">WhatsApp{I["wa"]}</a>
  </div>
</div>
<main id="inhalt">
"""


def cta(title, text):
    return f"""
<section class="cta">
  <div class="wrap cta-in">
    <div>
      {eyebrow("Wir sind für Sie da")}
      <h2 class="rv rv-d1">{title}</h2>
      <p class="lead rv rv-d2">{text}</p>
    </div>
    <div class="btn-row rv rv-d3">
      {btn(TEL_HREF, f"{TEL} anrufen", icon="tel")}
      {btn(WA, "WhatsApp", "ghost", "wa", ext=True)}
    </div>
  </div>
</section>
"""


def footer():
    pages = "".join(f'<li><a href="{r(u)}">{n}</a></li>' for u, n in NAV)
    return f"""</main>
<footer class="ft">
  <div class="wrap">
    <div class="ft-grid">
      <div>
        <a class="brand" href="{r('')}" aria-label="Bruns Automobile, zur Startseite">{logo()}</a>
        <p>Gebrauchtwagen und Autoankauf in Lübeck. Familiengeführt seit {GEGRUENDET}.</p>
        <div class="soc">
          <a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram (öffnet neues Fenster)">{I["ig"]}</a>
          <a href="{FB}" target="_blank" rel="noopener" aria-label="Facebook (öffnet neues Fenster)">{I["fb"]}</a>
          <a href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp (öffnet neues Fenster)">{I["wa"]}</a>
        </div>
      </div>
      <div><h4>Kontakt</h4><ul>
        <li>{STRASSE}, {ORT}</li><li><a href="{TEL_HREF}">{TEL}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li></ul></div>
      <div><h4>Öffnungszeiten</h4><ul><li>Mo bis Fr 10 bis 17&nbsp;Uhr</li><li>Samstag nach Terminvereinbarung</li></ul></div>
      <div><h4>Seiten</h4><ul>{pages}</ul></div>
    </div>
    <div class="ft-bot">
      <span>© <span data-year>2026</span> {FIRMA}, Inh. {INHABER}</span>
      <span><a href="{r('impressum/')}">Impressum</a> · <a href="{r('datenschutz/')}">Datenschutz</a></span>
    </div>
  </div>
</footer>
<nav class="actionbar" aria-label="Schnellkontakt">
  <a href="{TEL_HREF}">{I["tel"]}Anrufen</a>
  <a href="{WA}" target="_blank" rel="noopener">{I["wa"]}WhatsApp</a>
  <a href="{ROUTE}" target="_blank" rel="noopener">{I["route"]}Route</a>
</nav>
<div hidden data-hours-src>{hours_src()}</div>
<script src="{r('js/autohaus.js')}" defer></script>
</body>
</html>
"""


def phero(crumb, eyebrow_t, h1, lead, bg=None, bg_alt=""):
    media = (f'<div class="phero-media">{img(bg, bg_alt, lazy=False)}</div>' if bg else "")
    return f"""<section class="phero">
  {media}
  <div class="wrap">
    <nav class="crumbs rv" aria-label="Brotkrumen"><a href="{r('')}">Start</a><span aria-hidden="true">/</span><span>{crumb}</span></nav>
    {eyebrow(eyebrow_t, "rv rv-d1")}
    <h1 class="rv rv-d2">{h1}</h1>
    <p class="lead rv rv-d3">{lead}</p>
  </div>
</section>
"""


PAGES = {}


def page(path, active, title, desc, body, noindex=False, ld=None, preload=""):
    global P
    depth = path.count("/")
    P = "/" if path == "404.html" else "../" * depth
    html = head(path.replace("index.html", ""), title, desc, noindex, ld, preload) + header(active) + body() + footer()
    PAGES[path] = html


# ------------------------------------------------------------------
# Bausteine mit Auto-Details
# ------------------------------------------------------------------
def gauge_svg(gid, val_text, unit, ticks=8):
    """Tacho: 270°-Bogen, Skala, Nadel. JS setzt Nadel und Füllung nach data-value."""
    import math
    tk, lb = [], []
    for i in range(ticks * 2 + 1):
        a = math.radians(-225 + 270 * i / (ticks * 2))
        major = i % 2 == 0
        r1, r2 = (100, 116) if major else (106, 116)
        x1, y1 = 150 + r1 * math.cos(a), 150 + r1 * math.sin(a)
        x2, y2 = 150 + r2 * math.cos(a), 150 + r2 * math.sin(a)
        tk.append(f'<line class="g-tick{" major" if major else ""}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    arc = "M 56.7 243.3 A 132 132 0 1 1 243.3 243.3"
    return f"""<svg viewBox="0 0 300 300" role="img" aria-label="{val_text} {unit}">
  <defs><linearGradient id="g-grad" x1="0" x2="1"><stop offset="0" stop-color="#8a6a2a"/><stop offset="1" stop-color="#e3c483"/></linearGradient></defs>
  <path class="g-track" d="{arc}"/><path class="g-fill" d="{arc}"/>
  {''.join(tk)}
  <g class="g-needle"><line x1="150" y1="150" x2="150" y2="52"/></g>
  <circle class="g-hub" cx="150" cy="150" r="13"/>
  <text class="g-val" x="150" y="222" text-anchor="middle">{val_text}</text>
  <text class="g-unit" x="150" y="246" text-anchor="middle">{unit}</text>
</svg>"""


def odometer(number):
    digits = "".join(
        f'<span class="odo-d{" last" if i == len(number) - 1 else ""}"><span data-to="{c}">'
        + "<br>".join(str(n) for n in range(10)) + "</span></span>"
        for i, c in enumerate(number))
    return f'<span class="odo" role="img" aria-label="{number}">{digits}</span>'


def lamps(items):
    cards = "".join(
        f"""<article class="lamp rv rv-d{i % 4 + 1}"><span class="lamp-ico">{I[ic]}</span><h3>{t}</h3><p>{p}</p></article>"""
        for i, (ic, t, p) in enumerate(items))
    return f'<div class="lamps" data-lamps>{cards}</div>'


GATE = """<svg class="gate" viewBox="0 0 300 300" aria-hidden="true">
  <defs><radialGradient id="knob-grad" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#f1dcae"/><stop offset=".55" stop-color="#c9a45c"/><stop offset="1" stop-color="#6d5222"/></radialGradient></defs>
  <path d="M60 60V240M150 60V240M240 60V240M60 150H240"/>
  <path class="gate-hi" d="M60 60V240M150 60V240M240 60V240M60 150H240"/>
  <text x="60" y="38" text-anchor="middle" data-gear="1">1</text>
  <text x="60" y="282" text-anchor="middle" data-gear="2">2</text>
  <text x="150" y="38" text-anchor="middle" data-gear="3">3</text>
  <text x="150" y="282" text-anchor="middle">4</text>
  <text x="240" y="38" text-anchor="middle">5</text>
  <text x="240" y="282" text-anchor="middle">R</text>
  <g class="knob"><circle cx="150" cy="150" r="24"/></g>
</svg>"""

ANKAUF_STEPS = [
    ("1", "Anfragen oder vorbeikommen",
     "Fahrzeug unverbindlich anfragen, per Telefon, WhatsApp oder Formular. Oder direkt zu uns an die Geniner Straße."),
    ("2", "Kostenlose Wertermittlung",
     "Faire Begutachtung vor Ort, auf Basis aktueller Marktdaten (DAT) und des tatsächlichen Pflege- und Erhaltungszustands."),
    ("3", "Sofort bezahlt, kostenlos abgemeldet",
     "Schnelle und sichere Banküberweisung. Die Abmeldung bei der Zulassungsstelle übernehmen wir, inklusive Abmeldebestätigung für Ihre Versicherung."),
]


def gearbox():
    steps = "".join(
        f"""<article class="step rv" data-gear="{g}"><span class="step-no">{g}</span><div><h3>{t}</h3><p>{p}</p></div></article>"""
        for g, t, p in ANKAUF_STEPS)
    return f"""<div class="gearbox" data-gearbox>
  <div class="rv">{GATE}</div>
  <div class="steps">{steps}</div>
</div>"""


def brands_band():
    seq = []
    for i, m in enumerate(MARKEN * 2):
        seq.append(f'<span class="{"f" if i % 2 == 0 else ""}">{m}</span>')
    return f"""<div class="brands" aria-label="Fahrzeuge zum Beispiel von {', '.join(MARKEN)}">
  <div class="brands-track" aria-hidden="true">{''.join(seq)}{''.join(seq)}</div>
</div>"""


def hu_planer():
    ring = []
    import math
    for m in range(1, 13):
        a = math.radians(-90 + (m % 12) * 30)
        x, y = 150 + 104 * math.cos(a), 150 + 104 * math.sin(a) + 9
        ring.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="26" font-weight="700" font-family="Barlow, sans-serif" fill="#fff">{m}</text>')
    return f"""<div class="hu" data-hu>
  <svg class="badge-hu" viewBox="0 0 300 300" role="img" aria-label="Prüfplakette: Vorschau">
    <circle class="disc" cx="150" cy="150" r="140" fill="#2f6fb5"/>
    <circle cx="150" cy="150" r="140" fill="none" stroke="rgba(0,0,0,.25)" stroke-width="3"/>
    <g class="ring">{''.join(ring)}</g>
    <path d="M150 6 l-10 22 h20 z" fill="#111" opacity=".85"/>
    <circle cx="150" cy="150" r="62" fill="rgba(255,255,255,.12)"/>
    <text class="hu-year" x="150" y="172" text-anchor="middle" font-size="64" font-weight="800" font-style="italic" font-family="Barlow Condensed, Barlow, sans-serif" fill="#fff">27</text>
  </svg>
  <div>
    {eyebrow("HU-Planer", "")}
    <h2>Wann muss Ihr Auto <em>zum TÜV?</em></h2>
    <p>Monat und Jahr stehen auf der Prüfplakette am hinteren Kennzeichen und im Fahrzeugschein. Der Planer zeigt, wie viel Zeit bleibt, und legt auf Wunsch eine Erinnerung in Ihrem Kalender an. Alles bleibt auf Ihrem Gerät, nichts wird übertragen.</p>
    <div class="hu-form dark">
      <div class="field"><label for="hu-monat">Fällig im Monat</label>
        <select id="hu-monat">{''.join(f'<option value="{i}">{n}</option>' for i, n in enumerate(["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"], 1))}</select></div>
      <div class="field"><label for="hu-jahr">Jahr</label><select id="hu-jahr"></select></div>
    </div>
    <p class="hu-out" aria-live="polite"></p>
    <div class="btn-row">
      <a class="btn btn-gold" data-ics href="#" download>Kalender-Erinnerung{I["kalender"]}</a>
      {btn(TEL_HREF, "Termin anfragen", "ghost", "tel")}
    </div>
  </div>
</div>"""


def form_privacy(form):
    return f"""<label class="check full"><input type="checkbox" name="datenschutz" required>
        <span>Ich habe die <a href="{r('datenschutz/')}">Datenschutzerklärung</a> gelesen und bin einverstanden, dass meine Angaben zur Bearbeitung meiner Anfrage verwendet werden. <span class="req" aria-hidden="true">*</span></span></label>
      <p class="hp"><label>Nicht ausfüllen: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <input type="hidden" name="form-name" value="{form}">"""


def field(fid, label, typ="text", req=False, full=False, extra="", options=None, ph=""):
    star = ' <span class="req" aria-hidden="true">*</span>' if req else ""
    rq = " required" if req else ""
    cls = "field full" if full else "field"
    placeholder = f' placeholder="{ph}"' if ph else ""
    if options:
        opts = "".join(f"<option>{o}</option>" for o in options)
        ctl = f'<select id="{fid}" name="{fid}"{rq}>{opts}</select>'
    elif typ == "textarea":
        ctl = f'<textarea id="{fid}" name="{fid}"{rq}{placeholder}></textarea>'
    else:
        ctl = f'<input id="{fid}" name="{fid}" type="{typ}"{rq}{extra}{placeholder}>'
    return f'<div class="{cls}"><label for="{fid}">{label}{star}</label>{ctl}</div>'


def netlify_form(name, title, fields, submit, intro=""):
    return f"""<form class="form rv" name="{name}" method="POST" action="{r('danke/')}" data-netlify="true" netlify-honeypot="bot-field">
      <h2 class="display">{title}</h2>
      {f'<p class="full form-note">{intro}</p>' if intro else ""}
      {''.join(fields)}
      {form_privacy(name)}
      <button class="btn btn-gold" type="submit">{submit}{I["pfeil"]}</button>
      <p class="full form-note">Pflichtfelder sind mit <span class="req">*</span> markiert. Wir melden uns in der Regel am nächsten Werktag.</p>
    </form>"""


def embed(src, title, text, btn_label, link_label=None, link=None, cls=""):
    lnk = f'<a class="link" href="{link}" target="_blank" rel="noopener">{link_label}{I["pfeil"]}</a>' if link else ""
    return f"""<div class="embed {cls} rv" data-embed="{src}" data-title="{title}">
  <div class="embed-ph">
    <p>{text}</p>
    <button class="btn btn-gold" type="button">{btn_label}{I["pfeil"]}</button>
    {lnk}
  </div>
</div>"""


# ------------------------------------------------------------------
# Seiten
# ------------------------------------------------------------------
LD = {
    "@context": "https://schema.org", "@type": "AutoDealer", "name": "Bruns Automobile",
    "legalName": FIRMA, "url": BASE, "logo": BASE + "assets/img/logo.svg", "image": BASE + "assets/img/og-image.jpg",
    "telephone": "+49 451 581818", "faxNumber": "+49 451 581819", "email": MAIL, "foundingDate": str(GEGRUENDET),
    "address": {"@type": "PostalAddress", "streetAddress": "Geniner Straße 239", "postalCode": "23560",
                "addressLocality": "Lübeck", "addressRegion": "Schleswig-Holstein", "addressCountry": "DE"},
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                   "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                   "opens": "10:00", "closes": "17:00"}],
    "areaServed": ["Lübeck", "Ostholstein", "Herzogtum Lauenburg"], "sameAs": [IG, FB],
}

USPS = [
    ("motor", "Über 30 Jahre Erfahrung", f"Etablierter Familienbetrieb in Lübeck seit {GEGRUENDET}. Persönliche Beratung auf Augenhöhe."),
    ("schild", "Geprüfte Qualität", "Gründlicher Werkstattcheck für jedes Fahrzeug vor der Übergabe."),
    ("euro", "Fairer Ankauf und Inzahlungnahme", "Schnelle, marktgerechte Bewertung und unkomplizierte Auszahlung."),
    ("kennz", "Finanzierung und Zulassung", "Maßgeschneiderte Finanzierungsangebote und kompletter Zulassungsservice aus einer Hand."),
]


def home():
    jahre = int(TODAY[:4]) - GEGRUENDET
    return f"""<section class="hero">
  <div class="hero-media">
    <video muted loop playsinline preload="metadata" autoplay poster="{r('assets/img/hero-1920.webp')}" aria-hidden="true">
      <source src="{r('assets/video/hero.webm')}" type="video/webm">
      <source src="{r('assets/video/hero.mp4')}" type="video/mp4">
    </video>
  </div>
  <button class="hero-pause" type="button" aria-pressed="false" hidden>{I["pause"]}<span>Video anhalten</span></button>
  <div class="wrap hero-in">
    <div class="rv">{plate("HL", "BA 1992")}</div>
    {eyebrow("Gebrauchtwagen und Autoankauf in Lübeck", "rv rv-d1")}
    <h1 class="rv rv-d2">Geprüfte Gebrauchte. <em>Fairer Ankauf.</em></h1>
    <p class="lead rv rv-d3">Seit {GEGRUENDET} steht Bruns Automobile für faire Konditionen, transparente Beratung und geprüfte Fahrzeuge im Raum Lübeck. Inhabergeführt, mit kurzen Wegen an der Geniner Straße.</p>
    <div class="btn-row rv rv-d4">
      {btn(r('fahrzeuge/'), "Fahrzeuge ansehen")}
      {btn(r('ankauf/'), "Auto verkaufen", "ghost")}
    </div>
    <div class="dash rv rv-d4">
      <div><strong>Seit {GEGRUENDET}</strong><span>Familienbetrieb im Lübecker Süden</span></div>
      <div data-open data-state="closed"><strong>Mo bis Fr 10 bis 17</strong><span><i class="lamp-dot" aria-hidden="true"></i><span data-open-text>Öffnungszeiten</span></span></div>
      <div><strong><a href="{TEL_HREF}">{TEL}</a></strong><span>Beratung, Probefahrt, Bewertung</span></div>
    </div>
  </div>
</section>

<div class="lane" aria-hidden="true"></div>

<section class="sec sec-light">
  <div class="wrap split">
    <div class="prose">
      {eyebrow("Willkommen")}
      <h2 class="rv rv-d1">Hanseatisch verlässlich. <em>Unkompliziert.</em></h2>
      <p class="lead rv rv-d2">Als inhabergeführter Familienbetrieb verbinden wir hanseatische Verlässlichkeit mit unkomplizierter Abwicklung, egal ob Sie ein Fahrzeug suchen oder Ihren Gebrauchten verkaufen möchten.</p>
      <p class="rv rv-d3">Wir führen gepflegte Fahrzeuge unterschiedlichster Preisklassen: den wendigen Kleinwagen für den Stadtverkehr, den sparsamen Kombi für Pendler nach Hamburg oder das geräumige Familien-SUV. Jedes Fahrzeug wird vor dem Verkauf sorgfältig geprüft und mit transparenter Historie übergeben.</p>
      <div class="btn-row rv rv-d4">{btn(r('fahrzeuge/'), "Zum Bestand")}{btn(r('ueber-uns/'), "Über uns", "ghost")}</div>
    </div>
    <figure class="split-media screen rv">{img("suv-reihe", "Reihe gepflegter weißer SUVs auf dem Hof von Bruns Automobile", "(min-width: 860px) 50vw, 100vw")}</figure>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div>
        {eyebrow("Das macht uns aus")}
        <h2 class="rv rv-d1">Alle Leuchten an. <em>Startklar.</em></h2>
      </div>
    </div>
    {lamps(USPS)}
  </div>
</section>

{brands_band()}

<section class="sec sec-panel">
  <div class="wrap">
    <div class="gauges">
      <figure class="gauge rv" data-gauge data-value="{jahre}" data-max="40" data-suffix="">
        {gauge_svg("jahre", str(jahre), "Jahre")}
        <figcaption>Im Automobilhandel<small>seit {GEGRUENDET} in Lübeck</small></figcaption>
      </figure>
      <figure class="gauge rv rv-d1" data-odo>
        <div style-free class="odo-wrap">{odometer(str(GEGRUENDET))}</div>
        <figcaption>Gegründet<small>als Familienbetrieb an der Geniner Straße</small></figcaption>
      </figure>
      <figure class="gauge rv rv-d2">
        <span class="sign-p" aria-hidden="true">P</span>
        <figcaption>Kundenparkplätze auf dem Hof<small>verkehrsgünstig über die A1 und A20</small></figcaption>
      </figure>
    </div>
  </div>
</section>

<div class="lane" aria-hidden="true"></div>

<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div>
        {eyebrow("Sie möchten Ihr Auto verkaufen?")}
        <h2 class="rv rv-d1">Verkaufen in <em>drei Gängen.</em></h2>
        <p class="lead rv rv-d2">Keine zeitraubenden Privatinserate, keine unsicheren Preisverhandlungen. Wir kaufen Fahrzeuge aller gängigen Marken zu fairen Konditionen an.</p>
      </div>
      <div class="rv">{btn(r('ankauf/'), "Fahrzeug bewerten lassen")}</div>
    </div>
    {gearbox()}
  </div>
</section>

<section class="sec sec-light">
  <div class="wrap split">
    <figure class="split-media rv">{img("einfahrt", "Einfahrt zum Hof von Bruns Automobile an der Geniner Straße mit Fahnen und Firmenschild", "(min-width: 860px) 50vw, 100vw")}</figure>
    <div class="prose">
      {eyebrow("Lübeck, Ostholstein, Herzogtum Lauenburg")}
      <h2 class="rv rv-d1">Ihr Gebrauchtwagenhändler <em>im Norden.</em></h2>
      <p class="rv rv-d2">Seit über drei Jahrzehnten ist Bruns Automobile eine feste Anlaufstelle für zuverlässige Gebrauchtfahrzeuge. Bei uns sprechen Sie direkt mit den Entscheidungsträgern vor Ort.</p>
      <ul class="rv rv-d3">
        <li>Inzahlungnahme Ihres bisherigen Wagens beim Kauf</li>
        <li>Finanzierung über Partnerbanken, auf Wunsch ohne Anzahlung</li>
        <li>Gebrauchtwagengarantie und Zulassungsservice</li>
      </ul>
      <div class="btn-row rv rv-d4">{btn(r('service/'), "Unser Service")}</div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">{hu_planer()}</div>
</section>
""" + cta("Probefahrt oder Bewertung?", "Rufen Sie uns an, schreiben Sie per WhatsApp oder kommen Sie vorbei. Montag bis Freitag von 10 bis 17&nbsp;Uhr, samstags nach Vereinbarung.")


def fahrzeuge():
    return phero("Fahrzeuge", "Unser aktueller Bestand", "Geprüfte Gebrauchtwagen <em>in Lübeck.</em>",
                 "Jedes Auto in unserem Bestand wird vor dem Verkauf sorgfältig technisch geprüft, professionell aufbereitet und mit nachvollziehbarer Historie übergeben. Besuchen Sie uns für eine persönliche Besichtigung und Probefahrt.",
                 "volvo-reihe", "Reihe von Fahrzeugen auf dem Hof, vorne ein roter Volvo-Kombi") + f"""
<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div>
        {eyebrow("Live aus der Fahrzeugbörse")}
        <h2 class="rv rv-d1">Unser <em>Gebrauchtwagenangebot.</em></h2>
        <p class="lead rv rv-d2">Unser Bestand wechselt regelmäßig. Hier sehen Sie, was gerade auf dem Hof steht.</p>
      </div>
    </div>
    {embed(MOBILE_EMBED, "Fahrzeugbestand von Bruns Automobile bei mobile.de",
           "Unseren Bestand pflegen wir bei mobile.de. Mit dem Klick auf „Bestand laden“ wird die Fahrzeugliste von mobile.de eingebunden. Dabei werden Daten wie Ihre IP-Adresse an die mobile.de GmbH übertragen. Mehr dazu in der <a class='link' href='" + r('datenschutz/') + "#mobile'>Datenschutzerklärung</a>.",
           "Bestand laden", "Direkt bei mobile.de öffnen", MOBILE_LINK)}
    <p class="small rv" style-free>Auch auf <a class="link" href="{AS24}" target="_blank" rel="noopener">AutoScout24{I["pfeil"]}</a></p>
  </div>
</section>

<div class="lane" aria-hidden="true"></div>

<section class="sec sec-light">
  <div class="wrap split top">
    <div class="prose">
      {eyebrow("Wunschfahrzeug nicht dabei?")}
      <h2 class="rv rv-d1">Wir suchen <em>für Sie.</em></h2>
      <p class="rv rv-d2">Sollte Ihr Wunschmodell aktuell nicht aufgeführt sein, sprechen Sie uns an. Wir unterstützen Sie gezielt bei der Suche.</p>
      <ul class="rv rv-d3">
        <li><strong>Fahrzeuginzahlungnahme:</strong> Wir verrechnen den fairen Marktwert Ihres Altfahrzeugs transparent mit Ihrem Neukauf.</li>
        <li><strong>Finanzierung nach Maß:</strong> flexible Laufzeiten und Monatsraten, die zu Ihrem Budget passen.</li>
      </ul>
    </div>
    {netlify_form("suchauftrag", "Suchauftrag", [
        field("wunsch", "Marke und Modell", req=True, full=True, ph="z. B. VW Golf Variant"),
        field("budget", "Budget bis (€)", "number", extra=' min="0" step="500" inputmode="numeric"'),
        field("ez", "Erstzulassung ab (Jahr)", "number", extra=' min="1990" max="2030" inputmode="numeric"'),
        field("km", "Kilometer bis", "number", extra=' min="0" step="5000" inputmode="numeric"'),
        field("getriebe", "Getriebe", options=["egal", "Schaltgetriebe", "Automatik"]),
        field("name", "Name", req=True, extra=' autocomplete="name"'),
        field("telefon", "Telefon", "tel", extra=' autocomplete="tel"'),
        field("email", "E-Mail", "email", req=True, full=True, extra=' autocomplete="email"'),
        field("nachricht", "Weitere Wünsche", "textarea", full=True),
    ], "Suchauftrag senden")}
  </div>
</section>
""" + cta("Lieber persönlich?", "Kommen Sie für eine Besichtigung und Probefahrt an die Geniner Straße 239. Wir freuen uns auf Sie.")


def ankauf():
    faq = [
        ("Wie ermitteln Sie den Wert meines Fahrzeugs?",
         "Wir bewerten Ihr Auto transparent auf Basis aktueller Marktdaten (DAT) sowie des tatsächlichen Pflege- und Erhaltungszustands. Dabei fließen Ausstattungsmerkmale, Historie und anstehende Wartungen fair in das Angebot ein."),
        ("Muss ich mein Fahrzeug vor dem Verkauf abmelden?",
         "Nein, das übernehmen wir vollständig und kostenfrei für Sie direkt bei der Zulassungsstelle in Lübeck. Sie erhalten von uns umgehend den offiziellen Abmeldenachweis für Ihre Kfz-Versicherung und die Kfz-Steuer."),
        ("Kann ich ein finanziertes oder geleastes Fahrzeug verkaufen?",
         "Ja. Wir fordern den aktuellen Ablösebetrag bei Ihrer Bank an, lösen den Vertrag direkt ab und zahlen Ihnen den Differenzbetrag sofort aus."),
        ("Welche Unterlagen muss ich zur Bewertung mitbringen?",
         "Bitte bringen Sie die Zulassungsbescheinigung Teil I und II (Fahrzeugschein und Fahrzeugbrief), das Serviceheft inklusive der letzten TÜV-Berichte sowie alle vorhandenen Fahrzeugschlüssel mit."),
    ]
    faq_html = "".join(f"<details class=\"rv\"><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in faq)
    cards = [
        ("lupe", "Kostenlose Wertermittlung", "Faire Begutachtung direkt vor Ort an der Geniner Straße."),
        ("euro", "Sofortige Zahlung", "Schnelle und sichere Banküberweisung ohne Verzögerung."),
        ("dokument", "Kostenloser Abmeldeservice", "Wir übernehmen die Abmeldung bei der Zulassungsstelle inklusive Abmeldebestätigung für Ihre Versicherung."),
        ("bank", "Ablöse bestehender Kredite", "Ihr Fahrzeug ist noch finanziert oder geleast? Wir wickeln den Ablöseprozess direkt mit der Bank ab."),
    ]
    jahr = int(TODAY[:4])
    return phero("Ankauf", "Autoankauf in Lübeck", "Wir kaufen <em>Ihr Auto.</em>",
                 "Sie möchten Ihren Gebrauchtwagen verkaufen, ohne sich mit zeitraubenden Privatinseraten oder unzuverlässigen Anfragen herumzuschlagen? Wir kaufen Gebrauchtwagen aller Marken zu marktgerechten Konditionen an.",
                 "ankauf", "Firmenschild von Bruns Automobile mit dem Schriftzug Wir kaufen dein Auto") + f"""
<section class="sec">
  <div class="wrap">
    {lamps(cards)}
  </div>
</section>

<div class="lane" aria-hidden="true"></div>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div>
      {eyebrow("So einfach geht's")}
      <h2 class="rv rv-d1">Schnell, fair <em>und verbindlich.</em></h2>
    </div></div>
    {gearbox()}
  </div>
</section>

<section class="sec sec-light" id="bewerten">
  <div class="wrap split top">
    <div class="prose">
      {eyebrow("Fahrzeug bewerten lassen")}
      <h2 class="rv rv-d1">Unverbindlich <em>anfragen.</em></h2>
      <p class="rv rv-d2">Je genauer Ihre Angaben, desto besser können wir Ihr Fahrzeug vorab einschätzen. Das verbindliche Angebot erhalten Sie nach der Begutachtung vor Ort.</p>
      <p class="rv rv-d3">Fotos Ihres Fahrzeugs schicken Sie uns am einfachsten per WhatsApp an <a class="link" href="{WA}" target="_blank" rel="noopener">{WA_NR}</a>.</p>
      <div class="faq">{faq_html}</div>
    </div>
    {netlify_form("ankauf", "Ihr Fahrzeug", [
        field("marke", "Marke", req=True, ph="z. B. Škoda"),
        field("modell", "Modell", req=True, ph="z. B. Octavia Combi"),
        field("erstzulassung", "Erstzulassung (Jahr)", "number", req=True, extra=f' min="1970" max="{jahr}" inputmode="numeric"'),
        field("kilometer", "Kilometerstand", "number", req=True, extra=' min="0" step="1" inputmode="numeric"'),
        field("kraftstoff", "Kraftstoff", options=["Benzin", "Diesel", "Hybrid", "Elektro", "Gas (LPG/CNG)", "Sonstiges"]),
        field("getriebe", "Getriebe", options=["Schaltgetriebe", "Automatik"]),
        field("unfall", "Unfallfrei?", options=["ja", "nein", "weiß nicht"]),
        field("hu", "HU gültig bis (Monat/Jahr)", ph="z. B. 08/2027"),
        field("name", "Name", req=True, extra=' autocomplete="name"'),
        field("telefon", "Telefon", "tel", req=True, extra=' autocomplete="tel"'),
        field("email", "E-Mail", "email", full=True, extra=' autocomplete="email"'),
        field("nachricht", "Ausstattung, Zustand, Wünsche", "textarea", full=True),
    ], "Bewertung anfragen")}
  </div>
</section>
""" + cta("Lieber gleich vorbeikommen?", "Bringen Sie Ihr Fahrzeug zur kostenlosen Bewertung an die Geniner Straße 239. Am besten vorher kurz anrufen.")


def service():
    rund = [
        ("schild", "Gebrauchtwagengarantie", "Zuverlässiger Schutz für ein sicheres Fahrgefühl nach dem Kauf."),
        ("kennz", "Zulassungsservice", "Auf Wunsch erledigen wir Anmeldung, Ummeldung und Kennzeichenbeschaffung für Sie."),
        ("schluessel", "Fahrzeugübergabe", "Frisch aufbereitet, technisch geprüft und startklar für die Straße."),
    ]
    cards = "".join(f"""<article class="card rv rv-d{i + 1}"><span class="card-ico">{I[ic]}</span><h3>{t}</h3><p>{p}</p></article>"""
                    for i, (ic, t, p) in enumerate(rund))
    return phero("Service", "Unser Service", "Ankauf, Finanzierung, <em>Abwicklung.</em>",
                 "Ob Sie Ihr aktuelles Fahrzeug verkaufen möchten, ein neues Modell suchen oder eine maßgeschneiderte Finanzierung wünschen: Bei Bruns Automobile begleiten wir Sie transparent von der ersten Bewertung bis zur Schlüsselübergabe.",
                 "hof-buero", "Hof von Bruns Automobile mit Büro und geparkten Fahrzeugen") + f"""
<section class="sec sec-light">
  <div class="wrap split">
    <div class="prose">
      {eyebrow("Flexible Finanzierungslösungen")}
      <h2 class="rv rv-d1">Planbar <em>zum Wunschauto.</em></h2>
      <p class="rv rv-d2">Der Weg zu Ihrem Wunschfahrzeug muss finanziell planbar bleiben. Über unsere Partnerbanken bieten wir Ihnen maßgeschneiderte Finanzierungsmodelle: mit flexiblen Laufzeiten, fairen Zinssätzen und auf Wunsch auch ohne Anzahlung.</p>
      <p class="rv rv-d3">Gerne rechnen wir verschiedene Optionen unverbindlich für Sie durch.</p>
      <div class="btn-row rv rv-d4">{btn(r('kontakt/'), "Finanzierung anfragen")}</div>
    </div>
    <div class="prose">
      {eyebrow("Fahrzeuginzahlungnahme")}
      <h2 class="rv rv-d1">Alt gegen <em>neu.</em></h2>
      <p class="rv rv-d2">Sie möchten beim Kauf direkt Ihren bisherigen Wagen abgeben? Wir verrechnen den fairen Marktwert Ihres Altfahrzeugs transparent mit Ihrem Neukauf.</p>
      <div class="btn-row rv rv-d3">{btn(r('ankauf/'), "Zum Autoankauf", "ghost")}</div>
    </div>
  </div>
</section>

<div class="lane lane-light" aria-hidden="true"></div>

<section class="sec sec-light">
  <div class="wrap">
    <div class="sec-head"><div>
      {eyebrow("Rundum versorgt")}
      <h2 class="rv rv-d1">Bis zur <em>Schlüsselübergabe.</em></h2>
    </div></div>
    <div class="cards">{cards}</div>
  </div>
</section>

<section class="sec" id="hu">
  <div class="wrap">{hu_planer()}</div>
</section>
""" + cta("Fragen zum Service?", "Wir beraten Sie gern persönlich, am Telefon oder per WhatsApp.")


def ueber():
    road = [
        ("1966", "Der Anfang bei Opel", "Stephan Bruns verschreibt sich der Marke Opel und ist bis 1991 Vertriebsleiter eines Lübecker Opel-Vertragshändlers: 25 Jahre für die Marke Opel und ihre Kunden."),
        (str(GEGRUENDET), "Gründung in Lübeck", "Der Familienbetrieb entsteht. Seitdem kennt man uns in und um Lübeck als Partner für den An- und Verkauf von Gebrauchtwagen."),
        ("2013", "Die nächste Generation", "Christian Bruns übernimmt die Geschäftsführung des väterlichen Betriebs."),
        ("Heute", f"Inhaber {INHABER}", "Wir führen den Betrieb mit der gleichen Leidenschaft und frischem Blick weiter. Mit über 30 Jahren gewachsener Erfahrung im Automobilhandel."),
    ]
    road_html = "".join(f"""<div class="km rv"><span class="km-year">{y}</span><h3>{t}</h3><p>{p}</p></div>""" for y, t, p in road)
    werte = [
        ("hand", "Hanseatisch ehrlich", "Was wir zusagen, gilt. Transparente Fahrzeughistorien und nachvollziehbare Bewertungen gehören bei uns zum Standard."),
        ("schild", "Geprüfte Qualität", "Wir verkaufen nur Fahrzeuge, hinter deren Zustand wir selbst stehen können: gründlich geprüft und sorgfältig aufbereitet."),
        ("tel", "Persönlicher Service", "Kein anonymes Callcenter, keine langen Wartezeiten. Kurze Wege und feste Ansprechpartner direkt an der Geniner Straße."),
    ]
    cards = "".join(f"""<article class="card rv rv-d{i + 1}"><span class="card-ico">{I[ic]}</span><h3>{t}</h3><p>{p}</p></article>"""
                    for i, (ic, t, p) in enumerate(werte))
    return phero("Über uns", "Familiengeführt seit 1992", "Aus Tradition verlässlich. <em>Mit modernem Anspruch.</em>",
                 "Autokauf und Autoverkauf sind Vertrauenssache. Seit über drei Jahrzehnten steht Bruns Automobile im Lübecker Süden für partnerschaftliche Beratung, transparente Prozesse und Fahrzeuge, auf die Verlass ist.",
                 "buero", "Büro von Bruns Automobile mit Öffnungszeiten-Schild neben der Eingangstür") + f"""
<section class="sec sec-light">
  <div class="wrap split">
    <div class="prose">
      {eyebrow("Tradition trifft Zukunft")}
      <h2 class="rv rv-d1">Klare Worte <em>statt Händlerjargon.</em></h2>
      <p class="rv rv-d2">Gegründet im Jahr {GEGRUENDET}, blicken wir auf über 30 Jahre gewachsene Erfahrung im Automobilhandel zurück. Was als familiengeführter Betrieb begann, führen wir heute mit der gleichen Leidenschaft und frischem Blick in die nächste Generation.</p>
      <p class="rv rv-d3">Egal, ob Sie Ihren ersten Wagen suchen, ein zuverlässiges Familienfahrzeug benötigen oder Ihr aktuelles Auto fair verkaufen möchten: Bei uns sprechen Sie direkt mit den Entscheidungsträgern vor Ort.</p>
    </div>
    <figure class="split-media screen rv">{img("tor", "Einfahrt unter dem Firmenschild Autohandel, Fahrzeugpflege, KfZ-Werkstatt", "(min-width: 860px) 50vw, 100vw")}</figure>
  </div>
</section>

<section class="sec">
  <div class="wrap split">
    <div>
      {eyebrow("Unsere Strecke")}
      <h2 class="rv rv-d1">Kilometer <em>für Kilometer.</em></h2>
      <p class="lead rv rv-d2">Von der Marke Opel zum eigenen Familienbetrieb in Lübeck.</p>
    </div>
    <div class="road">{road_html}</div>
  </div>
</section>

<div class="lane" aria-hidden="true"></div>

<section class="sec sec-light">
  <div class="wrap">
    <div class="sec-head"><div>
      {eyebrow("Dafür stehen wir")}
      <h2 class="rv rv-d1">Drei Dinge, <em>auf die Sie zählen können.</em></h2>
    </div></div>
    <div class="cards">{cards}</div>
  </div>
</section>
""" + cta("Lernen Sie uns kennen.", "Kommen Sie vorbei, zur Beratung und zur Probefahrt. Kundenparkplätze stehen direkt auf dem Hof zur Verfügung.")


def kontakt():
    return phero("Kontakt", "Kontakt und Anfahrt", "Wir freuen uns <em>auf Ihren Besuch.</em>",
                 "Sie haben Fragen zu einem Fahrzeug, möchten eine Probefahrt vereinbaren oder Ihr Auto zur Bewertung vorbeibringen? Nehmen Sie direkt Kontakt zu uns auf oder besuchen Sie uns im Lübecker Süden.") + f"""
<section class="sec">
  <div class="wrap split top">
    <div>
      {eyebrow("So erreichen Sie uns")}
      <div class="rv rv-d1">{contact_list()}</div>
      <h3 class="hours-title rv rv-d2">Öffnungszeiten</h3>
      <p class="status rv rv-d2" data-open data-state="closed"><span data-open-text>Öffnungszeiten</span></p>
      <div class="rv rv-d3">{hours_html()}</div>
    </div>
    {netlify_form("kontakt", "Nachricht senden", [
        field("name", "Name", req=True, extra=' autocomplete="name"'),
        field("telefon", "Telefon", "tel", extra=' autocomplete="tel"'),
        field("email", "E-Mail", "email", req=True, full=True, extra=' autocomplete="email"'),
        field("anliegen", "Anliegen", full=True, options=["Fahrzeuganfrage", "Probefahrt", "Autoankauf und Bewertung", "Finanzierung", "Zulassung", "Sonstiges"]),
        field("nachricht", "Nachricht", "textarea", req=True, full=True),
    ], "Nachricht senden")}
  </div>
</section>

<section class="sec sec-light">
  <div class="wrap split">
    <div class="prose">
      {eyebrow("Anfahrt")}
      <h2 class="rv rv-d1">Geniner Straße <em>239.</em></h2>
      <p class="rv rv-d2">Unser Betriebsgelände ist verkehrsgünstig angebunden und bequem über die A1 und die A20 erreichbar. Kundenparkplätze stehen direkt auf dem Hof zur Verfügung.</p>
      <div class="btn-row rv rv-d3">{btn(ROUTE, "Route planen", icon="route", ext=True)}</div>
    </div>
    {embed(MAP_EMBED, "Karte: Bruns Automobile, Geniner Straße 239, Lübeck",
           "Mit dem Klick auf „Karte laden“ wird Google Maps eingebunden. Dabei werden Daten wie Ihre IP-Adresse an Google übertragen. Mehr dazu in der <a class='link' href='" + r('datenschutz/') + "#maps'>Datenschutzerklärung</a>.",
           "Karte laden", cls="map")}
  </div>
</section>
"""


def danke():
    return f"""<section class="phero">
  <div class="wrap">
    {eyebrow("Gesendet", "rv")}
    <h1 class="rv rv-d1">Danke, <em>ist angekommen.</em></h1>
    <p class="lead rv rv-d2">Wir melden uns in der Regel am nächsten Werktag. Eilt es? Rufen Sie uns an: <a class="link" href="{TEL_HREF}">{TEL}</a></p>
    <div class="btn-row rv rv-d3">{btn(r(''), "Zur Startseite")}{btn(r('fahrzeuge/'), "Fahrzeuge ansehen", "ghost")}</div>
  </div>
</section>
"""


def impressum():
    return f"""<section class="phero"><div class="wrap">
  {eyebrow("Rechtliches", "rv")}<h1 class="rv rv-d1">Impressum</h1></div></section>
<section class="sec sec-light"><div class="wrap legal">
  <h2>Angaben gemäß § 5 DDG</h2>
  <p>{FIRMA}<br>Inhaber: {INHABER}<br>{STRASSE}<br>{ORT}</p>
  <h2>Kontakt</h2>
  <p>Telefon: <a href="{TEL_HREF}">{TEL}</a><br>Telefax: {FAX}<br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
  <h2>Registereintrag</h2>
  <p>Eingetragen im Handelsregister.<br>Registergericht: {REGISTER}</p>
  <h2>Umsatzsteuer</h2>
  <p>Umsatzsteuer-Identifikationsnummer gemäß § 27&nbsp;a Umsatzsteuergesetz: {USTID}</p>
  <h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
  <p>{INHABER}<br>{STRASSE}<br>{ORT}</p>
  <h2>Verbraucherstreitbeilegung</h2>
  <p>Wir sind zur Teilnahme an einem Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle im Sinne des Verbraucherstreitbeilegungsgesetzes weder verpflichtet noch bereit.</p>
  <h2>Bild- und Videonachweis</h2>
  <p>Alle Fotos: {FIRMA}, Aufnahmen vom eigenen Betriebsgelände. Einige Fotos wurden mit KI-Unterstützung hochskaliert, der Inhalt ist unverändert. Das Video auf der Startseite ist aus einem dieser Fotos mit KI animiert (Higgsfield, Modell Kling).</p>
</div></section>
"""


def datenschutz():
    return f"""<section class="phero"><div class="wrap">
  {eyebrow("Rechtliches", "rv")}<h1 class="rv rv-d1">Datenschutz&shy;erklärung</h1></div></section>
<section class="sec sec-light"><div class="wrap legal">
  <h2>Auf einen Blick</h2>
  <p>Diese Website setzt keine Cookies und verwendet keine Analyse-, Tracking- oder Werbedienste. Schriften, Bilder und Videos liegen auf unserem eigenen Webspace. Die Fahrzeugbörse von mobile.de und die Karte von Google Maps werden erst geladen, wenn Sie das ausdrücklich per Klick möchten.</p>

  <h2>Verantwortlicher</h2>
  <p>{FIRMA}, Inhaber {INHABER}<br>{STRASSE}, {ORT}<br>Telefon: {TEL}<br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>

  <h2>Hosting und Server-Logfiles</h2>
  <p>Diese Website wird bei Netlify, Inc. (USA) gehostet. Beim Aufruf verarbeitet Netlify technisch notwendige Daten (IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Referrer, Browser und Betriebssystem), um die Seiten auszuliefern und vor Angriffen zu schützen. Rechtsgrundlage ist Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;f DSGVO; unser berechtigtes Interesse liegt im sicheren und stabilen Betrieb der Website. Netlify ist nach dem EU-US Data Privacy Framework zertifiziert; mit Netlify besteht ein Vertrag zur Auftragsverarbeitung nach Art.&nbsp;28 DSGVO.</p>

  <h2>Kontakt-, Ankauf- und Suchformulare</h2>
  <p>Wenn Sie uns über ein Formular schreiben, verarbeiten wir Ihre Angaben (zum Beispiel Name, Telefonnummer, E-Mail-Adresse, Fahrzeugdaten und Nachricht), um Ihre Anfrage zu beantworten. Die Formulare werden über den Formulardienst unseres Hosters Netlify übermittelt und dort gespeichert, bis wir sie löschen; wir erhalten eine Benachrichtigung per E-Mail. Rechtsgrundlage ist Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;b DSGVO, soweit Ihre Anfrage auf einen Vertrag abzielt, im Übrigen Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;f DSGVO. Wir löschen Ihre Angaben, sobald sie nicht mehr benötigt werden, sofern keine gesetzlichen Aufbewahrungspflichten bestehen.</p>

  <h2>Kontakt per Telefon, E-Mail und WhatsApp</h2>
  <p>Rufen Sie uns an oder schreiben Sie uns eine E-Mail, verarbeiten wir Ihre Angaben zur Bearbeitung Ihres Anliegens (Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;b und f DSGVO). Der WhatsApp-Link öffnet den Dienst der WhatsApp Ireland Limited, 4 Grand Canal Square, Dublin&nbsp;2, Irland. Erst wenn Sie uns darüber schreiben, werden Daten an WhatsApp übertragen; dort gelten die Datenschutzhinweise von WhatsApp.</p>

  <h2 id="mobile">Fahrzeugbörse mobile.de (nur nach Klick)</h2>
  <p>Auf der Seite „Fahrzeuge“ können Sie unseren aktuellen Bestand von mobile.de einblenden. Die Einbindung wird erst geladen, wenn Sie auf „Bestand laden“ klicken. Danach werden Daten wie Ihre IP-Adresse an die mobile.de GmbH, Dernburgstraße&nbsp;50, 14057 Berlin, übertragen; mobile.de kann dabei Cookies setzen. Rechtsgrundlage ist Ihre Einwilligung nach Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;a DSGVO und § 25 Abs.&nbsp;1 TDDDG. Sie können die Einwilligung widerrufen, indem Sie die Seite neu laden; die Einbindung wird dann nicht erneut geladen.</p>

  <h2 id="maps">Google Maps (nur nach Klick)</h2>
  <p>Auf der Kontaktseite können Sie eine Karte von Google Maps einblenden. Sie wird erst geladen, wenn Sie auf „Karte laden“ klicken. Danach werden Daten wie Ihre IP-Adresse an die Google Ireland Limited, Gordon House, Barrow Street, Dublin&nbsp;4, Irland, übermittelt; dabei kann Google Cookies setzen und Daten in die USA übertragen. Rechtsgrundlage ist Ihre Einwilligung nach Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;a DSGVO und § 25 Abs.&nbsp;1 TDDDG, widerrufbar durch Neuladen der Seite. Der Link „Route planen“ öffnet Google Maps in einem neuen Fenster.</p>

  <h2>HU-Planer</h2>
  <p>Der HU-Planer rechnet ausschließlich in Ihrem Browser. Ihre Eingaben werden nicht an uns oder Dritte übertragen und nicht gespeichert. Die Kalender-Erinnerung ist eine Datei, die Sie selbst herunterladen.</p>

  <h2>Links zu Instagram, Facebook und AutoScout24</h2>
  <p>Wir verlinken auf unsere Profile bei Instagram und Facebook (Meta Platforms Ireland Ltd.) und auf AutoScout24. Es handelt sich um einfache Links, nicht um eingebundene Plugins: Daten werden erst übertragen, wenn Sie einen Link anklicken.</p>

  <h2>Ihre Rechte</h2>
  <p>Sie haben das Recht auf Auskunft (Art.&nbsp;15 DSGVO), Berichtigung (Art.&nbsp;16), Löschung (Art.&nbsp;17), Einschränkung der Verarbeitung (Art.&nbsp;18), Datenübertragbarkeit (Art.&nbsp;20) und Widerspruch (Art.&nbsp;21 DSGVO). Eine erteilte Einwilligung können Sie jederzeit widerrufen (Art.&nbsp;7 Abs.&nbsp;3 DSGVO). Außerdem können Sie sich bei einer Datenschutz-Aufsichtsbehörde beschweren, zum Beispiel beim Unabhängigen Landeszentrum für Datenschutz Schleswig-Holstein (ULD).</p>
  <p><small>Stand: Dezember 2026</small></p>
</div></section>
"""


def nf():
    return f"""<section class="nf">
  <div>
    {plate("HL", "404")}
    {eyebrow("Fehler 404", "rv")}
    <h1 class="rv rv-d1">Hier sind Sie <em>falsch abgebogen.</em></h1>
    <p class="lead rv rv-d2">Diese Seite gibt es nicht (mehr). Bitte wenden: Hier geht es zurück auf die richtige Spur.</p>
    <div class="btn-row rv rv-d3">{btn(r(''), "Zur Startseite")}{btn(r('fahrzeuge/'), "Fahrzeuge", "ghost")}</div>
  </div>
</section>
"""


def build_pages():
    hero_pre = f'<link rel="preload" as="image" href="{"assets/img/hero-1920.webp"}" media="(min-width: 961px)">\n'
    page("index.html", "", "Gebrauchtwagen und Autoankauf in Lübeck",
         "Bruns Automobile in Lübeck: geprüfte Gebrauchtwagen, fairer Autoankauf mit Sofortzahlung, Finanzierung und Zulassung. Familienbetrieb seit 1992 an der Geniner Straße.",
         home, ld=LD, preload=hero_pre)
    page("fahrzeuge/index.html", "fahrzeuge/", "Gebrauchtwagen in Lübeck",
         "Geprüfte Gebrauchtwagen bei Bruns Automobile in Lübeck: aktueller Bestand, Suchauftrag, Inzahlungnahme und Finanzierung. Probefahrt an der Geniner Straße.",
         fahrzeuge)
    page("ankauf/index.html", "ankauf/", "Autoankauf in Lübeck",
         "Auto verkaufen in Lübeck: kostenlose Wertermittlung, sofortige Zahlung, kostenlose Abmeldung und Ablöse bestehender Kredite. Jetzt Bewertung anfragen.",
         ankauf)
    page("service/index.html", "service/", "Service: Finanzierung, Garantie, Zulassung",
         "Service bei Bruns Automobile: Finanzierung über Partnerbanken, Inzahlungnahme, Gebrauchtwagengarantie, Zulassungsservice und HU-Planer.",
         service)
    page("ueber-uns/index.html", "ueber-uns/", "Über uns: Familienbetrieb seit 1992",
         "Bruns Automobile: familiengeführter Gebrauchtwagenhandel im Lübecker Süden seit 1992. Hanseatisch ehrlich, geprüfte Qualität, persönlicher Service.",
         ueber)
    page("kontakt/index.html", "kontakt/", "Kontakt und Anfahrt",
         "Kontakt zu Bruns Automobile, Geniner Straße 239, 23560 Lübeck: Telefon 0451 581818, WhatsApp, E-Mail, Öffnungszeiten und Anfahrt.",
         kontakt)
    page("danke/index.html", None, "Danke für Ihre Nachricht", "Ihre Nachricht an Bruns Automobile ist angekommen.", danke, noindex=True)
    page("impressum/index.html", None, "Impressum", "Impressum von Bruns Automobile e.K., Inhaber Maximo Bruns, Geniner Straße 239, 23560 Lübeck.", impressum)
    page("datenschutz/index.html", None, "Datenschutz",
         "Datenschutzerklärung von Bruns Automobile: keine Cookies, kein Tracking, Fahrzeugbörse und Karte nur nach Klick.",
         datenschutz)
    page("404.html", None, "Seite nicht gefunden", "Diese Seite wurde nicht gefunden.", nf, noindex=True)


# ------------------------------------------------------------------
# Netlify-Dateien, SEO
# ------------------------------------------------------------------
INDEXABLE = ["", "fahrzeuge/", "ankauf/", "service/", "ueber-uns/", "kontakt/", "impressum/", "datenschutz/"]

REDIRECTS = """# Alte Adressen der bisherigen Website (TYPO3) → neue Seiten
/fahrzeuge/gebrauchtwagen-verkauf   /fahrzeuge/   301
/fahrzeuge/gebrauchtwagen-verkauf.html   /fahrzeuge/   301
/service   /service/   301
/service.html   /service/   301
/ueber-uns.html   /ueber-uns/   301
/kontakt-anfahrt   /kontakt/   301
/kontakt-anfahrt.html   /kontakt/   301
/impressum.html   /impressum/   301
/datenschutz.html   /datenschutz/   301
/index.html   /   301
/startseite   /   301
"""

HEADERS = """/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; media-src 'self'; font-src 'self'; style-src 'self'; script-src 'self' 'sha256-HASH'; frame-src https://home.mobile.de https://www.google.com; form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self'

/assets/*
  Cache-Control: public, max-age=2592000

/css/*
  Cache-Control: public, max-age=604800

/js/*
  Cache-Control: public, max-age=604800
"""


def sitemap():
    urls = "\n".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in INDEXABLE)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'


def headers_file():
    import base64
    import hashlib
    inline = "document.documentElement.classList.add('js')"
    h = base64.b64encode(hashlib.sha256(inline.encode()).digest()).decode()
    return HEADERS.replace("sha256-HASH", "sha256-" + h)


# ------------------------------------------------------------------
# Medien
# ------------------------------------------------------------------
def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def webp(src, name, crop=None):
    from PIL import Image
    im = Image.open(src).convert("RGB")
    if crop:
        im = im.crop(crop(im))
    out = SITE / "assets" / "img"
    for wdt, q in ((960, 74), (1920, 70)):
        w2 = min(wdt, im.width)
        im2 = im.resize((w2, round(im.height * w2 / im.width)), Image.LANCZOS)
        im2.save(out / f"{name}-{wdt}.webp", "WEBP", quality=q, method=6)


def media():
    from PIL import Image
    out = SITE / "assets" / "img"
    out.mkdir(parents=True, exist_ok=True)
    m = CACHE / "mirror"
    find = lambda pat: next(m.rglob(pat))
    hd = CACHE / "hd"
    webp(hd / "einfahrt.png", "einfahrt")
    webp(hd / "einfahrt.png", "hero")
    webp(hd / "ankauf.png", "ankauf")
    webp(hd / "tor.png", "tor")
    webp(hd / "suv-reihe.png", "suv-reihe")
    webp(find("csm_bruns-automobile-fahrzeuge-head_*.webp"), "volvo-reihe")
    webp(find("csm_bruns-automobile-service-head_*.webp"), "hof-buero")
    webp(find("csm_bruns-automobile-ueber-uns-head_*.webp"), "buero")
    webp(find("csm_bruns-automobile-start-neu_*.webp"), "panorama")
    # OG-Bild 1200×630 aus der Einfahrt, Logo-Streifen unten
    im = Image.open(hd / "einfahrt.png").convert("RGB")
    k = 1200 / im.width
    im = im.resize((1200, round(im.height * k)), Image.LANCZOS)
    top = max(0, (im.height - 630) // 2)
    im.crop((0, top, 1200, top + 630)).save(out / "og-image.jpg", "JPEG", quality=82, optimize=True, progressive=True)
    # Hero-Video: VP9 (WebM) + H.264 (MP4), stumm, 1280 breit
    vsrc = CACHE / "hd" / "hero.mp4"
    vdir = SITE / "assets" / "video"
    vdir.mkdir(parents=True, exist_ok=True)
    if vsrc.exists():
        vf = "scale=1280:-2,fps=25"
        run(["ffmpeg", "-y", "-i", str(vsrc), "-an", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "23",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(vdir / "hero.mp4")])
        run(["ffmpeg", "-y", "-i", str(vsrc), "-an", "-vf", vf, "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "35",
             "-row-mt", "1", "-deadline", "good", "-cpu-used", "2", str(vdir / "hero.webm")])
        run(["ffmpeg", "-y", "-i", str(vsrc), "-vframes", "1", "-vf", "scale=1920:-2", str(CACHE / "hd" / "hero-poster.png")])
        webp(CACHE / "hd" / "hero-poster.png", "hero")


def icons():
    from PIL import Image, ImageDraw
    gold = "#c9a45c"
    # Favicon: „B" aus dem Logo in Gold auf Asphalt
    src = next((CACHE / "mirror").rglob("bruns-automobile-logo-neu.webp"))
    sys.path.insert(0, str(Path(__file__).parent))
    from trace_logo_einfarbig import trace
    tmp = CACHE / "b.svg"
    trace(src, tmp, gold, "b")
    b = tmp.read_text()
    vb = b.split('viewBox="')[1].split('"')[0].split()
    bw, bh = float(vb[2]), float(vb[3])
    s = 20 / max(bw, bh)
    path = b.split("<path")[1].split("/>")[0]
    fav = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0d1317"/>'
           f'<g transform="translate({16 - bw * s / 2:.2f} {16 - bh * s / 2:.2f}) scale({s:.5f})"><path{path}/></g></svg>\n')
    (SITE / "favicon.svg").write_text(fav, encoding="utf-8")
    # PNG-Icons über Chromium rendern
    pngs = [("favicon-32.png", 32), ("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)]
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          f"const svg=require('fs').readFileSync('{SITE / 'favicon.svg'}','utf8');"
          + "".join(f"{{const p=await b.newPage({{viewport:{{width:{n},height:{n}}}}});"
                    f"await p.setContent('<body style=\"margin:0\">'+svg.replace('<svg ','<svg width=\"{n}\" height=\"{n}\" ')+'</body>');"
                    f"await p.screenshot({{path:'{SITE / f}',omitBackground:true}});}}" for f, n in pngs)
          + "await b.close();})()")
    run(["node", "-e", js])
    manifest = {"name": "Bruns Automobile", "short_name": "Bruns", "start_url": "/", "display": "standalone",
                "background_color": "#0d1317", "theme_color": "#0d1317",
                "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    (SITE / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


def copy_kit():
    for sub, f in (("css", "autohaus.css"), ("js", "autohaus.js")):
        (SITE / sub).mkdir(parents=True, exist_ok=True)
        shutil.copy2(KIT / sub / f, SITE / sub / f)
    fd = SITE / "assets" / "fonts"
    fd.mkdir(parents=True, exist_ok=True)
    want = {
        "barlow-400.woff2": "barlow/files/barlow-latin-400-normal.woff2",
        "barlow-500.woff2": "barlow/files/barlow-latin-500-normal.woff2",
        "barlow-600.woff2": "barlow/files/barlow-latin-600-normal.woff2",
        "barlow-700.woff2": "barlow/files/barlow-latin-700-normal.woff2",
        "barlow-condensed-700-italic.woff2": "barlow-condensed/files/barlow-condensed-latin-700-italic.woff2",
        "barlow-condensed-800-italic.woff2": "barlow-condensed/files/barlow-condensed-latin-800-italic.woff2",
        "barlow-condensed-600-normal.woff2": "barlow-condensed/files/barlow-condensed-latin-600-normal.woff2",
    }
    for dst, src in want.items():
        if (FONTS_SRC / src).exists():
            shutil.copy2(FONTS_SRC / src, fd / dst)
        elif not (fd / dst).exists():
            raise SystemExit(f"Schrift fehlt: {src} (npm i @fontsource/barlow @fontsource/barlow-condensed)")


def zip_bauen(ziel):
    """Netlify Drop: index.html muss direkt im Hauptordner des ZIP liegen."""
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(SITE.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(SITE).as_posix())
    return ziel


if __name__ == "__main__":
    SITE.mkdir(parents=True, exist_ok=True)
    hell = (SITE / "assets" / "img" / "logo.svg").read_text(encoding="utf-8").replace("currentColor", "#fff")
    (SITE / "assets" / "img" / "logo-hell.svg").write_text(hell, encoding="utf-8")
    copy_kit()
    if "--ohne-medien" not in sys.argv:
        media()
        icons()
    build_pages()
    for path, html in PAGES.items():
        f = SITE / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html.replace(" style-free", ""), encoding="utf-8")
    (SITE / "_redirects").write_text(REDIRECTS, encoding="utf-8")
    (SITE / "_headers").write_text(headers_file(), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /danke/\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    total = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    print(f"{len(PAGES)} Seiten → {SITE}  ({total / 1e6:.2f} MB)")
    if "--zip" in sys.argv:
        z = zip_bauen(ROOT / "auslieferung" / "bruns-automobile-netlify.zip")
        print(f"ZIP {z.stat().st_size / 1e6:.2f} MB → {z}")
