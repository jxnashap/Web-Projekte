#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator: Physiotherapie Königstraße, Lübeck — Baukasten „Physio".

Fakten aus der Bildschirmaufnahme der bisherigen Website (Jimdo), die Jonas am
16.12.2026 geschickt hat (Startseite, Dienstleistungen, Team, Fußpflege,
Stellenangebote, Kontakt, Impressum, Datenschutz). Die Seite selbst ist für
die Arbeitsumgebung und die Asset-Bridge gesperrt (Cloudflare bei Jimdo).
Rezeptfristen: Heilmittel-Richtlinie § 15 (28 bzw. 14 Kalendertage).

Echte Fotos: Ausschnitte aus der Aufnahme (.preview-cache/physio/echt/), daher
klein; Originale beim Kunden anfordern. Therapie-Motive: KI-Symbolbilder
(.preview-cache/physio/ki/), im Impressum gekennzeichnet.

Aufruf (vom Repo-Root):
    python3 baukaesten/physio/generatoren/build_physio_koenigstrasse.py [--zip]
"""
import json
import math
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KIT = ROOT / "baukaesten" / "physio"
SITE = ROOT / "webseiten" / "physio-koenigstrasse"
CACHE = ROOT / ".preview-cache" / "physio"
BASE = "https://www.physiotherapiekönigstrasse.de/"
BASE_IDN = "https://www.xn--physiotherapieknigstrasse-dsc.de/"
TODAY = "2026-12-16"

# ------------------------------------------------------------------
# Fakten
# ------------------------------------------------------------------
NAME = "Physiotherapie Königstraße"
INHABER = "Maren Reinicke &amp; Lydia Fox"
STRASSE = "Königstraße&nbsp;97–99"
ORT = "23552&nbsp;Lübeck"
TEL = "0451&nbsp;704477"
TEL_HREF = "tel:+49451704477"
MOBIL = "0178&nbsp;1349927"
MOBIL_HREF = "tel:+491781349927"
MAIL = "physio97-99@gmx.de"
SEIT = 1998
ROUTE = "https://www.google.com/maps/dir/?api=1&destination=K%C3%B6nigstra%C3%9Fe+97%2C+23552+L%C3%BCbeck"
MAP_EMBED = "https://www.google.com/maps?q=K%C3%B6nigstra%C3%9Fe+97,+23552+L%C3%BCbeck&output=embed"

# Rezeption: (Label, JS-Wochentage, Zeitfenster)
REZEPTION = [
    ("Montag bis Donnerstag", "1,2,3,4", [("09:00", "12:00"), ("14:00", "18:00")]),
    ("Freitag", "5", [("09:00", "12:00")]),
]

NAV = [("leistungen/", "Leistungen"), ("praxis/", "Praxis"), ("team/", "Team"), ("patienteninfo/", "Patienteninfo"),
       ("fusspflege/", "Fußpflege"), ("karriere/", "Karriere"), ("kontakt/", "Kontakt")]

# KI-Symbolbilder (je 960/1600 px); alle anderen Bilder sind echte Praxisfotos
KI_BILDER = ["schulter", "uebung", "knie", "stillleben", "lymph", "neuro", "nacken", "waerme", "hausbesuch", "fusspflege"]

ZONEN = ["Kopf und Kiefer", "Nacken", "Schulter", "Rücken", "Ellenbogen und Hand", "Hüfte und Becken", "Knie", "Fuß"]

# ------------------------------------------------------------------
# Icons
# ------------------------------------------------------------------
def svg(path, extra=""):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"{extra}>{path}</svg>')


I = {
    "pfeil": svg('<path d="M4 12h15M13 6l6 6-6 6"/>', ' class="pfeil"'),
    "tel": svg('<path d="M5 3.5h3.2l1.6 4.4-2 1.3a11.5 11.5 0 0 0 7 7l1.3-2 4.4 1.6V19a1.6 1.6 0 0 1-1.7 1.6A16.3 16.3 0 0 1 3.4 5.2 1.6 1.6 0 0 1 5 3.5Z"/>'),
    "handy": svg('<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 18.5h3"/>'),
    "mail": svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 7 8.5-7"/>'),
    "pin": svg('<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21Z"/><circle cx="12" cy="10" r="2.4"/>'),
    "route": svg('<path d="M6 20V9a3 3 0 0 1 3-3h7"/><path d="m13 3 3 3-3 3"/>'),
    "uhr": svg('<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>'),
    # Leistungen
    "kg": svg('<circle cx="12" cy="4.5" r="2"/><path d="M12 6.5v7M8 9.5l4-1.5 4 1.5M9 21l3-7.5 3 7.5"/>'),
    "hand": svg('<path d="M7 12V6.5a1.5 1.5 0 0 1 3 0V11M10 10.5V5a1.5 1.5 0 0 1 3 0v5.5M13 10.5V6a1.5 1.5 0 0 1 3 0v6M16 9.5a1.5 1.5 0 0 1 3 0V14a7 7 0 0 1-7 7h-.5A6.5 6.5 0 0 1 5 14.5l-1.3-3a1.4 1.4 0 0 1 2.5-1.3L7 12"/>'),
    "neuro": svg('<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 6 1V5a2 2 0 0 0-3-1Z"/><path d="M15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-6 1"/>'),
    "tropfen": svg('<path d="M12 3s6 6.6 6 11a6 6 0 0 1-12 0c0-4.4 6-11 6-11Z"/><path d="M9.5 14.5a2.5 2.5 0 0 0 2.5 2.5"/>'),
    "massage": svg('<path d="M4 15c2.5-2 5.5-2 8 0s5.5 2 8 0M4 19c2.5-2 5.5-2 8 0s5.5 2 8 0"/><circle cx="8" cy="7" r="2.5"/><circle cx="16" cy="7" r="2.5"/>'),
    "temp": svg('<path d="M10 14.5V5a2 2 0 0 1 4 0v9.5a3.5 3.5 0 1 1-4 0Z"/><path d="M17 6h3M17 9.5h3M12 15v-4"/>'),
    "praevention": svg('<path d="M12 3.2 19 6v5.3c0 4.3-2.9 8-7 9.5-4.1-1.5-7-5.2-7-9.5V6l7-2.8Z"/><path d="M9 12h6M12 9v6"/>'),
    "haus": svg('<path d="m3.5 11 8.5-7 8.5 7"/><path d="M5.5 9.5V20h13V9.5M10 20v-5h4v5"/>'),
    "becken": svg('<path d="M5 7c0 5 3 9 7 9s7-4 7-9"/><path d="M8 20l1-4M16 20l-1-4M12 4v3"/>'),
    "geraet": svg('<path d="M3 10v4M6 8v8M18 8v8M21 10v4M6 12h12"/>'),
    "fuss": svg('<path d="M8.5 21c-2 0-3.5-1.5-3.5-4 0-3 2-5 2.5-8s1-6 4-6 4 3 3.5 6-1.5 4-1.5 6c0 3-1.5 6-5 6Z"/><circle cx="17.5" cy="5" r="1.2"/><circle cx="19.5" cy="8.5" r="1"/>'),
    "herz": svg('<path d="M12 20s-7.5-4.4-7.5-10a4.2 4.2 0 0 1 7.5-2.6A4.2 4.2 0 0 1 19.5 10c0 5.6-7.5 10-7.5 10Z"/>'),
    "haken": svg('<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.6 2.5L16 9.5"/>'),
    "team": svg('<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.4"/><path d="M3.5 20c.6-3.3 2.9-5 5.5-5s4.9 1.7 5.5 5M14.5 15.3c2.6-.4 5.3 1 6 4.7"/>'),
}

P = ""


def r(target):
    return P + target if target else (P or "./")


def btn(href, label, kind="red", icon="pfeil", ext=False):
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="btn btn-{kind}" href="{href}"{tgt}>{label}{I.get(icon, "") if icon else ""}</a>'


def eyebrow(t, cls="rv"):
    return f'<p class="eyebrow {cls}">{t}</p>'


def img(name, alt, sizes="100vw", lazy=True, w=1600, h=1067, sym=False, multi=True):
    if multi:
        srcset = f' srcset="{r("assets/img/" + name + "-960.webp")} 960w, {r("assets/img/" + name + "-1600.webp")} 1600w" sizes="{sizes}"'
        src = r("assets/img/" + name + "-960.webp")
    else:
        srcset, src = "", r("assets/img/" + name + ".webp")
    load = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high" decoding="async"'
    return f'<img src="{src}"{srcset} alt="{alt}" width="{w}" height="{h}" {load}>'


def symbol_caption():
    return "<figcaption>Symbolbild</figcaption>"


def wave(cls="", draw=True):
    """Bewegungslinie: S-Kurve mit Wirbel-Punkten, angelehnt an das bisherige Seitenmotiv."""
    pts = [(360, 60), (330, 150), (300, 240), (300, 330), (330, 420), (370, 510), (390, 600)]
    dots = "".join(f'<circle cx="{x + 60}" cy="{y}" r="{18 + i * 2}"/>' for i, (x, y) in enumerate(pts))
    d_cls = " draw" if draw else ""
    return (f'<svg class="wave{d_cls} {cls}" viewBox="0 0 520 680" aria-hidden="true">'
            f'<path pathLength="1" d="M260 20 C120 140 120 260 200 360 S300 560 160 660"/>'
            f'<path pathLength="1" d="M330 30 C460 170 430 300 360 400"/>{dots}</svg>')


WELLE = '<svg class="welle {cls}" viewBox="0 0 1440 70" preserveAspectRatio="none" aria-hidden="true"><path d="M0 40C240 0 480 0 720 30s480 40 720 0v40H0Z"/></svg>'


def welle(cls=""):
    return WELLE.format(cls=cls)


LOGO = ""


def brand():
    return (f'<a class="brand" href="{r("")}" aria-label="{NAME}, zur Startseite">{LOGO}'
            f'<span>{NAME}<small>Reinicke und Fox · Lübeck</small></span></a>')


def spine():
    """24 Wirbel: 7 Hals-, 12 Brust-, 5 Lendenwirbel, unten breiter."""
    out = []
    for i in range(24):
        w = 8 + i * 0.55 if i < 7 else (12 + (i - 7) * 0.5 if i < 19 else 19 + (i - 19) * 0.6)
        gap = ' class="gap"' if i in (7, 19) else ""
        out.append(f'<i{gap} style-w="{w:.1f}"></i>')
    return '<div class="spine" aria-hidden="true">' + "".join(out) + "</div>"


def hours_src():
    out = []
    for _, days, fenster in REZEPTION:
        for a, b in fenster:
            out.append(f'<i data-days="{days}" data-from="{a}" data-to="{b}"></i>')
    return "".join(out)


def hours_html():
    rows = []
    for label, days, fenster in REZEPTION:
        val = " und ".join(f"{a}&nbsp;bis {b}" for a, b in fenster) + "&nbsp;Uhr"
        rows.append(f'<div data-days="{days}"><span>{label}</span><span>{val}</span></div>')
    rows.append('<div data-days="6,0"><span>Termine</span><span>auch nach Vereinbarung</span></div>')
    return '<div class="hours" data-hours>' + "".join(rows) + "</div>"


def contact_list():
    return f"""<div class="contact-list">
  <a href="{ROUTE}" target="_blank" rel="noopener">{I["pin"]}<span>{NAME}<br>{STRASSE}<br>{ORT}</span></a>
  <a href="{TEL_HREF}">{I["tel"]}<span>Telefon {TEL}</span></a>
  <a href="{MOBIL_HREF}">{I["handy"]}<span>Mobil {MOBIL}</span></a>
  <a href="mailto:{MAIL}">{I["mail"]}<span>{MAIL}</span></a>
