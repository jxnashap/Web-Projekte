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

NAV = [("", "Start"), ("leistungen/", "Leistungen"), ("team/", "Team"), ("fusspflege/", "Fußpflege"),
       ("karriere/", "Karriere"), ("kontakt/", "Kontakt")]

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
  <nav aria-label="Mobile Navigation"><ul>{nav}</ul></nav>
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
    pages = "".join(f'<li><a href="{r(u)}">{n}</a></li>' for u, n in NAV)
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
LEISTUNGEN = [
    ("kg", "Krankengymnastik / Physiotherapie",
     "Gezielte Übungen und manuelle Techniken zur Verbesserung von Beweglichkeit, Kraft und Koordination, bei orthopädischen, chirurgischen oder neurologischen Beschwerden."),
    ("hand", "Manuelle Therapie",
     "Gezielte Behandlung von Funktionsstörungen der Gelenke, Muskeln und Nerven. Mit speziellen Mobilisationstechniken und sanften Griffen arbeiten wir an Beweglichkeit und Schmerzlinderung, individuell angepasst an Ihre Beschwerden."),
    ("neuro", "Neurologische Behandlungen",
     "Für Patientinnen und Patienten mit neurologischen Erkrankungen wie Schlaganfall, Multiple Sklerose, Parkinson oder Nervenschädigungen. Ziel ist die Verbesserung von Bewegungsabläufen, Gleichgewicht, Koordination und Selbstständigkeit im Alltag."),
    ("tropfen", "Lymphdrainage",
     "Sanfte Entstauungstherapie bei Schwellungen, zum Beispiel nach Operationen oder bei chronischen Lymphödemen. Auf Wunsch auch täglich, mit anschließender Kompression und Entstauungsübungen. Den Verlauf machen wir mit Messungen sichtbar."),
    ("massage", "Massagetherapie",
     "Klassische medizinische Massagen zur Lockerung verspannter Muskulatur und zur Förderung der Durchblutung, etwa bei Verspannungen, Stress oder chronischen Schmerzen."),
    ("temp", "Wärme- und Kältetherapie",
     "Gezielte Anwendung von Wärme oder Kälte zur Unterstützung der physiotherapeutischen Behandlung, je nach Beschwerdebild."),
    ("praevention", "Prävention und Gesundheitsförderung",
     "Individuelle Trainingsprogramme zur Vorbeugung von Beschwerden, zum Beispiel bei berufsbedingter Belastung, nach Verletzungen oder zur allgemeinen Stabilisierung des Bewegungsapparats."),
    ("haus", "Hausbesuche (nach Verordnung)",
     "Wenn Sie aus gesundheitlichen Gründen nicht in die Praxis kommen können, bieten wir die Therapie auch bei Ihnen zu Hause an."),
    ("becken", "Beckenbodentherapie",
     "Häufig angewendet bei Beschwerden wie Inkontinenz (Blasen- oder Stuhlinkontinenz), Gebärmuttersenkung, Schmerzen im Beckenbereich oder nachgeburtlichen Veränderungen."),
    ("geraet", "KG-Gerät",
     "Krankengymnastik am Gerät ist ein angeleitetes Training an Geräten, das Kraft, Beweglichkeit und Stabilität verbessert."),
]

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


def svc_cards(items, n=None):
    return "".join(f"""<article class="svc rv rv-d{i % 3 + 1}"><span class="svc-ico">{I[ic]}</span><h3>{t}</h3><p>{p}</p></article>"""
                   for i, (ic, t, p) in enumerate(items[:n] if n else items))