</div>"""


# ------------------------------------------------------------------
# Gerüst
# ------------------------------------------------------------------
def head(path, title, desc, noindex=False, ld=None):
    url = BASE_IDN + path
    canon = "" if noindex else f'<link rel="canonical" href="{url}">\n'
    robots = '<meta name="robots" content="noindex, follow">\n' if noindex else ""
    full = f"{title} · {NAME} Lübeck"
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' if ld else ""
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{desc}">
{robots}{canon}<meta name="theme-color" content="#fbf6ee">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE_IDN}assets/img/og-image.jpg">
<meta property="og:locale" content="de_DE">
<link rel="icon" href="{r('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{r('favicon-32.png')}" sizes="32x32">
<link rel="apple-touch-icon" href="{r('apple-touch-icon.png')}">
<link rel="manifest" href="{r('site.webmanifest')}">
<link rel="preload" href="{r('assets/fonts/fraunces-400.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r('assets/fonts/figtree-400.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r('css/physio.css')}">
{ldj}<script>document.documentElement.classList.add('js')</script>
</head>
"""


def header(active):
    def cur(u):
        return ' aria-current="page"' if u == active else ""
    nav = "".join(f'<li><a href="{r(u)}"{cur(u)}>{n}</a></li>' for u, n in NAV)
    mnav = f'<li><a href="{r("")}"{cur("")}>Start</a></li>' + nav
    return f"""<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<header class="hd">
  <div class="wrap hd-in">
    {brand()}
    <nav class="nav" aria-label="Hauptnavigation"><ul>{nav}</ul></nav>
    <a class="hd-cta" href="{TEL_HREF}" aria-label="Anrufen: {TEL}">{I["tel"]}<span>{TEL}</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Menü öffnen"><span></span><span></span><span></span></button>
  </div>
</header>
<div class="mnav" id="mnav" hidden>
  <nav aria-label="Mobile Navigation"><ul>{mnav}</ul></nav>
  <div class="mnav-meta">
    {btn(TEL_HREF, f"{TEL} anrufen", icon="tel")}
    {btn(r('kontakt/') + '#anfrage', "Termin anfragen", "line")}
  </div>
</div>
{spine()}
<main id="inhalt">
"""


def cta(title, text):
    return f"""
<section class="cta">
  {wave()}
  <div class="wrap cta-in">
    <div>
      {eyebrow("Wir freuen uns auf Sie")}
      <h2 class="rv rv-d1">{title}</h2>
      <p class="lead rv rv-d2" style-color>{text}</p>
    </div>
    <div class="btn-row rv rv-d3">
      {btn(TEL_HREF, f"{TEL} anrufen", "light", "tel")}
      {btn(r('kontakt/') + '#anfrage', "Termin anfragen", "light")}
    </div>
  </div>
</section>
"""


def footer():
    pages = "".join(f'<li><a href="{r(u)}">{n}</a></li>' for u, n in [("", "Start")] + NAV)
    zeiten = "".join(f"<li>{l}: " + " und ".join(f"{a} bis {b}" for a, b in f) + " Uhr</li>" for l, _, f in REZEPTION)
    return f"""</main>
<footer class="ft">
  <div class="wrap">
    <div class="ft-grid">
      <div>{brand()}<p style-mt>„so beweglich wie ein Fuchs“. Physiotherapie in der Lübecker Altstadt seit {SEIT}.</p></div>
      <div><h4>Kontakt</h4><ul><li>{STRASSE}, {ORT}</li><li><a href="{TEL_HREF}">{TEL}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li></ul></div>
      <div><h4>Rezeption</h4><ul>{zeiten}<li>sowie nach Terminvereinbarung</li></ul></div>
      <div><h4>Seiten</h4><ul>{pages}</ul></div>
    </div>
    <div class="ft-bot">
      <span>© <span data-year>2026</span> {NAME} · {INHABER}</span>
      <span><a href="{r('impressum/')}">Impressum</a> · <a href="{r('datenschutz/')}">Datenschutz</a></span>
    </div>
  </div>
</footer>
<nav class="actionbar" aria-label="Schnellkontakt">
  <a href="{TEL_HREF}">{I["tel"]}Anrufen</a>
  <a href="{r('kontakt/')}#anfrage">{I["mail"]}Anfrage</a>
  <a href="{ROUTE}" target="_blank" rel="noopener">{I["route"]}Route</a>
</nav>
<div hidden data-hours-src>{hours_src()}</div>
<script src="{r('js/physio.js')}" defer></script>
</body>
</html>
"""


def phero(crumb, eb, h1, lead):
    return f"""<section class="phero">
  {wave()}
  <div class="wrap">
    <nav class="crumbs rv" aria-label="Brotkrumen"><a href="{r('')}">Start</a><span aria-hidden="true">/</span><span>{crumb}</span></nav>
    {eyebrow(eb, "rv rv-d1")}
    <h1 class="rv rv-d2">{h1}</h1>
    <p class="lead rv rv-d3">{lead}</p>
  </div>
</section>
"""


PAGES = {}


def page(path, active, title, desc, body, noindex=False, ld=None):
    global P
    P = "/" if path == "404.html" else "../" * path.count("/")
    PAGES[path] = head(path.replace("index.html", ""), title, desc, noindex, ld) + header(active) + body() + footer()


# ------------------------------------------------------------------
# Inhalte (Originaltexte, für Heilmittelwerbung vorsichtig formuliert)
# ------------------------------------------------------------------
# pic: (Bildname, Symbolbild?, Bildunterschrift)
LEISTUNGEN = [
    dict(slug="krankengymnastik", t="Krankengymnastik / Physiotherapie", k="Übungen und manuelle Techniken für Beweglichkeit, Kraft und Koordination.",
         text="Gezielte Übungen und manuelle Techniken zur Verbesserung von Beweglichkeit, Kraft und Koordination, bei orthopädischen, chirurgischen oder neurologischen Beschwerden.",
         haeufig=["Rücken- und Gelenkbeschwerden", "nach Operationen und Verletzungen", "Haltungs- und Bewegungsproblemen", "neurologischen Erkrankungen"],
         ablauf="Zu Beginn sprechen wir über Ihre Beschwerden und Ziele und schauen uns Beweglichkeit und Kraft genau an. Daraus entsteht Ihr Behandlungsplan, ergänzt um Übungen, die Sie auch zu Hause machen können.",
         meta=["Ärztlich verordnungsfähig"], pic=("uebung", True, "Training mit dem Therapieband")),
    dict(slug="manuelle-therapie", t="Manuelle Therapie", k="Mobilisation und sanfte Griffe an Gelenken, Muskeln und Nerven.",
         text="Gezielte Behandlung von Funktionsstörungen der Gelenke, Muskeln und Nerven. Mit speziellen Mobilisationstechniken und sanften Griffen arbeiten wir an Beweglichkeit und Schmerzlinderung, individuell angepasst an Ihre Beschwerden.",
         haeufig=["eingeschränkter Gelenkbeweglichkeit", "Nacken- und Rückenbeschwerden", "Kopfschmerzen mit Ursache in der Halswirbelsäule", "Beschwerden der Kiefergelenke"],
         ablauf="Manuelle Therapie setzt eine eigene Weiterbildung voraus. Bei uns behandeln unter anderem beide Inhaberinnen mit dieser Zusatzqualifikation.",
         meta=["Ärztlich verordnungsfähig", "Zusatzqualifikation im Team"], pic=("schulter", True, "Mobilisation der Schulter")),
    dict(slug="neurologie", t="Neurologische Behandlungen", k="Für Menschen mit Schlaganfall, MS, Parkinson oder Nervenschädigungen.",
         text="Für Patientinnen und Patienten mit neurologischen Erkrankungen wie Schlaganfall, Multiple Sklerose, Parkinson oder Nervenschädigungen. Ziel ist die Verbesserung von Bewegungsabläufen, Gleichgewicht, Koordination und Selbstständigkeit im Alltag.",
         haeufig=["nach einem Schlaganfall", "Multipler Sklerose", "Parkinson", "Schwindel und Gleichgewichtsstörungen"],
         ablauf="Wir üben, was im Alltag zählt: Aufstehen, Gehen, Gleichgewicht, Greifen. Im Team arbeiten wir unter anderem mit PNF (Propriozeptive Neuromuskuläre Fazilitation) und Vestibulartherapie.",
         meta=["Ärztlich verordnungsfähig", "Schwerpunkt MS und Parkinson"], pic=("neuro", True, "Gleichgewichtstraining")),
    dict(slug="lymphdrainage", t="Lymphdrainage", k="Sanfte Entstauung, auf Wunsch täglich, mit Kompression und Messung.",
         text="Sanfte Entstauungstherapie bei Schwellungen, zum Beispiel nach Operationen oder bei chronischen Lymphödemen. Auf Wunsch auch täglich, mit anschließender Kompression und Entstauungsübungen. Den Verlauf machen wir mit Messungen sichtbar.",
         haeufig=["Schwellungen nach Operationen", "chronischen Lymphödemen", "Schwellungen nach Verletzungen"],
         ablauf="Die Griffe sind ruhig und rhythmisch. Im Anschluss legen wir bei Bedarf eine Kompression an und zeigen Ihnen Entstauungsübungen.",
         meta=["Ärztlich verordnungsfähig", "Auf Wunsch täglich"], pic=("lymph", True, "Lymphdrainage am Unterschenkel")),
    dict(slug="massage", t="Massagetherapie", k="Klassische medizinische Massage bei Verspannungen und Stress.",
         text="Klassische medizinische Massagen zur Lockerung verspannter Muskulatur und zur Förderung der Durchblutung, etwa bei Verspannungen, Stress oder chronischen Schmerzen.",
         haeufig=["Verspannungen im Nacken und Rücken", "stressbedingten Beschwerden", "chronischen Schmerzen"],
         ablauf="", meta=["Ärztlich verordnungsfähig"], pic=("nacken", True, "Behandlung von Nacken und Schulter")),
    dict(slug="waerme-kaelte", t="Wärme- und Kältetherapie", k="Ergänzend zur Behandlung, je nach Beschwerdebild.",
         text="Gezielte Anwendung von Wärme oder Kälte zur Unterstützung der physiotherapeutischen Behandlung, je nach Beschwerdebild.",
         haeufig=["verspannter Muskulatur (Wärme)", "akuten Reizungen (Kälte)"],
         ablauf="Wärme- und Kältetherapie sind ergänzende Heilmittel: Sie werden zusammen mit einer anderen Behandlung verordnet, zum Beispiel mit Krankengymnastik oder Massage.",
         meta=["Als Ergänzung verordnungsfähig"], pic=("waerme", True, "Feucht-warme Auflage")),
    dict(slug="praevention", t="Prävention und Gesundheitsförderung", k="Trainingsprogramme, bevor Beschwerden entstehen.",
         text="Individuelle Trainingsprogramme zur Vorbeugung von Beschwerden, zum Beispiel bei berufsbedingter Belastung, nach Verletzungen oder zur allgemeinen Stabilisierung des Bewegungsapparats.",
         haeufig=["einseitiger Belastung im Beruf", "der Rückkehr zum Sport nach Verletzungen", "dem Wunsch nach mehr Stabilität"],
         ablauf="Prävention ist keine ärztlich verordnete Leistung. Sprechen Sie uns an, wir beraten Sie zu den Möglichkeiten.",
         meta=["Ohne Verordnung"], pic=("knie", True, "Übung für Knie und Beinachse")),
    dict(slug="hausbesuche", t="Hausbesuche (nach Verordnung)", k="Therapie bei Ihnen zu Hause, wenn der Weg in die Praxis nicht geht.",
         text="Wenn Sie aus gesundheitlichen Gründen nicht in die Praxis kommen können, bieten wir die Therapie auch bei Ihnen zu Hause an.",
         haeufig=[],
         ablauf="Voraussetzung ist, dass Ihre Ärztin oder Ihr Arzt auf der Verordnung „Hausbesuch: ja“ angekreuzt hat. Rufen Sie uns an, dann klären wir gemeinsam Zeiten und Anfahrt.",
         meta=["Nur mit Verordnung"], pic=("hausbesuch", True, "Therapie im eigenen Wohnzimmer")),
    dict(slug="beckenboden", t="Beckenbodentherapie", k="Behutsam und in geschütztem Rahmen.",
         text="Häufig angewendet bei Beschwerden wie Inkontinenz (Blasen- oder Stuhlinkontinenz), Gebärmuttersenkung, Schmerzen im Beckenbereich oder nachgeburtlichen Veränderungen.",
         haeufig=[],
         ablauf="Viele sprechen nicht gern über diese Beschwerden. Das müssen Sie bei uns auch nicht ausführlich: Ein kurzer Hinweis bei der Terminvereinbarung genügt, alles Weitere besprechen wir in Ruhe im Behandlungsraum.",
         meta=["Ärztlich verordnungsfähig", "Schwerpunkt im Team"], pic=None),
    dict(slug="kg-geraet", t="KG-Gerät", k="Angeleitetes Training an Geräten in unserem Trainingsraum.",
         text="Krankengymnastik am Gerät ist ein angeleitetes Training an Geräten, das Kraft, Beweglichkeit und Stabilität verbessert.",
         haeufig=["dem Wiederaufbau von Kraft nach Operationen", "Rückenbeschwerden", "dem Wunsch nach mehr Stabilität im Alltag"],
         ablauf="Trainiert wird in unserem eigenen Trainingsraum mit Seilzuggeräten, Kletterwand und Kleingeräten, unter Anleitung und mit einem Plan, der zu Ihnen passt.",
         meta=["Ärztlich verordnungsfähig"], pic=("geraeteraum", False, "Unser Trainingsraum")),
]
LMAP = {x["slug"]: x for x in LEISTUNGEN}