def bodymap():
    # stilisierte Figur (Vorderansicht), Bereiche als Knöpfe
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
    return f"""<div class="bodymap" data-bodymap>
  <svg class="body-svg rv" viewBox="0 0 300 520" role="group" aria-label="Körperkarte: Bereich auswählen">{figur}{zones}</svg>
  <div>
    {eyebrow("Wo zwickt es?")}
    <h2 class="rv rv-d1">Zeigen Sie uns, <em>wo es wehtut.</em></h2>
    <p class="lead rv rv-d2">Tippen Sie auf die Stelle, die Ihnen Beschwerden macht. Wir übernehmen den Bereich in Ihre Anfrage, damit wir uns gut auf Sie vorbereiten können.</p>
    <div class="zones-list rv rv-d3">{''.join(f'<button type="button" data-zone="{z}" aria-pressed="false">{z}</button>' for z in ZONEN)}</div>
    <div class="zone-out" hidden aria-live="polite"><p>Ausgewählt: <strong></strong></p>
      <div class="btn-row" style-mt0><a class="btn btn-red" data-zone-go data-base="{base}" href="{base}#anfrage">Mit diesem Bereich anfragen{I["pfeil"]}</a></div></div>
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
    <p class="small rv" style-mt>Quelle: Heilmittel-Richtlinie, § 15. Im Zweifel rufen Sie uns einfach an.</p>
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


def home():
    jahre = int(TODAY[:4]) - SEIT
    return f"""<section class="hero">
  {wave()}
  <div class="wrap hero-grid">
    <div>
      {eyebrow(f"Physiotherapie in Lübeck seit {SEIT}")}
      <h1 class="rv rv-d1">So beweglich <em>wie ein Fuchs.</em></h1>
      <p class="lead rv rv-d2">Physiotherapie für Ihr Wohlbefinden. Wir begleiten Sie mit individuell abgestimmten Behandlungen auf dem Weg zu mehr Beweglichkeit, Schmerzfreiheit und Lebensqualität.</p>
      <div class="btn-row rv rv-d3">{btn(r('kontakt/') + '#anfrage', "Termin anfragen")}{btn(r('leistungen/'), "Unsere Leistungen", "line")}</div>
      <p class="status rv rv-d4" data-open data-state="closed"><span data-open-text>Rezeption</span></p>
    </div>
    <div class="hero-art rv rv-d2">
      <figure class="blob">{img("schulter", "Physiotherapeut behandelt die Schulter eines Patienten auf der Liege", "(min-width: 860px) 45vw, 90vw", lazy=False)}</figure>
      <span class="sym">Symbolbild</span>
      <div class="hero-badge"><div><strong>seit {SEIT}</strong><span>in der Königstraße<br>in der Altstadt</span></div></div>
    </div>
  </div>
</section>

{welle()}
<section class="sec sec-soft">
  <div class="wrap split">
    <div class="prose">
      {eyebrow("Unsere Praxis")}
      <h2 class="rv rv-d1">Bewegung bedeutet <em>Lebensqualität.</em></h2>
      <p class="lead rv rv-d2">Schmerzen, Verspannungen oder Bewegungseinschränkungen können den Alltag erheblich beeinträchtigen. Genau hier setzen wir an.</p>
      <p class="rv rv-d3">Dabei stehen Ihre persönlichen Bedürfnisse und Ihre Lebensqualität im Mittelpunkt. Wir kombinieren fachliche Kompetenz mit einer ganzheitlichen Sichtweise und entwickeln gemeinsam mit Ihnen einen nachhaltigen Therapieplan, der zu Ihrem Alltag passt.</p>
      <div class="btn-row rv rv-d4">{btn(r('team/'), "Unser Team")}</div>
    </div>
    <figure class="media r43 rv">{img("inhaberinnen", "Die Inhaberinnen Lydia Fox und Maren Reinicke in der Praxis", multi=False, w=528, h=300)}</figure>
  </div>
</section>
{welle("zu-cream")}

<section class="sec" style-pt0>
  <div class="wrap">
    <div class="facts">
      <div class="fact rv"><strong>{jahre}</strong><span>Jahre Physiotherapie in der Königstraße, seit {SEIT}</span></div>
      <div class="fact rv rv-d1"><strong>6</strong><span>erfahrene Therapeutinnen und Therapeuten mit unterschiedlichen Schwerpunkten</span></div>
      <div class="fact rv rv-d2"><strong>3</strong><span>freundliche Rezeptionistinnen für Termine und Ihre Fragen</span></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div>
        {eyebrow("Unsere Hauptleistungen")}
        <h2 class="rv rv-d1">Individuell. Kompetent. <em>Menschlich.</em></h2>
        <p class="lead rv rv-d2">Egal, ob Sie akute Beschwerden haben oder langfristig etwas für Ihre Gesundheit tun möchten: Wir begleiten Sie mit Fachwissen, Erfahrung und Empathie.</p>
      </div>
      <div class="rv">{btn(r('leistungen/'), "Alle Leistungen", "line")}</div>
    </div>
    <div class="services">{svc_cards(LEISTUNGEN, 6)}</div>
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