SCHWERPUNKTE = [
    ("Vestibulartherapie", "Bei Schwindel- und Gleichgewichtsstörungen. Mit gezielten Übungen für Augen, Kopf und Gleichgewicht.", "Maren Reinicke, spezialisiert seit vier Jahren"),
    ("Kopfschmerztherapie", "Viele Formen von Kopf- und Gesichtsschmerzen haben muskuläre oder funktionelle Ursachen, etwa im Bereich der Halswirbelsäule oder der Kiefergelenke.", "Lydia Fox, Manualtherapeutin"),
    ("Orthopädie, ganzheitlich", "Orthopädische Schwerpunkte unter ganzheitlichen Gesichtspunkten, zum Beispiel Tennisarm und Schulterbeschwerden.", "Maren Reinicke"),
]

# Körperkarte: Bereich → (Satz, verlinkte Leistungen)
ZONEN_INFO = {
    "Kopf und Kiefer": ("Kopf- und Gesichtsschmerzen haben oft Ursachen in der Halswirbelsäule oder den Kiefergelenken. Bei Schwindel kann Vestibulartherapie infrage kommen.", ["manuelle-therapie", "neurologie"]),
    "Nacken": ("Verspannungen und Bewegungseinschränkungen im Nacken behandeln wir häufig mit manueller Therapie, Massage und Wärme.", ["manuelle-therapie", "massage", "waerme-kaelte"]),
    "Schulter": ("Schulterbeschwerden sind einer der orthopädischen Schwerpunkte in unserem Team.", ["manuelle-therapie", "krankengymnastik", "kg-geraet"]),
    "Rücken": ("Bei Rückenbeschwerden kombinieren wir oft Übungen, manuelle Techniken und Training am Gerät.", ["krankengymnastik", "manuelle-therapie", "kg-geraet"]),
    "Ellenbogen und Hand": ("Der Tennisarm gehört zu den orthopädischen Schwerpunkten im Team.", ["manuelle-therapie", "krankengymnastik"]),
    "Hüfte und Becken": ("Neben Hüftbeschwerden behandeln wir auch Beschwerden des Beckenbodens, behutsam und in geschütztem Rahmen.", ["beckenboden", "krankengymnastik"]),
    "Knie": ("Nach Operationen oder Verletzungen am Knie geht es oft um Beweglichkeit, Schwellung und Kraft.", ["krankengymnastik", "lymphdrainage", "kg-geraet"]),
    "Fuß": ("Bei Schwellungen kann Lymphdrainage helfen. Für die Pflege der Füße gibt es unsere Fußpflege.", ["lymphdrainage", "krankengymnastik"]),
}

LD = {
    "@context": "https://schema.org", "@type": "MedicalBusiness", "name": NAME, "url": BASE_IDN,
    "image": BASE_IDN + "assets/img/og-image.jpg", "telephone": "+49 451 704477", "email": MAIL,
    "foundingDate": str(SEIT), "medicalSpecialty": "PhysicalTherapy",
    "address": {"@type": "PostalAddress", "streetAddress": "Königstraße 97-99", "postalCode": "23552",
                "addressLocality": "Lübeck", "addressCountry": "DE"},
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday"], "opens": "09:00", "closes": "12:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday"], "opens": "14:00", "closes": "18:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Friday"], "opens": "09:00", "closes": "12:00"}],
}

GESCHICHTE = [("1989", "Maren Reinicke beginnt in der Praxis Sabine Jansen in der Königstraße."),
              ("1993", "Sie übernimmt die Praxis."),
              ("1998", "Gründung der Praxisgemeinschaft mit Matthias Germer und Oliver Haase."),
              ("2018", "Praxisgemeinschaft mit Oliver Haase."),
              ("2025", "Lydia Fox wird Mitinhaberin. Seitdem: Reinicke und Fox.")]


def pic_src(name):
    multi = name in KI_BILDER
    return r(f"assets/img/{name}-960.webp" if multi else f"assets/img/{name}.webp")


def idx_home():
    """Nummerierte Zeilen statt Kacheln; daneben ein Bild, das mitläuft."""
    rows, pics, seen = [], [], []
    for i, x in enumerate(LEISTUNGEN, 1):
        name, sym, cap = x["pic"] or ("stillleben", True, "Ruhe vor der Behandlung")
        rows.append(f'<li><a href="{r("leistungen/")}#{x["slug"]}" data-pic="{name}" data-cap="{cap}" data-sym="{1 if sym else 0}">'
                    f'<span class="n">{i:02d}</span><span class="t">{x["t"]}</span>{I["pfeil"]}<span class="k">{x["k"]}</span></a></li>')
        if name not in seen:
            seen.append(name)
            on = ' class="is-on"' if not pics else ""
            pics.append(f'<img{on} data-name="{name}" src="{pic_src(name)}" alt="" width="960" height="640" loading="lazy" decoding="async">')
    first = LEISTUNGEN[0]["pic"]
    return f"""<div class="idx-wrap">
  <ol class="idx rv" data-idx>{''.join(rows)}</ol>
  <div class="idx-pic" aria-hidden="true"><figure data-idx-pic>{''.join(pics)}<span class="sym">Symbolbild</span></figure><p data-idx-cap>{first[2]}</p></div>
</div>"""


def bodymap():
    Z = {"Kopf und Kiefer": (150, 52), "Nacken": (150, 104), "Schulter": (104, 128), "Rücken": (150, 190),
         "Ellenbogen und Hand": (66, 236), "Hüfte und Becken": (150, 272), "Knie": (124, 384), "Fuß": (176, 478)}
    zones = "".join(
        f'<g class="zone" data-zone="{z}" role="button" tabindex="0" aria-pressed="false" aria-label="{z}">'
        f'<circle class="pulse" cx="{x}" cy="{y}" r="11"/><circle cx="{x}" cy="{y}" r="11"/></g>'
        for z, (x, y) in Z.items())
    figur = ('<circle class="silh" cx="150" cy="52" r="32"/>'
             '<rect class="silh" x="136" y="80" width="28" height="26" rx="10"/>'
             '<path class="silh" d="M96 112c18-10 90-10 108 0 14 8 16 26 14 44l-6 66c-2 20-8 40-12 54H100c-4-14-10-34-12-54l-6-66c-2-18 0-36 14-44Z"/>'
             '<path class="silh" d="M90 120c-16 6-22 22-24 40l-6 70c-2 16 2 28 8 34 6-2 10-14 12-28l10-72Z"/>'
             '<path class="silh" d="M210 120c16 6 22 22 24 40l6 70c2 16-2 28-8 34-6-2-10-14-12-28l-10-72Z"/>'
             '<path class="silh" d="M104 276h92c4 30 2 70-4 110l-10 86c-2 12-18 12-20 0l-10-112-10 112c-2 12-18 12-20 0l-10-86c-6-40-8-80-8-110Z"/>')
    base = r("kontakt/")
    infos = "".join(
        f'<div class="zone-info" data-zone-info="{z}" hidden><p>{satz}</p><ul>'
        + "".join(f'<li><a href="{r("leistungen/")}#{s}">{LMAP[s]["t"].split(" (")[0]}</a></li>' for s in links)
        + "</ul></div>" for z, (satz, links) in ZONEN_INFO.items())
    return f"""<div class="bodymap" data-bodymap>
  <svg class="body-svg rv" viewBox="0 0 300 520" role="group" aria-label="Körperkarte: Bereich auswählen">{figur}{zones}</svg>
  <div>
    {eyebrow("Wo zwickt es?")}
    <h2 class="rv rv-d1">Zeigen Sie uns, <em>wo es wehtut.</em></h2>
    <p class="lead rv rv-d2">Tippen Sie auf die Stelle, die Ihnen Beschwerden macht. Wir zeigen Ihnen, welche Behandlungen dort häufig angewendet werden, und übernehmen den Bereich in Ihre Anfrage.</p>
    <div class="zones-list rv rv-d3">{''.join(f'<button type="button" data-zone="{z}" aria-pressed="false">{z}</button>' for z in ZONEN)}</div>
    <div class="zone-out" hidden aria-live="polite"><p>Ausgewählt: <strong></strong></p>{infos}
      <div class="btn-row" style-mt0><a class="btn btn-red" data-zone-go data-base="{base}" href="{base}#anfrage">Mit diesem Bereich anfragen{I["pfeil"]}</a></div></div>
    <p class="small rv" style-mt>Die Auswahl ersetzt keine Untersuchung. Welche Behandlung für Sie passt, entscheiden Ihre Ärztin oder Ihr Arzt und wir gemeinsam mit Ihnen.</p>
  </div>
</div>"""


def rezept():
    return f"""<div class="rezept" data-rezept>
  <div>
    {eyebrow("Mit Verordnung zu uns")}
    <h2 class="rv rv-d1">Rezept bekommen? <em>Gleich Termin sichern.</em></h2>
    <p class="rv rv-d2">Eine Heilmittelverordnung gilt nicht unbegrenzt: Die Behandlung muss innerhalb von 28 Kalendertagen nach Ausstellung beginnen. Hat Ihre Ärztin oder Ihr Arzt „dringlicher Behandlungsbedarf“ angekreuzt, sind es 14 Tage.</p>
    <ol class="steps rv rv-d3" style-mt>
      <li><strong>Verordnung erhalten</strong>Von Ihrer Ärztin oder Ihrem Arzt.</li>
      <li><strong>Termin vereinbaren</strong>Telefonisch, per E-Mail oder über das Formular.</li>
      <li><strong>Behandlung beginnen</strong>Bitte bringen Sie die Verordnung zum ersten Termin mit.</li>
    </ol>
    <p class="small rv" style-mt>Quelle: Heilmittel-Richtlinie, § 15. Mehr dazu in der <a class="link" href="{r('patienteninfo/')}">Patienteninfo</a>.</p>
  </div>
  <div>
    <div class="field"><label for="rz-datum">Ausgestellt am</label><input id="rz-datum" type="date"></div>
    <label class="check" style-mt><input id="rz-dringlich" type="checkbox"><span>Dringlicher Behandlungsbedarf angekreuzt (14 Tage)</span></label>
    <div class="rz-ring" aria-hidden="true"><svg viewBox="0 0 200 200"><circle class="bg" cx="100" cy="100" r="86"/><circle class="fg" cx="100" cy="100" r="86"/></svg>
      <div class="num"><strong>28</strong><span>Tage übrig</span></div></div>
    <p class="rz-out" aria-live="polite"></p>
    <div class="btn-row">{btn(TEL_HREF, "Jetzt anrufen", icon="tel")}</div>
  </div>
</div>"""


def atem():
    return f"""<div class="breath" data-breath>
  <div class="breath-ring rv"><span><span class="breath-txt">Bereit?</span><span class="breath-count"></span></span></div>
  <div>
    {eyebrow("Kurze Pause")}
    <h2 class="rv rv-d1">Einmal <em>tief durchatmen.</em></h2>
    <p class="lead rv rv-d2" style-color>Bewegung beginnt oft mit Ruhe. Gönnen Sie sich eine Minute: vier Sekunden einatmen, kurz halten, sechs Sekunden ausatmen. Fünf Runden, dann geht es entspannter weiter.</p>
    <div class="btn-row rv rv-d3"><button class="btn btn-light" type="button" aria-pressed="false">Atem-Pause starten</button></div>
  </div>
</div>"""


def pola(name, cap, alt, r_="l", w_="", ar="", multi=False, ww=588, hh=564):
    attrs = f' data-r="{r_}"' + (f' data-w="{w_}"' if w_ else "") + (f' data-ar="{ar}"' if ar else "")
    return f'<figure class="pola rv"{attrs}>{img(name, alt, multi=multi, w=ww, h=hh)}<figcaption>{cap}</figcaption></figure>'


def hist():
    return '<ol class="hist">' + "".join(f'<li class="rv rv-d{min(i, 4)}"><b>{j}</b><span>{t}</span></li>' for i, (j, t) in enumerate(GESCHICHTE)) + "</ol>"


def home():
    jahre = int(TODAY[:4]) - SEIT
    return f"""<section class="hero">
  {wave()}
  <div class="wrap hero-grid">
    <div>
      {eyebrow(f"Physiotherapie in der Lübecker Altstadt, seit {SEIT}")}
      <h1 class="rv rv-d1">So beweglich <em>wie ein Fuchs.</em></h1>
      <p class="lead rv rv-d2">Physiotherapie für Ihr Wohlbefinden. Wir begleiten Sie mit individuell abgestimmten Behandlungen auf dem Weg zu mehr Beweglichkeit, Schmerzfreiheit und Lebensqualität.</p>
      <div class="btn-row rv rv-d3">{btn(r('kontakt/') + '#anfrage', "Termin anfragen")}{btn(r('leistungen/'), "Unsere Leistungen", "line")}</div>
      <p class="status rv rv-d4" data-open data-state="closed"><span data-open-text>Rezeption</span></p>
    </div>
    <div class="hero-art rv rv-d2" data-video>
      <figure class="blob"><video autoplay muted loop playsinline preload="auto" poster="{r('assets/img/schulter-960.webp')}" aria-label="Symbolvideo: Behandlung einer Schulter">
        <source src="{r('assets/video/hero.webm')}" type="video/webm"><source src="{r('assets/video/hero.mp4')}" type="video/mp4"></video></figure>
      <span class="sym">Symbolvideo</span>
      <button class="vid-btn" type="button" aria-pressed="false" aria-label="Video anhalten">{svg('<path d="M9 5v14M15 5v14"/>', ' class="pause"')}{svg('<path d="M8 5.5v13l11-6.5Z"/>', ' class="play"')}</button>
      <div class="hero-badge"><div><strong>seit {SEIT}</strong><span>in der Königstraße<br>in der Altstadt</span></div></div>
    </div>
  </div>
</section>

{welle()}
<section class="sec sec-soft">
  <div class="wrap split">
    <div class="prose">
      <h2 class="rv">Bewegung bedeutet <em>Lebensqualität.</em></h2>
      <p class="lead rv rv-d1" style-mt>Schmerzen, Verspannungen oder Bewegungseinschränkungen können den Alltag erheblich beeinträchtigen. Genau hier setzen wir an.</p>
      <p class="rv rv-d2">Dabei stehen Ihre persönlichen Bedürfnisse und Ihre Lebensqualität im Mittelpunkt. Wir kombinieren fachliche Kompetenz mit einer ganzheitlichen Sichtweise und entwickeln gemeinsam mit Ihnen einen nachhaltigen Therapieplan, der zu Ihrem Alltag passt.</p>
      <div class="btn-row rv rv-d3">{btn(r('praxis/'), "Unsere Praxis")}{btn(r('team/'), "Das Team", "line")}</div>
    </div>
    <div class="pola-stack">
      {pola("inhaberinnen", "Lydia Fox und Maren Reinicke", "Die Inhaberinnen Lydia Fox und Maren Reinicke in der Praxis", "l", ar="quer", ww=528, hh=300)}
      {pola("behandlungsraum", "Mit Blick über die Altstadt", "Behandlungsraum mit Liege und Blick auf einen Kirchturm", "r", ar="q")}
    </div>
  </div>
</section>
{welle("zu-cream")}

<section class="sec" style-pt0>
  <div class="wrap numbers">
    <div class="rv"><strong>{jahre}</strong><span>Jahre Praxisgemeinschaft in der Königstraße, seit {SEIT}</span></div>
    <div class="rv rv-d1"><strong>6</strong><span>Therapeutinnen und Therapeuten mit unterschiedlichen Schwerpunkten</span></div>
    <div class="rv rv-d2"><strong>3</strong><span>Rezeptionistinnen für Termine und Ihre Fragen</span></div>
  </div>
</section>

<section class="sec" style-pt0>
  <div class="wrap">
    <div class="sec-head">
      <div>
        <h2 class="rv">Zehn Wege zu <em>mehr Beweglichkeit.</em></h2>
        <p class="lead rv rv-d1">Egal, ob Sie akute Beschwerden haben oder langfristig etwas für Ihre Gesundheit tun möchten: Wir begleiten Sie mit Fachwissen, Erfahrung und Empathie.</p>
      </div>
      <div class="rv">{btn(r('leistungen/'), "Alle Leistungen im Detail", "line")}</div>
    </div>
    {idx_home()}
  </div>
</section>

{welle("zu-blush")}
<section class="sec sec-blush">
  <div class="wrap">{bodymap()}</div>
</section>
{welle("zu-cream")}

<section class="sec">
  <div class="wrap">{rezept()}</div>
</section>

<section class="band">
  <div class="wrap">
    <blockquote class="rv">Was uns verbindet, ist die Freude an unserer Arbeit und das gemeinsame Ziel, Ihre Lebensqualität zu verbessern.</blockquote>
    <cite class="rv rv-d1">Das Team der Physiotherapie Königstraße</cite>
  </div>
</section>

{welle("zu-red")}
<section class="sec sec-red">
  <div class="wrap">{atem()}</div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div>
      <h2 class="rv">Seit 1989 in der <em>Königstraße.</em></h2>
      <p class="lead rv rv-d1">Aus einer Anstellung wurde eine Praxis, aus der Praxis eine Gemeinschaft.</p>
    </div><div class="rv">{btn(r('praxis/'), "Zur Praxis", "line")}</div></div>
    {hist()}
  </div>
</section>

<section class="sec sec-soft">
  <div class="wrap">
    <div class="sec-head"><div>
      <h2 class="rv">Mitten in der <em>Lübecker Altstadt.</em></h2>
      <p class="lead rv rv-d1">Helle Behandlungsräume mit Blick über die Dächer und ein eigener Trainingsraum für die Krankengymnastik am Gerät.</p>
    </div></div>
    <div class="polas">
      {pola("geraeteraum", "Der Trainingsraum", "Trainingsraum mit Seilzuggeräten, Kletterwand und Gymnastikball", "l", "s", ww=588, hh=870)}
      {pola("wartebereich", "Ankommen an der Rezeption", "Wartebereich der Praxis mit Rezeption", "r2", "l", "quer", ww=588, hh=418)}
      {pola("kirche", "Der Blick aus dem Fenster", "Kirchturm der Lübecker Altstadt im Abendlicht", "r", "s", ww=528, hh=704)}
    </div>
  </div>
</section>
""" + cta("Bereit für mehr <em>Beweglichkeit?</em>", "Rufen Sie uns an oder schreiben Sie uns. Unsere Rezeption ist Montag bis Donnerstag von 9 bis 12 und 14 bis 18&nbsp;Uhr besetzt, freitags von 9 bis 12&nbsp;Uhr.")


def kapitel(i, x):
    fig = ""
    if x["pic"]:
        name, sym, cap = x["pic"]
        if name in KI_BILDER:
            im = img(name, cap, "(min-width: 860px) 32vw, 100vw")
        else:
            im = img(name, cap, multi=False, w=588, h=870)
        cls = "rv rv-d2" + (" hoch" if name == "geraeteraum" else "")
        fig = f'<figure class="{cls}">{im}<figcaption>{cap}{" · Symbolbild" if sym else ""}</figcaption></figure>'
    haeufig = ("<h3>Häufig angewendet bei</h3><ul>" + "".join(f"<li>{h}</li>" for h in x["haeufig"]) + "</ul>") if x["haeufig"] else ""
    ablauf = f'<h3>Gut zu wissen</h3><p>{x["ablauf"]}</p>' if x["ablauf"] else ""
    meta = '<p class="meta">' + "".join(f"<span>{m}</span>" for m in x["meta"]) + "</p>"
    alt = " alt" if i % 2 == 0 and fig else ""
    body_cls = "kap-body" if fig else "kap-body ohne"
    return f"""<article class="kap{alt}" id="{x['slug']}">
  <div class="kap-head rv"><span class="n">{i:02d}</span><h2>{x['t']}</h2></div>
  <div class="{body_cls}">
    <div class="rv rv-d1"><p class="lead">{x['text']}</p>{meta}{haeufig}{ablauf}</div>
    {fig}
  </div>
</article>"""