{welle("zu-red")}
<section class="sec sec-red">
  <div class="wrap">{atem()}</div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><div>
      {eyebrow("Unsere Räume")}
      <h2 class="rv rv-d1">Mitten in der <em>Lübecker Altstadt.</em></h2>
      <p class="lead rv rv-d2">Helle Behandlungsräume mit Blick über die Dächer der Altstadt und ein eigener Trainingsbereich für die Krankengymnastik am Gerät.</p>
    </div></div>
    <div class="gallery">
      <figure class="media rv">{img("behandlungsraum", "Behandlungsraum mit Liege und Blick auf einen Kirchturm der Altstadt", multi=False, w=588, h=564)}</figure>
      <figure class="media rv rv-d1">{img("geraeteraum", "Trainingsraum mit Seilzuggeräten, Kletterwand und Gymnastikball", multi=False, w=588, h=870)}</figure>
      <figure class="media rv rv-d2">{img("wartebereich", "Wartebereich der Praxis mit Rezeption", multi=False, w=588, h=418)}</figure>
    </div>
  </div>
</section>
""" + cta("Bereit für mehr <em>Beweglichkeit?</em>", "Rufen Sie uns an oder schreiben Sie uns. Unsere Rezeption ist Montag bis Donnerstag von 9 bis 12 und 14 bis 18&nbsp;Uhr besetzt, freitags von 9 bis 12&nbsp;Uhr.")


def leistungen():
    return phero("Leistungen", "Dienstleistungen", "Unsere Leistungen <em>im Überblick.</em>",
                 "In unserer Praxis stehen Sie als Mensch im Mittelpunkt. Mit einem individuell abgestimmten Behandlungsplan unterstützen wir Sie dabei, Ihre Beweglichkeit zu verbessern, Schmerzen zu lindern und Ihre Lebensqualität nachhaltig zu steigern.") + f"""
<section class="sec" style-pt0>
  <div class="wrap">
    <div class="services">{svc_cards(LEISTUNGEN)}</div>
    <p class="small rv" style-mt>Unser erfahrenes Team bietet Ihnen ein breites Spektrum an physiotherapeutischen Leistungen: fundiert, persönlich und wirkungsvoll. Ergänzend bieten wir eine <a class="link" href="{r('fusspflege/')}">medizinische Fußpflege</a> an.</p>
  </div>
</section>

<section class="sec sec-soft">
  <div class="wrap split">
    <figure class="media r43 rv">{img("uebung", "Patientin trainiert mit einem Therapieband, die Therapeutin stützt den Ellenbogen", "(min-width: 860px) 50vw, 100vw")}{symbol_caption()}</figure>
    <div class="prose">
      {eyebrow("Schwerpunkte im Team")}
      <h2 class="rv rv-d1">Spezialisiert, <em>wo es zählt.</em></h2>
      <ul class="rv rv-d2">
        <li>Vestibulartherapie bei Schwindel- und Gleichgewichtsstörungen</li>
        <li>Kopfschmerztherapie, zum Beispiel bei Ursachen im Bereich der Halswirbelsäule oder der Kiefergelenke</li>
        <li>Neurologische Behandlungen, insbesondere bei MS und Parkinson</li>
        <li>Beckenbodentraining und Therapie bei Inkontinenzsymptomatiken</li>
        <li>Orthopädische Schwerpunkte unter ganzheitlichen Gesichtspunkten, etwa Tennisarm und Schulterbeschwerden</li>
      </ul>
      <div class="btn-row rv rv-d3">{btn(r('team/'), "Zum Team")}</div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">{rezept()}</div>