def leistungen():
    nav = "".join(f'<li><a href="#{x["slug"]}"><span>{i:02d}</span>{x["t"].split(" (")[0]}</a></li>' for i, x in enumerate(LEISTUNGEN, 1))
    kap = "".join(kapitel(i, x) for i, x in enumerate(LEISTUNGEN, 1))
    schwer = "".join(f'<article class="rv rv-d{i}"><h3>{t}</h3><p>{p}</p><p class="wer">{w}</p></article>' for i, (t, p, w) in enumerate(SCHWERPUNKTE, 1))
    return phero("Leistungen", "Dienstleistungen", "Unsere Leistungen <em>im Detail.</em>",
                 "In unserer Praxis stehen Sie als Mensch im Mittelpunkt. Mit einem individuell abgestimmten Behandlungsplan unterstützen wir Sie dabei, Ihre Beweglichkeit zu verbessern, Schmerzen zu lindern und Ihre Lebensqualität nachhaltig zu steigern.") + f"""
<section class="sec" style-pt0>
  <div class="wrap lx">
    <nav class="lx-nav" aria-label="Leistungen" data-lx-nav><p>Inhalt</p><ol>{nav}</ol></nav>
    <div>{kap}
      <p class="small rv" style-mt>Ergänzend bieten wir eine <a class="link" href="{r('fusspflege/')}">medizinische Fußpflege</a> an. „Ärztlich verordnungsfähig“ heißt: Die Leistung steht im Heilmittelkatalog und kann von Ihrer Ärztin oder Ihrem Arzt verordnet werden.</p>
    </div>
  </div>
</section>

<section class="sec sec-soft">
  <div class="wrap">
    <div class="sec-head"><div>
      <h2 class="rv">Spezialisiert, <em>wo es zählt.</em></h2>
      <p class="lead rv rv-d1">Neben den allgemeinen physiotherapeutischen Leistungen gibt es im Team besondere Schwerpunkte.</p>
    </div><div class="rv">{btn(r('team/'), "Zum Team", "line")}</div></div>
    <div class="schwer">{schwer}</div>
  </div>
</section>

<section class="sec">
  <div class="wrap">{rezept()}</div>
</section>
""" + cta("Fragen zu einer <em>Behandlung?</em>", "Wir beraten Sie gern persönlich, am Telefon oder vor Ort in der Königstraße 97–99.")


def praxis():
    return phero("Praxis", "Unsere Praxis", "Ein Ort zum <em>Durchatmen.</em>",
                 "Helle Räume über den Dächern der Lübecker Altstadt, ein eigener Trainingsraum und ein Team, das sich Zeit nimmt. Seit 1998 als Praxisgemeinschaft, in der Königstraße schon seit 1989.") + f"""
<section class="sec" style-pt0>
  <div class="wrap polas" data-n="4">
    {pola("behandlungsraum", "Behandlungsraum mit Blick auf die Kirchtürme", "Behandlungsraum mit Liege und Blick auf einen Kirchturm der Altstadt", "l", "l", "q")}
    {pola("geraeteraum", "Training mit Seilzug, Kletterwand und Ball", "Trainingsraum mit Seilzuggeräten, Kletterwand und Gymnastikball", "r", "s", ww=588, hh=870)}
    {pola("wartebereich", "Hier nimmt Sie die Rezeption in Empfang", "Wartebereich der Praxis mit Rezeption", "l2", "", "quer", ww=588, hh=418)}
    {pola("kirche", "Die Aussicht gibt es gratis dazu", "Kirchturm der Lübecker Altstadt im Abendlicht", "r2", "s", ww=528, hh=704)}
  </div>
</section>

<section class="sec sec-soft">
  <div class="wrap">
    <div class="sec-head"><div>
      <h2 class="rv">Eine Praxis mit <em>Geschichte.</em></h2>
      <p class="lead rv rv-d1">Was 1989 mit einer Anstellung begann, ist heute die Praxisgemeinschaft Reinicke und Fox.</p>
    </div></div>
    {hist()}
  </div>
</section>

<section class="sec">
  <div class="wrap split">
    <div class="prose">
      <h2 class="rv">Individuell. Kompetent. <em>Menschlich.</em></h2>
      <p class="lead rv rv-d1" style-mt>In unserer Praxis stehen Sie als Mensch im Mittelpunkt.</p>
      <p class="rv rv-d2">Wir kombinieren fachliche Kompetenz mit einer ganzheitlichen Sichtweise und entwickeln gemeinsam mit Ihnen einen nachhaltigen Therapieplan, der zu Ihrem Alltag passt. Durch regelmäßige Fort- und Weiterbildungen bleiben wir auf dem neuesten Stand.</p>
      <p class="rv rv-d3">Sechs Therapeutinnen und Therapeuten und drei Rezeptionistinnen sorgen dafür, dass vom ersten Anruf an alles reibungslos läuft.</p>
      <div class="btn-row rv rv-d4">{btn(r('team/'), "Das Team kennenlernen")}{btn(r('leistungen/'), "Leistungen", "line")}</div>
    </div>
    <figure class="pola rv" data-r="r" data-w="l" data-ar="quer">{img("inhaberinnen", "Die Inhaberinnen Lydia Fox und Maren Reinicke", multi=False, w=528, h=300)}<figcaption>Maren Reinicke und Lydia Fox, die Inhaberinnen</figcaption></figure>
  </div>
</section>

{welle("zu-red")}
<section class="sec sec-red">
  <div class="wrap">{atem()}</div>
</section>
""" + cta("Lernen Sie uns <em>kennen.</em>", "Am einfachsten bei Ihrem ersten Termin. Wir freuen uns auf Sie in der Königstraße 97–99.")


def patienteninfo():
    mit = [("Ihre Verordnung", "Das Original, unterschrieben von Ihrer Ärztin oder Ihrem Arzt."),
           ("Ihren Befreiungsausweis", "Falls Sie von der Zuzahlung befreit sind."),
           ("Befunde und Berichte", "Zum Beispiel OP-Berichte oder Röntgenbefunde, falls vorhanden."),
           ("Bequeme Kleidung", "In der Sie sich gut bewegen können."),
           ("Ein großes Handtuch", "Für die Liege."),
           ("Etwas Zeit", "Kommen Sie gern ein paar Minuten früher.")]
    mit_html = "".join(f'<li>{I["haken"]}<span><strong>{t}</strong><br>{p}</span></li>' for t, p in mit)
    faq = [
        ("Wie lange ist meine Verordnung gültig?",
         "Die Behandlung muss innerhalb von 28 Kalendertagen nach Ausstellung beginnen. Ist „dringlicher Behandlungsbedarf“ angekreuzt, innerhalb von 14 Tagen. Wird die Behandlung länger als 14 Kalendertage unterbrochen, verliert die Verordnung in der Regel ihre Gültigkeit; Ausnahmen gibt es zum Beispiel bei Krankheit oder Urlaub, wenn sie begründet sind. Sprechen Sie uns im Zweifel an."),
        ("Brauche ich für jede Behandlung ein Rezept?",
         "Für Leistungen, die Ihre Krankenkasse übernehmen soll, brauchen Sie eine ärztliche Verordnung. Präventionsangebote sind keine verordneten Leistungen; dazu beraten wir Sie gern persönlich."),
        ("Was kostet mich die Behandlung als gesetzlich Versicherte oder Versicherter?",
         "Erwachsene zahlen eine gesetzliche Zuzahlung: 10 Prozent der Behandlungskosten und 10 Euro je Verordnung. Kinder und Jugendliche unter 18 Jahren sind von der Zuzahlung für Heilmittel befreit. Die Zuzahlung zahlen Sie bei uns in der Praxis."),
        ("Kann ich mich von der Zuzahlung befreien lassen?",
         "Ja, wenn Ihre Zuzahlungen im Jahr die Belastungsgrenze erreichen: 2 Prozent Ihrer jährlichen Bruttoeinnahmen zum Lebensunterhalt, bei schwerwiegend chronisch Kranken 1 Prozent. Die Befreiung beantragen Sie bei Ihrer Krankenkasse. Legen Sie uns den Befreiungsausweis einfach vor."),
        ("Kommen Sie auch zu mir nach Hause?",
         "Ja, wenn Ihre Ärztin oder Ihr Arzt auf der Verordnung „Hausbesuch: ja“ angekreuzt hat. Rufen Sie uns an, dann stimmen wir Zeiten und Anfahrt ab."),
        ("Ich bin privat versichert oder möchte selbst zahlen. Geht das?",
         "Sprechen Sie uns an. Wir erklären Ihnen gern, wie die Abrechnung in Ihrem Fall abläuft."),
        ("Was ist, wenn ich einen Termin nicht wahrnehmen kann?",
         "Bitte sagen Sie so früh wie möglich ab, telefonisch während der Rezeptionszeiten oder per E-Mail. So können wir den Termin an jemand anderen vergeben."),
    ]
    faq_html = "".join(f"<details class=\"rv\"><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in faq)
    return phero("Patienteninfo", "Gut vorbereitet", "Alles für Ihren <em>ersten Termin.</em>",
                 "Von der Verordnung bis zur Zuzahlung: Hier finden Sie, was Sie vor Ihrer Behandlung wissen sollten. Und wenn doch eine Frage offen bleibt, ruft man am besten kurz an.") + f"""
<section class="sec" style-pt0>
  <div class="wrap">
    <h2 class="rv">So kommen Sie <em>zu uns.</em></h2>
    <ol class="weg rv rv-d1" style-mt2>
      <li><strong>Verordnung holen</strong><p>Ihre Ärztin oder Ihr Arzt stellt eine Heilmittelverordnung aus.</p></li>
      <li><strong>Termin vereinbaren</strong><p>Telefonisch unter {TEL}, per E-Mail oder über das Anfrageformular, am besten gleich nach dem Arztbesuch.</p></li>
      <li><strong>Erster Termin</strong><p>Wir sprechen über Ihre Beschwerden und schauen uns Beweglichkeit und Kraft an.</p></li>
      <li><strong>Behandlungsserie</strong><p>Die verordneten Termine folgen in einem Rhythmus, der zu Ihrer Verordnung passt.</p></li>
    </ol>
  </div>
</section>

<section class="sec sec-soft">
  <div class="wrap split top">
    <div>
      <h2 class="rv">Was Sie <em>mitbringen.</em></h2>
      <ul class="mitbringen rv rv-d1">{mit_html}</ul>
    </div>
    <figure class="pola rv" data-r="r" data-w="l" data-ar="q">{img("wartebereich", "Wartebereich der Praxis mit Rezeption", multi=False, w=588, h=418)}<figcaption>Hier geht es los: unsere Rezeption</figcaption></figure>
  </div>
</section>

<section class="sec">
  <div class="wrap">{rezept()}</div>
</section>

<section class="sec sec-soft">
  <div class="wrap kosten">
    <div>
      <h2 class="rv">Die gesetzliche <em>Zuzahlung.</em></h2>
      <p class="lead rv rv-d1" style-mt>Gesetzlich Versicherte ab 18 Jahren beteiligen sich an den Kosten für Heilmittel. Die Regel ist einfach:</p>
      <p class="rv rv-d2">Die Zuzahlung fällt einmal pro Verordnung an, nicht pro Termin, plus ein Anteil an den Behandlungskosten. Wer im Jahr die Belastungsgrenze erreicht, kann sich bei der Krankenkasse befreien lassen.</p>
      <p class="quelle rv">Quellen: § 32 Abs. 2 und § 61 SGB V (Zuzahlung), § 62 SGB V (Belastungsgrenze). Für Ihre persönliche Belastungsgrenze ist Ihre Krankenkasse zuständig.</p>
    </div>
    <div class="formel rv rv-d1">
      <p class="gl"><b>10&nbsp;%</b><i>der Kosten</i><span>+</span><b>10&nbsp;€</b><i>je Verordnung</i></p>
      <dl>
        <dt>Unter 18</dt><dd>keine Zuzahlung für Heilmittel</dd>
        <dt>Belastungsgrenze</dt><dd>2&nbsp;% der jährlichen Bruttoeinnahmen zum Lebensunterhalt</dd>
        <dt>Chronisch krank</dt><dd>1&nbsp;% bei schwerwiegender chronischer Erkrankung</dd>
        <dt>Befreit?</dt><dd>Befreiungsausweis der Krankenkasse bitte vorlegen</dd>
      </dl>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap split top">
    <div>
      <h2 class="rv">Häufige <em>Fragen.</em></h2>
      <p class="lead rv rv-d1" style-mt>Ihre Frage ist nicht dabei? Unsere Rezeption hilft Ihnen gern weiter.</p>
      <p class="status rv rv-d2" data-open data-state="closed"><span data-open-text>Rezeption</span></p>
      <div class="btn-row rv rv-d3">{btn(TEL_HREF, f"{TEL} anrufen", icon="tel")}</div>
    </div>
    <div class="faq">{faq_html}</div>
  </div>
</section>
""" + cta("Verordnung in der <em>Hand?</em>", "Dann rufen Sie uns am besten gleich an. Je früher, desto leichter finden wir einen passenden Termin.")


def team():
    maren_zeit = [("1986/87", "Ausbildung zur Physiotherapeutin in Berlin"),
                  ("1988", "Praktika in der Endoklinik Wintermoor und im LKH Heiligenhafen"),
                  ("1989", "Angestellte Physiotherapeutin in der Praxis Sabine Jansen, Königstraße"),
                  ("1993", "Übernahme der Praxis"),
                  ("1998", "Gründung der Praxisgemeinschaft mit Matthias Germer und Oliver Haase"),
                  ("2018", "Praxisgemeinschaft mit Oliver Haase"),
                  ("seit 2025", "Praxisgemeinschaft mit Lydia Fox")]
    tl = "".join(f"<li><b>{j}</b><span>{t}</span></li>" for j, t in maren_zeit)
    return phero("Team", "Inhaberinnen und Team", "Gemeinsam für <em>Ihre Gesundheit.</em>",
                 "Wir sind sechs erfahrene Therapeutinnen und Therapeuten mit unterschiedlichen Schwerpunkten, von der klassischen Physiotherapie über manuelle Therapie bis hin zu neurologischen Behandlungen.") + f"""
<section class="sec" style-pt0>
  <div class="wrap owners">
    <article class="owner rv">
      <figure class="media">{img("maren", "Maren Reinicke", multi=False, w=528, h=530)}</figure>
      <div>
        <h3>Maren Reinicke</h3><p class="rolle">Inhaberin · Physiotherapeutin</p>
        <ul class="timeline">{tl}</ul>
      </div>
      <div class="bio">
        <p>Die Stationen haben meine Arbeit geprägt und geben mir bis heute die Grundlage für eine fundierte, patientenorientierte Behandlung. Neben den allgemeinen physiotherapeutischen Leistungen biete ich eine gezielte Behandlung in folgenden Schwerpunkten: Vestibulartherapie (Spezialisierung seit vier Jahren bei Schwindel- und Gleichgewichtsstörungen), Beckenbodentraining, neurologische Behandlungen insbesondere bei MS und Parkinson sowie orthopädische Schwerpunkte unter ganzheitlichen Gesichtspunkten wie Tennisarm und Schulterbeschwerden.</p>
        <div class="chips"><span>Manuelle Therapie</span><span>PNF</span><span>Myofascial Release</span><span>Vestibular-Therapie</span></div>
      </div>
    </article>
    <article class="owner rv rv-d1">
      <figure class="media">{img("lydia", "Lydia Fox", multi=False, w=524, h=530)}</figure>
      <div>
        <h3>Lydia Fox</h3><p class="rolle">Inhaberin · Physiotherapeutin seit 2008 · Manualtherapeutin</p>
        <p style-mt>Ich verfüge über langjährige Erfahrung in der Behandlung akuter und chronischer Beschwerden des Bewegungsapparates. Mein Ziel ist es, Menschen individuell und ganzheitlich zu begleiten: mit Fachkompetenz, Empathie und einem klaren therapeutischen Fokus.</p>
      </div>
      <div class="bio">
        <p>Als ausgebildete Manualtherapeutin behandle ich gezielt Funktionsstörungen an Gelenken, Muskeln und Nerven. Ein besonderer Schwerpunkt meiner Arbeit liegt in der <strong>Kopfschmerztherapie</strong>: Viele Formen von Kopf- und Gesichtsschmerzen haben muskuläre oder funktionelle Ursachen, etwa im Bereich der Halswirbelsäule oder der Kiefergelenke. Zusätzlich begleite ich Menschen mit <strong>neurologischen</strong> Erkrankungen, zum Beispiel nach einem Schlaganfall, bei Parkinson oder Multipler Sklerose. Ziel ist es, Bewegungsfähigkeit, Koordination und Selbstständigkeit im Alltag zu verbessern.</p>
        <div class="chips"><span>Manuelle Therapie</span><span>Kopfschmerztherapie</span><span>Neurologie</span></div>
      </div>
    </article>
  </div>
</section>

<section class="sec sec-soft">
  <div class="wrap split">
    <div class="prose">
      <h2 class="rv">Immer auf dem <em>neuesten Stand.</em></h2>
      <p class="rv rv-d1" style-mt>Durch regelmäßige Fort- und Weiterbildungen bleiben wir immer auf dem neuesten Stand, um Ihnen eine individuelle, wirksame und ganzheitliche Behandlung zu bieten.</p>
      <p class="rv rv-d2">Unterstützt werden wir von unseren drei freundlichen Rezeptionistinnen, die sich um Terminplanung, Organisation und Ihre Fragen kümmern. Sie sorgen dafür, dass vom ersten Kontakt an alles reibungslos läuft und Sie sich bei uns gut aufgehoben fühlen.</p>
      <p class="quote rv rv-d3" style-mt>Was uns verbindet, ist die Freude an unserer Arbeit, der respektvolle Umgang mit unseren Patientinnen und Patienten und das gemeinsame Ziel, Ihre Lebensqualität zu verbessern.</p>
    </div>
    <figure class="pola rv" data-r="r" data-w="l" data-ar="quer">{img("inhaberinnen", "Lydia Fox und Maren Reinicke", multi=False, w=528, h=300)}<figcaption>Lydia Fox und Maren Reinicke</figcaption></figure>
  </div>
</section>
""" + cta("Werden Sie <em>Teil des Teams?</em>", "Wir suchen Physiotherapeutinnen und Physiotherapeuten mit Herz und Verstand. Mehr dazu unter Karriere.")


def fusspflege():
    return phero("Fußpflege", "Professionelle Fußpflege", "Für gepflegte und <em>schöne Füße.</em>",
                 "Unsere Füße tragen uns Tag für Tag durchs Leben, oft schenken wir ihnen jedoch erst Aufmerksamkeit, wenn sie schmerzen. Mit einer regelmäßigen, professionellen Fußpflege tun Sie etwas für Ihr Wohlbefinden und für ein gepflegtes Erscheinungsbild.") + f"""
<section class="sec" style-pt0>
  <div class="wrap split top">
    <div class="prose">
      <p class="lead rv">In unserem Studio erwartet Sie eine fachgerechte und wohltuende medizinische Fußpflege, die individuell auf Ihre Bedürfnisse abgestimmt ist.</p>
      <ul class="pflege rv rv-d1" style-mt2>
        <li>{I["fuss"]}<div><strong>Hornhaut- und Nagelpflege</strong><p>Sanft und gründlich entfernen wir überschüssige Hornhaut, behandeln Hühneraugen und bringen Ihre Nägel in Form.</p></div></li>
        <li>{I["massage"]}<div><strong>Pflegende Fußbäder und Massagen</strong><p>Entspannen Sie sich bei einer wohltuenden Behandlung, die Ihre Füße belebt.</p></div></li>
        <li>{I["herz"]}<div><strong>Abschließende Pflege</strong><p>Mit hochwertigen Cremes und Ölen pflegen wir Ihre Füße, damit sie sich wieder weich und geschmeidig anfühlen.</p></div></li>
      </ul>
      <p class="rv" style-mt2><strong>Bitte beachten:</strong> Wir bieten keine podologischen Behandlungen an. Unsere Leistungen dienen ausschließlich der kosmetischen und medizinischen Pflege und dem Wohlbefinden.</p>
    </div>
    <figure class="media r34 rv">{img("fusspflege", "Handtuch, Holzschale mit warmem Wasser und Rosenblättern, Fußcreme und Bimsstein", "(min-width: 860px) 45vw, 100vw")}{symbol_caption()}</figure>
  </div>
</section>
""" + cta("Termin für die <em>Fußpflege?</em>", "Rufen Sie uns an oder schreiben Sie uns, wir finden einen passenden Termin.")


def karriere():
    vorteile = ["Ein freundliches, kollegiales Team mit echtem Zusammenhalt",
                "Moderne, helle Praxisräume mit aktueller Ausstattung",
                "Vielfältige Behandlungsschwerpunkte (z.&nbsp;B. Manuelle Therapie, Neurologie)",
                "Strukturierte Terminplanung, für dich und deine Patient*innen",
                "Fortbildungsunterstützung und Entwicklungsmöglichkeiten",
                "Flexible Arbeitszeiten (Teilzeit oder Vollzeit möglich)",
                "Übertarifliche Bezahlung je nach Qualifikation"]
    li = "".join(f"<li>{v}</li>" for v in vorteile)
    return phero("Karriere", "Stellenangebote", "Dein <em>Traumjob.</em>",
                 "Du bist Physiotherapeut*in mit Herz und Verstand? Du suchst ein wertschätzendes Arbeitsumfeld, in dem du deine Stärken einbringen und dich weiterentwickeln kannst? Dann bist du bei uns genau richtig!") + f"""
<section class="sec" style-pt0>
  <div class="wrap split top">
    <div class="prose">
      {eyebrow("Was dich bei uns erwartet")}
      <ul class="rv rv-d1">{li}</ul>
    </div>
    <div class="fact rv rv-d2">
      <h3>Klingt gut?</h3>
      <p style-mt>Schreib eine kurze Nachricht oder ruf uns an. Dann verabreden wir uns für ein erstes Kennenlernen.</p>
      <div class="btn-row">{btn(f"mailto:{MAIL}?subject=Bewerbung%20Physiotherapie", "Nachricht schreiben", icon="mail")}{btn(TEL_HREF, TEL, "line", "tel")}</div>
    </div>
  </div>
</section>
"""


def field(fid, label, typ="text", req=False, full=False, extra="", options=None, ph=""):
    star = ' <span class="req" aria-hidden="true">*</span>' if req else ""
    rq = " required" if req else ""
    cls = "field full" if full else "field"
    placeholder = f' placeholder="{ph}"' if ph else ""
    if options:
        ctl = f'<select id="{fid}" name="{fid}"{rq}>' + "".join(f'<option value="{o}">{o}</option>' for o in options) + "</select>"
    elif typ == "textarea":
        ctl = f'<textarea id="{fid}" name="{fid}"{rq}{placeholder}></textarea>'
    else:
        ctl = f'<input id="{fid}" name="{fid}" type="{typ}"{rq}{extra}{placeholder}>'
    return f'<div class="{cls}"><label for="{fid}">{label}{star}</label>{ctl}</div>'


def kontakt():
    form = f"""<form class="form rv" id="anfrage" name="anfrage" method="POST" action="{r('danke/')}" data-netlify="true" netlify-honeypot="bot-field">
      <h2>Termin anfragen</h2>
      {field("name", "Name", req=True, extra=' autocomplete="name"')}
      {field("telefon", "Telefon", "tel", extra=' autocomplete="tel"')}
      {field("email", "E-Mail", "email", req=True, full=True, extra=' autocomplete="email"')}
      {field("anliegen", "Anliegen", options=["Termin mit Verordnung", "Termin als Selbstzahler", "Hausbesuch (nach Verordnung)", "Fußpflege", "Frage"])}
      {field("bereich", "Bereich", options=["Keine Angabe"] + ZONEN + ["Sonstiges"])}
      {field("nachricht", "Nachricht", "textarea", req=True, full=True)}
      <label class="check full"><input type="checkbox" name="einwilligung" required>
        <span>Ich bin einverstanden, dass meine Angaben, einschließlich der Angaben zu meinen Beschwerden, zur Bearbeitung meiner Anfrage verarbeitet werden (Art.&nbsp;9 Abs.&nbsp;2 lit.&nbsp;a DSGVO). Die Einwilligung kann ich jederzeit widerrufen. Es gilt die <a href="{r('datenschutz/')}">Datenschutzerklärung</a>. <span class="req" aria-hidden="true">*</span></span></label>
      <p class="hp"><label>Nicht ausfüllen: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <input type="hidden" name="form-name" value="anfrage">
      <button class="btn btn-red" type="submit">Anfrage senden{I["pfeil"]}</button>
      <p class="full form-note">Pflichtfelder sind mit <span class="req">*</span> markiert. Bitte schicken Sie keine Befunde über das Formular; bringen Sie diese gern zum Termin mit.</p>
    </form>"""
    return phero("Kontakt", "Kontakt und Öffnungszeiten", "Wir freuen uns <em>auf Sie.</em>",
                 "Sie möchten einen Termin buchen oder eine Frage stellen? Unser Team hilft Ihnen gern weiter. Nehmen Sie einfach Kontakt zu uns auf.") + f"""
<section class="sec" style-pt0>
  <div class="wrap split top">
    <div>
      <div class="rv">{contact_list()}</div>
      <h3 class="rv" style-mt2>Rezeption</h3>
      <p class="status rv" data-open data-state="closed"><span data-open-text>Rezeption</span></p>
      <div class="rv">{hours_html()}</div>
      <figure class="media r34 rv" style-mt2>{img("kirche", "Kirchturm der Lübecker Altstadt im Abendlicht", multi=False, w=528, h=704)}</figure>
    </div>
    {form}
  </div>
</section>

<section class="sec sec-soft">
  <div class="wrap split">
    <div class="prose">
      {eyebrow("Anfahrt")}
      <h2 class="rv rv-d1">Königstraße <em>97–99.</em></h2>
      <p class="rv rv-d2">Sie finden uns in der Königstraße in der Lübecker Altstadt.</p>
      <div class="btn-row rv rv-d3">{btn(ROUTE, "Route planen", icon="route", ext=True)}</div>
    </div>
    <div class="media rv" data-embed="{MAP_EMBED}" data-title="Karte: {NAME}">
      <div class="embed-ph"><p>Mit dem Klick auf „Karte laden“ wird Google Maps eingebunden. Dabei werden Daten wie Ihre IP-Adresse an Google übertragen. Mehr in der <a class="link" href="{r('datenschutz/')}#maps">Datenschutzerklärung</a>.</p>
      <button class="btn btn-red" type="button">Karte laden{I["pfeil"]}</button></div>
    </div>
  </div>
</section>
"""


def danke():
    return f"""<section class="phero">{wave()}<div class="wrap">
  {eyebrow("Gesendet")}
  <h1 class="rv rv-d1">Danke, <em>Ihre Anfrage ist da.</em></h1>
  <p class="lead rv rv-d2">Wir melden uns so bald wie möglich. Eilt es? Rufen Sie uns an: <a class="link" href="{TEL_HREF}">{TEL}</a></p>
  <div class="btn-row rv rv-d3">{btn(r(''), "Zur Startseite")}</div>
</div></section>
"""


def impressum():
    return phero("Impressum", "Rechtliches", "Impressum", "Angaben gemäß § 5 Digitale-Dienste-Gesetz (DDG).") + f"""
<section class="sec" style-pt0><div class="wrap legal">
  <h2>Anbieter</h2>
  <p>{NAME}<br>Inhaberinnen: {INHABER}<br>{STRASSE}<br>{ORT}<br>Deutschland</p>
  <h2>Kontakt</h2>
  <p>Telefon: <a href="{TEL_HREF}">{TEL}</a><br>Mobil: <a href="{MOBIL_HREF}">{MOBIL}</a><br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
  <h2>Berufsbezeichnung und berufsrechtliche Regelungen</h2>
  <p>Berufsbezeichnung: Physiotherapeutinnen (verliehen in der Bundesrepublik Deutschland)<br>Berufsrechtliche Regelung: Masseur- und Physiotherapeutengesetz (MPhG)</p>
  <h2>Zuständige Aufsichtsbehörde</h2>
  <p>Gesundheitsamt Lübeck<br>Kronsforder Allee 2–6<br>23560 Lübeck</p>
  <h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
  <p>{INHABER}, Anschrift wie oben</p>
  <h2>Bildnachweis</h2>
  <p>Fotos der Praxis und der Inhaberinnen: {NAME}. Die als „Symbolbild“ gekennzeichneten Therapie-Motive sind mit KI erzeugt (Higgsfield) und zeigen keine Personen oder Räume unserer Praxis.</p>
</div></section>
"""


def datenschutz():
    return phero("Datenschutz", "Rechtliches", "Datenschutz&shy;erklärung", "So gehen wir mit Ihren Daten um.") + f"""
<section class="sec" style-pt0><div class="wrap legal">
  <h2>Auf einen Blick</h2>
  <p>Diese Website setzt keine Cookies und verwendet keine Analyse-, Tracking- oder Werbedienste. Schriften und Bilder liegen auf unserem eigenen Webspace. Google Maps wird erst geladen, wenn Sie das ausdrücklich per Klick möchten. Die Atem-Pause, die Körperkarte und der Rezept-Rechner laufen ausschließlich in Ihrem Browser; dabei wird nichts übertragen oder gespeichert.</p>
  <h2>Verantwortliche</h2>
  <p>{NAME}, {INHABER}<br>{STRASSE}, {ORT}<br>Telefon: {TEL}<br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
  <h2>Hosting und Server-Logfiles</h2>
  <p>Diese Website wird bei Netlify, Inc. (USA) gehostet. Beim Aufruf verarbeitet Netlify technisch notwendige Daten (IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Referrer, Browser und Betriebssystem), um die Seiten auszuliefern und vor Angriffen zu schützen. Rechtsgrundlage ist Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;f DSGVO. Netlify ist nach dem EU-US Data Privacy Framework zertifiziert; mit Netlify besteht ein Vertrag zur Auftragsverarbeitung nach Art.&nbsp;28 DSGVO.</p>
  <h2>Anfrageformular, E-Mail und Telefon</h2>
  <p>Wenn Sie uns über das Formular, per E-Mail oder telefonisch kontaktieren, verarbeiten wir Ihre Angaben (Name, Kontaktdaten, Anliegen und Nachricht), um Ihre Anfrage zu beantworten und Termine zu vereinbaren. Machen Sie dabei Angaben zu Ihren Beschwerden, handelt es sich um Gesundheitsdaten; diese verarbeiten wir auf Grundlage Ihrer Einwilligung (Art.&nbsp;9 Abs.&nbsp;2 lit.&nbsp;a DSGVO), die Sie jederzeit widerrufen können. Im Übrigen gilt Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;b DSGVO. Das Formular wird über den Formulardienst unseres Hosters Netlify übermittelt und dort gespeichert, bis wir es löschen; wir erhalten eine Benachrichtigung per E-Mail. Bitte senden Sie keine Befunde über das Formular.</p>
  <h2 id="maps">Google Maps (nur nach Klick)</h2>
  <p>Auf der Kontaktseite können Sie eine Karte von Google Maps einblenden. Sie wird erst geladen, wenn Sie auf „Karte laden“ klicken. Danach werden Daten wie Ihre IP-Adresse an die Google Ireland Limited, Gordon House, Barrow Street, Dublin&nbsp;4, Irland, übermittelt; dabei kann Google Cookies setzen und Daten in die USA übertragen. Rechtsgrundlage ist Ihre Einwilligung nach Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;a DSGVO und § 25 Abs.&nbsp;1 TDDDG, widerrufbar durch Neuladen der Seite.</p>
  <h2>Ihre Rechte</h2>
  <p>Sie haben das Recht auf Auskunft (Art.&nbsp;15 DSGVO), Berichtigung (Art.&nbsp;16), Löschung (Art.&nbsp;17), Einschränkung der Verarbeitung (Art.&nbsp;18), Datenübertragbarkeit (Art.&nbsp;20) und Widerspruch (Art.&nbsp;21 DSGVO). Eine erteilte Einwilligung können Sie jederzeit widerrufen (Art.&nbsp;7 Abs.&nbsp;3 DSGVO). Zuständige Aufsichtsbehörde ist das Unabhängige Landeszentrum für Datenschutz Schleswig-Holstein (ULD), Holstenstraße 98, 24103 Kiel, www.datenschutzzentrum.de.</p>
  <h2>Verschlüsselung</h2>
  <p>Diese Website nutzt eine SSL/TLS-Verschlüsselung. Eine verschlüsselte Verbindung erkennen Sie an „https://“ in der Adresszeile Ihres Browsers.</p>
  <p><small>Stand: Dezember 2026</small></p>
</div></section>
"""


def nf():
    return f"""<section class="nf">{wave()}<div>
  {eyebrow("Fehler 404", "rv")}
  <h1 class="rv rv-d1">Diese Seite hat sich <em>verrenkt.</em></h1>
  <p class="lead rv rv-d2" style-center>Die Seite gibt es nicht (mehr). Hier geht es zurück in eine bequeme Position.</p>
  <div class="btn-row rv rv-d3">{btn(r(''), "Zur Startseite")}{btn(r('kontakt/'), "Kontakt", "line")}</div>
</div></section>
"""


def build_pages():
    page("index.html", "", "Physiotherapie in der Lübecker Altstadt",
         "Physiotherapie Königstraße in Lübeck seit 1998: Krankengymnastik, Manuelle Therapie, Lymphdrainage, neurologische Behandlungen, Beckenbodentherapie, Hausbesuche und Fußpflege.",
         home, ld=LD)
    page("leistungen/index.html", "leistungen/", "Leistungen",
         "Leistungen der Physiotherapie Königstraße: Krankengymnastik, Manuelle Therapie, neurologische Behandlungen, Lymphdrainage, Massage, Wärme und Kälte, Prävention, Hausbesuche, Beckenboden, KG-Gerät.",
         leistungen)
    page("praxis/index.html", "praxis/", "Unsere Praxis",
         "Die Physiotherapie Königstraße in der Lübecker Altstadt: helle Behandlungsräume, eigener Trainingsraum, Praxisgeschichte seit 1989.",
         praxis)
    page("patienteninfo/index.html", "patienteninfo/", "Patienteninfo: Verordnung, Zuzahlung, erster Termin",
         "Was Sie vor Ihrer Physiotherapie wissen sollten: Gültigkeit der Verordnung, gesetzliche Zuzahlung, Befreiung, was Sie mitbringen, häufige Fragen.",
         patienteninfo)
    page("team/index.html", "team/", "Team und Inhaberinnen",
         "Das Team der Physiotherapie Königstraße: Inhaberinnen Maren Reinicke und Lydia Fox, sechs Therapeutinnen und Therapeuten, drei Rezeptionistinnen.",
         team)
    page("fusspflege/index.html", "fusspflege/", "Fußpflege",
         "Medizinische und kosmetische Fußpflege in der Physiotherapie Königstraße, Lübeck: Hornhaut- und Nagelpflege, Fußbäder, Massagen.",
         fusspflege)
    page("karriere/index.html", "karriere/", "Karriere",
         "Physiotherapeut*in in Lübeck gesucht: kollegiales Team, helle Praxisräume, Fortbildungsunterstützung, flexible Arbeitszeiten, übertarifliche Bezahlung.",
         karriere)
    page("kontakt/index.html", "kontakt/", "Kontakt und Öffnungszeiten",
         "Kontakt zur Physiotherapie Königstraße, Königstraße 97–99, 23552 Lübeck: Telefon 0451 704477, Rezeptionszeiten, Terminanfrage.",
         kontakt)
    page("danke/index.html", None, "Danke", "Ihre Anfrage ist angekommen.", danke, noindex=True)
    page("impressum/index.html", None, "Impressum", "Impressum der Physiotherapie Königstraße, Lübeck.", impressum)
    page("datenschutz/index.html", None, "Datenschutz", "Datenschutzerklärung der Physiotherapie Königstraße: keine Cookies, kein Tracking.", datenschutz)
    page("404.html", None, "Seite nicht gefunden", "Diese Seite wurde nicht gefunden.", nf, noindex=True)


# ------------------------------------------------------------------
# Inline-Stilhilfen (CSP-frei: als Klassen statt style-Attributen)
# ------------------------------------------------------------------
UTIL = {" style-mt0": "", " style-mt2": ' data-u="mt2"', " style-mt": ' data-u="mt"', " style-pt0": ' data-u="pt0"',
        " style-color": ' data-u="hell"', " style-center": ' data-u="center"', " style-cols1": ' data-u="cols1"'}
UTIL_CSS = """
[data-u="mt"]{margin-top:18px}[data-u="mt2"]{margin-top:34px}[data-u="pt0"]{padding-top:0}
.sec-red [data-u="hell"],.cta [data-u="hell"]{color:#f6e3dc}[data-u="center"]{margin-inline:auto}
.services[data-u="cols1"]{grid-template-columns:1fr}
.embed-ph{display:grid;place-items:center;gap:14px;min-height:340px;padding:30px;text-align:center;background:var(--white)}
.embed-ph p{max-width:32em;font-size:.95rem}
[data-embed] iframe{width:100%;height:420px;border:0}
.breath-ring>span{position:relative;z-index:1;display:grid;place-items:center}
"""


def finish(html):
    for k, v in UTIL.items():
        html = html.replace(k, v)
    # Wirbelbreiten als Klassen-Stufen (keine style-Attribute wegen CSP)
    import re
    html = re.sub(r' style-w="([\d.]+)"', lambda m: f' data-w="{round(float(m.group(1)))}"', html)
    return html


def spine_css():
    return "".join(f'.spine i[data-w="{w}"]{{width:{w}px}}' for w in range(6, 24))


# ------------------------------------------------------------------
# Medien, Icons, Netlify
# ------------------------------------------------------------------
def media():
    from PIL import Image, ImageEnhance, ImageFilter
    out = SITE / "assets" / "img"
    out.mkdir(parents=True, exist_ok=True)
    for name in KI_BILDER:
        im = Image.open(CACHE / "ki" / f"{name}.png").convert("RGB")
        for wdt, q in ((960, 76), (1600, 72)):
            im2 = im.resize((wdt, round(im.height * wdt / im.width)), Image.LANCZOS)
            im2.save(out / f"{name}-{wdt}.webp", "WEBP", quality=q, method=6)
    for name in ["inhaberinnen", "maren", "lydia", "behandlungsraum", "geraeteraum", "wartebereich", "kirche"]:
        im = Image.open(CACHE / "echt" / f"{name}.png").convert("RGB")
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
        im.save(out / f"{name}.webp", "WEBP", quality=84, method=6)
    video()
    og = Image.open(CACHE / "ki" / "schulter.png").convert("RGB")
    og = og.resize((1200, round(og.height * 1200 / og.width)), Image.LANCZOS)
    top = max(0, (og.height - 630) // 2)
    og.crop((0, top, 1200, top + 630)).save(out / "og-image.jpg", "JPEG", quality=82, optimize=True)


def video():
    """Hero-Symbolvideo: 6 s KI-Clip (Kling), stumm, als WebM (VP9) und MP4 (H.264), ohne Tonspur."""
    import subprocess
    vd = SITE / "assets" / "video"
    vd.mkdir(parents=True, exist_ok=True)
    src = CACHE / "ki" / "hero.mp4"
    # vor und zurück abspielen: nahtlose Schleife ohne Sprung (12 s)
    vf = "[0:v]scale=-2:900,fps=25,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-an", "-filter_complex", vf, "-c:v", "libvpx-vp9",
                    "-b:v", "0", "-crf", "38", "-row-mt", "1", "-deadline", "good", "-cpu-used", "2", str(vd / "hero.webm")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-an", "-filter_complex", vf, "-c:v", "libx264", "-crf", "27",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(vd / "hero.mp4")], check=True)


def icons():
    import subprocess
    logo = (CACHE / "echt" / "logo-fuchs.svg").read_text()
    fav = logo.replace("currentColor", "#9b1b10").replace("<svg ", '<svg style="background:#fbf6ee;border-radius:20%" ', 1)
    (SITE / "favicon.svg").write_text(logo.replace("currentColor", "#9b1b10"), encoding="utf-8")
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          f"const svg=require('fs').readFileSync('{SITE / 'favicon.svg'}','utf8');"
          + "".join(f"{{const p=await b.newPage({{viewport:{{width:{n},height:{n}}}}});"
                    f"await p.setContent('<body style=\"margin:0;background:#fbf6ee;display:grid;place-items:center;height:{n}px\"><div style=\"width:{int(n * .86)}px\">'+svg+'</div></body>');"
                    f"await p.screenshot({{path:'{SITE / f}'}});}}"
                    for f, n in [("favicon-32.png", 32), ("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)])
          + "await b.close();})()")
    subprocess.run(["node", "-e", js], check=True)
    man = {"name": NAME, "short_name": "Physio Königstraße", "start_url": "/", "display": "standalone",
           "background_color": "#fbf6ee", "theme_color": "#9b1b10",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    (SITE / "site.webmanifest").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    del fav


def copy_kit():
    (SITE / "css").mkdir(parents=True, exist_ok=True)
    (SITE / "js").mkdir(parents=True, exist_ok=True)
    css = (KIT / "css" / "physio.css").read_text(encoding="utf-8") + UTIL_CSS + spine_css() + "\n"
    (SITE / "css" / "physio.css").write_text(css, encoding="utf-8")
    shutil.copy2(KIT / "js" / "physio.js", SITE / "js" / "physio.js")
    fd = SITE / "assets" / "fonts"
    fd.mkdir(parents=True, exist_ok=True)
    for src, dst in [("fraunces-latin-400-normal", "fraunces-400"), ("fraunces-latin-500-normal", "fraunces-500"),
                     ("fraunces-latin-400-italic", "fraunces-400-italic"), ("figtree-latin-400-normal", "figtree-400"),
                     ("figtree-latin-500-normal", "figtree-500"), ("figtree-latin-600-normal", "figtree-600"),
                     ("figtree-latin-700-normal", "figtree-700")]:
        shutil.copy2(KIT / "fonts" / f"{src}.woff2", fd / f"{dst}.woff2")


INDEXABLE = ["", "leistungen/", "praxis/", "patienteninfo/", "team/", "fusspflege/", "karriere/", "kontakt/", "impressum/", "datenschutz/"]


def netlify():
    import base64
    import hashlib
    h = base64.b64encode(hashlib.sha256(b"document.documentElement.classList.add('js')").digest()).decode()
    (SITE / "_headers").write_text(f"""/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; font-src 'self'; style-src 'self'; script-src 'self' 'sha256-{h}'; frame-src https://www.google.com; form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self'

/assets/*
  Cache-Control: public, max-age=2592000
""", encoding="utf-8")
    (SITE / "_redirects").write_text("""# Alte Jimdo-Adressen → neue Seiten (Pfade der alten Seite beim Umzug prüfen)
/dienstleistungen   /leistungen/   301
/dienstleistungen/   /leistungen/   301
/stellenangebote   /karriere/   301
/stellenangebote/   /karriere/   301
/kontakt-und-oeffnungszeiten   /kontakt/   301
/kontakt-und-öffnungszeiten   /kontakt/   301
""", encoding="utf-8")
    urls = "\n".join(f"  <url><loc>{BASE_IDN}{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in INDEXABLE)
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /danke/\n\nSitemap: {BASE_IDN}sitemap.xml\n", encoding="utf-8")


def zip_bauen(ziel):
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(SITE.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(SITE).as_posix())
    return ziel


if __name__ == "__main__":
    SITE.mkdir(parents=True, exist_ok=True)
    LOGO = (CACHE / "echt" / "logo-fuchs.svg").read_text(encoding="utf-8").strip().replace(
        'role="img" aria-label="Logo Physiotherapie Königstraße"', 'aria-hidden="true" focusable="false"')
    copy_kit()
    if "--ohne-medien" not in sys.argv:
        media()
        icons()
    build_pages()
    for path, html in PAGES.items():
        f = SITE / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(finish(html), encoding="utf-8")
    netlify()
    total = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    print(f"{len(PAGES)} Seiten → {SITE}  ({total / 1e6:.2f} MB)")
    if "--zip" in sys.argv:
        z = zip_bauen(ROOT / "auslieferung" / "physio-koenigstrasse-netlify.zip")
        print(f"ZIP {z.stat().st_size / 1e6:.2f} MB → {z}")