</section>
""" + cta("Fragen zu einer <em>Behandlung?</em>", "Wir beraten Sie gern persönlich, am Telefon oder vor Ort in der Königstraße 97–99.")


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
      {eyebrow("Unser Team")}
      <h2 class="rv rv-d1">Immer auf dem <em>neuesten Stand.</em></h2>
      <p class="rv rv-d2">Durch regelmäßige Fort- und Weiterbildungen bleiben wir immer auf dem neuesten Stand, um Ihnen eine individuelle, wirksame und ganzheitliche Behandlung zu bieten.</p>
      <p class="rv rv-d3">Unterstützt werden wir von unseren drei freundlichen Rezeptionistinnen, die sich um Terminplanung, Organisation und Ihre Fragen kümmern. Sie sorgen dafür, dass vom ersten Kontakt an alles reibungslos läuft und Sie sich bei uns gut aufgehoben fühlen.</p>
      <p class="quote rv rv-d4" style-mt>Was uns verbindet, ist die Freude an unserer Arbeit, der respektvolle Umgang mit unseren Patientinnen und Patienten und das gemeinsame Ziel, Ihre Lebensqualität zu verbessern.</p>
    </div>
    <figure class="media r43 rv">{img("inhaberinnen", "Lydia Fox und Maren Reinicke", multi=False, w=528, h=300)}</figure>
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
      <div class="services" style-mt style-cols1>
        <article class="svc rv"><span class="svc-ico">{I["fuss"]}</span><h3>Hornhaut- und Nagelpflege</h3><p>Sanft und gründlich entfernen wir überschüssige Hornhaut, behandeln Hühneraugen und bringen Ihre Nägel in Form.</p></article>
        <article class="svc rv rv-d1"><span class="svc-ico">{I["massage"]}</span><h3>Pflegende Fußbäder und Massagen</h3><p>Entspannen Sie sich bei einer wohltuenden Behandlung, die Ihre Füße belebt.</p></article>
        <article class="svc rv rv-d2"><span class="svc-ico">{I["herz"]}</span><h3>Abschließende Pflege</h3><p>Mit hochwertigen Cremes und Ölen pflegen wir Ihre Füße, damit sie sich wieder weich und geschmeidig anfühlen.</p></article>
      </div>
    </div>
    <div class="prose">
      <figure class="media r34 rv">{img("stillleben", "Gymnastikmatte, Faszienrolle, Massageball und Handtuch auf einer Holzbank", "(min-width: 860px) 45vw, 100vw")}{symbol_caption()}</figure>
      <p class="rv" style-mt><strong>Bitte beachten:</strong> Wir bieten keine podologischen Behandlungen an. Unsere Leistungen dienen ausschließlich der kosmetischen und medizinischen Pflege und dem Wohlbefinden.</p>
    </div>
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
    for name in ["schulter", "uebung", "knie", "stillleben"]:
        im = Image.open(CACHE / "ki" / f"{name}.png").convert("RGB")
        for wdt, q in ((960, 74), (1600, 70)):
            im2 = im.resize((wdt, round(im.height * wdt / im.width)), Image.LANCZOS)
            im2.save(out / f"{name}-{wdt}.webp", "WEBP", quality=q, method=6)
    for name in ["inhaberinnen", "maren", "lydia", "behandlungsraum", "geraeteraum", "wartebereich", "kirche"]:
        im = Image.open(CACHE / "echt" / f"{name}.png").convert("RGB")
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
        im.save(out / f"{name}.webp", "WEBP", quality=84, method=6)
    og = Image.open(CACHE / "ki" / "schulter.png").convert("RGB")
    og = og.resize((1200, round(og.height * 1200 / og.width)), Image.LANCZOS)
    top = max(0, (og.height - 630) // 2)
    og.crop((0, top, 1200, top + 630)).save(out / "og-image.jpg", "JPEG", quality=82, optimize=True)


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


INDEXABLE = ["", "leistungen/", "team/", "fusspflege/", "karriere/", "kontakt/", "impressum/", "datenschutz/"]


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
