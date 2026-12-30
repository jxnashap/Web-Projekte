#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator: Johanna Rotti, UGC-Portfolio. Baukasten „UGC".

Quellen (öffentlich, über die Asset-Bridge geholt, Dezember 2026):
  TikTok @johannarotti  (Profil-JSON + yt-dlp: Bio, Follower, Likes, Videos)
  Instagram @johannarottii (öffentliche /embed/-Ansicht: Name, Follower, 6 neueste Beiträge)
Nur Johannas eigene Inhalte. Clips mit erkennbaren Dritten sind weggelassen
oder so gekürzt, dass keine fremden Personen zu sehen sind. Alle Videos laufen
OHNE Tonspur: Musik auf TikTok ist nur innerhalb der App lizenziert.

Seiten: Start, Portfolio, Leistungen, Kooperationen, Preise, Über mich, Kontakt
(plus Impressum, Datenschutz, Danke, 404).

Aufruf (vom Repo-Root):
    python3 baukaesten/ugc/generatoren/build_johanna_rotti.py [--zip] [--ohne-medien]
"""
import base64
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KIT = ROOT / "baukaesten" / "ugc"
SITE = ROOT / "webseiten" / "johanna-rotti"
CACHE = ROOT / ".preview-cache" / "johanna"
BASE = "https://www.johannarotti.de/"  # [PLATZHALTER] Domain noch offen
TODAY = "2026-12-20"

# ------------------------------------------------------------------
# Fakten (belegt)
# ------------------------------------------------------------------
NAME = "Johanna Rotti"
MAIL = "johannarottmann@gmail.com"          # öffentlich in der TikTok-Bio
TIKTOK = "https://www.tiktok.com/@johannarotti"
INSTA = "https://www.instagram.com/johannarottii/"
STAND = "Dezember 2026"
ZAHLEN = [("18,4K", "Follower auf TikTok"), ("151K", "Likes auf TikTok"),
          ("9.475", "Follower auf Instagram"), ("18,7K", "Aufrufe beim meistgesehenen Video")]

NAV = [("portfolio/", "Portfolio"), ("leistungen/", "Leistungen"), ("kooperationen/", "Kooperationen"),
       ("preise/", "Preise"), ("ueber-mich/", "Über mich"), ("kontakt/", "Kontakt")]

CATS = [("beauty", "Beauty"), ("reise", "Reise &amp; Hotel"), ("homefood", "Home &amp; Food"), ("lifestyle", "Lifestyle")]
CATNAME = {"beauty": "Beauty", "reise": "Reise", "homefood": "Home &amp; Food", "lifestyle": "Lifestyle"}

# TikTok-Clips: id, slug, kategorie, start, dauer, poster-sekunde, titel, text, werbung
CLIPS = [
    ("7616758328139566369", "byrokko", "beauty", 0, 25, 1.0, "Summer with BYROKKO",
     "Strand, Pool, Drogerieregal, Produkt in der Hand: ShineBrown in 25 Sekunden.", True),
    ("7309970855855967520", "thailand-story", "reise", 0, 18, 14.6, "Vom Gate zum Elefanten",
     "Eine Reise als Mini-Story: Flughafen, Dschungel, Schnorcheln, Strand.", False),
    ("7204819652327771398", "zuhause", "homefood", 0, 13, 4.0, "Abendlicht zu Hause",
     "Kerzen, Sofa, Sonnenuntergang: ruhiger Interior-Content im Hochformat.", False),
    ("7282475657135705377", "find-yourself", "reise", 0, 14, 10.5, "Find yourself",
     "Meer, Roller, Infinity-Pool: Reisegefühl in 14 Sekunden.", False),
    ("7290651846740364576", "muffins", "homefood", 0, 8, 6.5, "Backmix im Test",
     "Von der Packung bis zum fertigen Muffin, schnell geschnitten.", False),
    ("7251263605394427162", "schnorcheln", "reise", 3, 16, 2.1, "Inselleben",
     "Sonne, Strand und Abendspaziergang auf der Insel.", False),
    ("7297603999434394913", "eislaufen", "lifestyle", 0, 15, 1.0, "My happy dance",
     "Eiskunstlauf in Schwarz-Weiß: Bewegung, die man nicht wegwischt.", False),
    ("7280522553444060448", "alleine-reisen", "reise", 0, 16, 10.0, "Seeing the world on your own",
     "Koffer packen, losfliegen, ankommen: Solo-Reise als Montage.", False),
    ("7579693757646343446", "look", "lifestyle", 0, 6, 0.6, "Vom Hoodie zum Abendlook",
     "Ein Schnitt, zwei Outfits: kurzer Fashion-Clip.", False),
    ("7373769445124082976", "thailand", "reise", 0, 15, 6.9, "Thailand",
     "Unterwasser, Palmen, Bootstour: Urlaubsgefühl ohne viele Worte.", False),
]
HERO = ["muffins", "byrokko", "find-yourself"]

# Instagram-Fotos (eigene Beiträge), Nr. 04 fehlt bewusst (fremde Personen im Bild)
FOTOS = [
    ("03", "strand", "reise", "Rosa Sand, tierischer Besuch", "Johanna am rosafarbenen Strand neben einem Hirsch"),
    ("05", "terrasse", "reise", "Hotelterrasse am Meer", "Johanna auf einer weißen Hotelterrasse über dem Meer"),
    ("06", "laternen", "homefood", "Dinner unter Laternen", "Johanna in einem Restaurant mit vielen Laternen"),
    ("02", "brille", "lifestyle", "Brille auf, Licht an", "Selfie von Johanna mit Brille"),
]

# ------------------------------------------------------------------
# Icons
# ------------------------------------------------------------------
def svg(path, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{path}</svg>'


I = {
    "pfeil": svg('<path d="M5 12h14M13 6l6 6-6 6"/>', "pfeil"),
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 4.5v15l13-7.5z" fill="currentColor"/></svg>',
    "mail": svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
    "tiktok": svg('<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.6 2.2 4.4 5 4.7"/>'),
    "insta": svg('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/>'),
}

P = ""


def r(target):
    return P + target if target else (P or "./")


def btn(href, label, kind="ink", arrow=True, ext=False):
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="btn btn-{kind}" href="{href}"{tgt}>{label}{I["pfeil"] if arrow else ""}</a>'


def brand():
    return f'<a class="brand" href="{r("")}" aria-label="{NAME}, zur Startseite">Johanna <i>Rotti</i><small>UGC</small></a>'


# ------------------------------------------------------------------
# Gerüst
# ------------------------------------------------------------------
def head(path, title, desc, noindex=False, ld=None):
    url = BASE + path
    canon = "" if noindex else f'<link rel="canonical" href="{url}">\n'
    robots = '<meta name="robots" content="noindex, follow">\n' if noindex else ""
    full = title if title.startswith(NAME) else f"{title} · {NAME}"
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' if ld else ""
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="{desc}">
{robots}{canon}<meta name="theme-color" content="#fff8f4">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/img/og-image.jpg">
<meta property="og:locale" content="de_DE">
<link rel="icon" href="{r('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{r('favicon-32.png')}" sizes="32x32">
<link rel="apple-touch-icon" href="{r('apple-touch-icon.png')}">
<link rel="preload" href="{r('assets/fonts/instrument-serif-400.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r('assets/fonts/dm-sans-400.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r('css/ugc.css')}">
{ldj}<script>document.documentElement.classList.add('js')</script>
</head>
"""


def header(active):
    def cur(u):
        return ' aria-current="page"' if u == active else ""
    nav = "".join(f'<li><a href="{r(u)}"{cur(u)}>{n}</a></li>' for u, n in NAV if u != "kontakt/")
    mnav = f'<li><a href="{r("")}"{cur("")}>Start</a></li>' + "".join(f'<li><a href="{r(u)}"{cur(u)}>{n}</a></li>' for u, n in NAV)
    return f"""<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<header class="hd">
  <div class="wrap hd-in">
    {brand()}
    <nav class="nav" aria-label="Hauptnavigation"><ul>{nav}</ul></nav>
    <a class="hd-cta" href="{r('kontakt/')}"{cur('kontakt/')}>Projekt anfragen</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Menü öffnen"><span></span><span></span><span></span></button>
  </div>
</header>
<div class="mnav" id="mnav" hidden>
  <nav aria-label="Mobile Navigation"><ul>{mnav}</ul></nav>
  {btn(r('kontakt/'), "Projekt anfragen")}
</div>
<main id="inhalt">
"""


def footer():
    pages = "".join(f'<a href="{r(u)}">{n}</a>' for u, n in [("", "Start")] + NAV)
    return f"""</main>
<footer class="ft">
  <div class="wrap">
    <p class="ft-big">Johanna <em>Rotti</em></p>
    <p class="hand" data-u="ft-hand">UGC Creatorin · Video &amp; Foto</p>
    <nav class="ft-pages" aria-label="Seiten">{pages}</nav>
    <div class="ft-grid">
      <nav aria-label="Kanäle"><a href="mailto:{MAIL}">{MAIL}</a><a href="{TIKTOK}" target="_blank" rel="noopener">TikTok</a><a href="{INSTA}" target="_blank" rel="noopener">Instagram</a></nav>
      <nav aria-label="Rechtliches"><a href="{r('impressum/')}">Impressum</a><a href="{r('datenschutz/')}">Datenschutz</a></nav>
      <span>© <span data-year>2026</span> {NAME}</span>
    </div>
  </div>
</footer>
<script src="{r('js/ugc.js')}" defer></script>
</body>
</html>
"""


PAGES = {}


def page(path, active, title, desc, body, noindex=False, ld=None):
    global P
    P = "/" if path == "404.html" else "../" * path.count("/")
    PAGES[path] = head(path.replace("index.html", ""), title, desc, noindex, ld) + header(active) + body() + footer()


# ------------------------------------------------------------------
# Bausteine
# ------------------------------------------------------------------
def vid_src(slug):
    return r(f"assets/video/{slug}.mp4")


def poster(slug):
    return r(f"assets/video/{slug}.webp")


def clip(slug):
    return next(c for c in CLIPS if c[1] == slug)


def phone_video(slug, eager=False):
    c = clip(slug)
    pre = "metadata" if eager else "none"
    return (f'<video data-auto muted loop playsinline preload="{pre}" poster="{poster(slug)}" width="480" height="854" aria-hidden="true">'
            f'<source src="{vid_src(slug)}" type="video/mp4"></video>')


def tile(c, i):
    vid, slug, cat, _s, dur, _p, t, text, wb = c
    wbtag = '<span class="tag wb">Werbung</span>' if wb else ""
    d = f"rv-d{i % 3 + 1}"
    return f"""<div class="rv {d}" data-cat="{cat}">
  <button class="phone" type="button" data-lb="{vid_src(slug)}" data-poster="{poster(slug)}" data-t="{t}" data-p="{text}" aria-label="Video groß ansehen: {t}">
    {phone_video(slug)}
    <span class="tag">{CATNAME[cat]}</span>{wbtag}
    <span class="cap">{t}</span>
    <span class="play"><span>{I["play"]}</span></span>
  </button>
</div>"""


def foto(f, i):
    nr, slug, cat, cap, alt = f
    return f"""<figure class="post rv rv-d{i % 3 + 1}" data-cat="{cat}">
  <span class="tag">{CATNAME[cat]}</span>
  <img src="{r('assets/img/' + slug + '.webp')}" alt="{alt}" width="720" height="900" loading="lazy" decoding="async">
  <figcaption>{cap}</figcaption>
</figure>"""


# ------------------------------------------------------------------
# Startseite
# ------------------------------------------------------------------
def lightbox():
    return f"""
<div class="lb" id="lb" role="dialog" aria-modal="true" aria-labelledby="lb-t" hidden>
  <div class="lb-in">
    <video controls playsinline muted loop width="480" height="854"></video>
    <div class="lb-txt">
      <h3 id="lb-t" data-lb-t></h3>
      <p data-lb-p></p>
      <p class="small" data-u="hell">Ohne Ton. Das Original mit Musik gibt es auf <a class="link" href="{TIKTOK}" target="_blank" rel="noopener">TikTok</a>.</p>
    </div>
    <button class="lb-x" type="button" aria-label="Video schließen">×</button>
  </div>
</div>
"""


def phero(crumb, kicker, h1, lead, note=""):
    n = f'<p class="note rv rv-d3">{note}</p>' if note else ""
    return f"""<section class="phero"><div class="wrap">
  <nav class="crumbs rv" aria-label="Brotkrumen"><a href="{r('')}">Start</a><span aria-hidden="true">/</span><span>{crumb}</span></nav>
  <p class="kicker rv rv-d1">{kicker}</p>
  <h1 class="rv rv-d1">{h1}</h1>
  <p class="lead rv rv-d2">{lead}</p>
  {n}
</div></section>
"""


def cta_band(nxt=None):
    weiter = f'<a class="next" href="{r(nxt[0])}">Weiter: {nxt[1]}{I["pfeil"]}</a>' if nxt else ""
    return f"""
<section class="cta-band">
  <div class="wrap">
    <div>
      <p class="hand rv">Lust auf ein Projekt?</p>
      <h2 class="rv rv-d1">Lasst uns <em>was drehen.</em></h2>
    </div>
    <div class="cta-acts rv rv-d2">{btn(r('kontakt/'), "Projekt anfragen")}{weiter}</div>
  </div>
</section>
"""


def nums_section(intro=True):
    nums = "".join(f'<div class="rv rv-d{i % 3 + 1}"><strong>{z}</strong><span>{l}</span></div>' for i, (z, l) in enumerate(ZAHLEN))
    return f"""
<section class="sec sec-ink" aria-label="Reichweite">
  <div class="wrap">
    <div class="nums">{nums}</div>
    <p class="small rv" data-u="hell-mt">Öffentliche Zahlen meiner Profile, Stand {STAND}. Bei UGC zählt aber vor allem das Video selbst: Ihr postet es auf euren Kanälen.</p>
  </div>
</section>
"""


def home():
    fan = "".join(f'<div class="phone">{phone_video(s, eager=True)}</div>' for s in HERO)
    stats = "".join(f"<span><b>{z}</b>{l}</span>" for z, l in ZAHLEN[:3])
    ticker_items = ["Beauty &amp; Pflege", "Reise &amp; Hotels", "Food &amp; Backen", "Interior", "Fashion",
                    "Drogerie-Produkte", "Unboxing", "Sport &amp; Eislaufen"]
    ticker = "".join(f"<li>{t}</li>" for t in ticker_items * 2)
    picks = [clip(x) for x in ["thailand-story", "zuhause", "eislaufen"]]
    grid = "".join(tile(c, i) for i, c in enumerate(picks))
    ways = [("portfolio/", "Portfolio", "Alle Videos und Fotos, sortiert nach Beauty, Reise, Home &amp; Food und Lifestyle."),
            ("leistungen/", "Leistungen", "Produktvideos, Unboxing, Hotel- und Food-Content, Fotos und Rohmaterial. Plus der Ablauf."),
            ("kooperationen/", "Kooperationen", "Summer with BYROKKO: wie ein Marken-Clip bei mir aufgebaut ist."),
            ("preise/", "Preise &amp; Rechte", "Mein Preis-Zettel und was organische Nutzung, Paid Ads und Whitelisting bedeuten."),
            ("ueber-mich/", "Über mich", "Wer hinter der Kamera steht und was mich glücklich macht.")]
    wl = "".join(f'<li class="rv"><a href="{r(u)}"><span class="n">{i:02d}</span><span><strong>{t}</strong><p>{d}</p></span>{I["pfeil"]}</a></li>'
                 for i, (u, t, d) in enumerate(ways, 1))
    return f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <p class="kicker rv">UGC · Video &amp; Foto im Hochformat</p>
      <h1 class="rv rv-d1">Johanna <em>Rotti</em><span class="hand">Content, der sich echt anfühlt.</span></h1>
      <p class="lead rv rv-d2">Ich drehe Produktvideos, Reise-Content und kleine Alltagsgeschichten. So, wie man sie auf TikTok und Instagram wirklich anschaut: nah dran, ehrlich und mit einem Einstieg, der hängen bleibt.</p>
      <div class="stats rv rv-d3">{stats}</div>
      <div class="btn-row rv rv-d3">{btn(r('kontakt/'), "Projekt anfragen")}{btn(r('portfolio/'), "Portfolio ansehen", "line", False)}</div>
    </div>
    <div class="fan rv rv-d2" aria-label="Drei Beispielvideos von Johanna">
      {fan}
      <span class="sticker s1" aria-hidden="true">Food</span>
      <span class="sticker s2" aria-hidden="true">Travel</span>
      <span class="sticker s3" aria-hidden="true">Beauty</span>
    </div>
  </div>
</section>

<div class="ticker" aria-hidden="true"><ul>{ticker}</ul></div>

<section class="sec">
  <div class="wrap">
    <div class="head">
      <div>
        <p class="kicker rv">Ausgewählt</p>
        <h2 class="rv rv-d1">Ein kleiner <em>Vorgeschmack.</em></h2>
      </div>
      <a class="next rv rv-d2" href="{r('portfolio/')}">Ganzes Portfolio{I["pfeil"]}</a>
    </div>
    <div class="grid">
      {grid}
      <a class="more more-ink rv rv-d1" href="{r('portfolio/')}"><span class="hand">{len(CLIPS) + len(FOTOS)} Beiträge</span><strong>Zum ganzen Portfolio</strong>{I["pfeil"]}</a>
    </div>
  </div>
</section>

<section class="sec sec-paper">
  <div class="wrap">
    <div class="head">
      <div>
        <p class="kicker rv">Hier entlang</p>
        <h2 class="rv rv-d1">Was ihr hier <em>findet.</em></h2>
      </div>
      <p class="note rv rv-d2">einfach reinklicken</p>
    </div>
    <ul class="ways">{wl}</ul>
  </div>
</section>
{nums_section()}
{cta_band()}
{lightbox()}
"""


def portfolio():
    items, fi = [], iter(FOTOS)
    for i, c in enumerate(CLIPS):
        items.append(tile(c, i))
        if i in (2, 5, 7, 9):
            f = next(fi, None)
            if f:
                items.append(foto(f, i))
    counts = {k: sum(1 for c in CLIPS if c[2] == k) + sum(1 for f in FOTOS if f[2] == k) for k, _ in CATS}
    total = len(CLIPS) + len(FOTOS)
    fbtn = f'<button type="button" data-f="alle" aria-pressed="true">Alle<span>{total}</span></button>' + "".join(
        f'<button type="button" data-f="{k}" aria-pressed="false">{n}<span>{counts[k]}</span></button>' for k, n in CATS)
    return phero("Portfolio", "Portfolio", "Was ich so <em>drehe.</em>",
                 "Eine Auswahl aus meinen Kanälen. Filtert nach Thema und tippt auf ein Video, um es groß anzuschauen.") + f"""
<section class="sec" id="portfolio" data-u="pt0">
  <div class="wrap">
    <div class="filter rv" data-filter role="group" aria-label="Portfolio filtern" data-u="mb">{fbtn}</div>
    <p class="sr-only" data-filter-status aria-live="polite"></p>
    <div class="grid" data-grid>
      {"".join(items)}
      <a class="more rv" href="{TIKTOK}" target="_blank" rel="noopener"><span class="hand">noch mehr?</span><strong>Alle Videos auf TikTok</strong>{I["pfeil"]}</a>
      <a class="more more-ink rv rv-d1" href="{r('kontakt/')}"><span class="hand">euer Produkt hier?</span><strong>Lasst uns was drehen</strong>{I["pfeil"]}</a>
    </div>
    <p class="quelle rv">Alle Videos und Fotos stammen aus meinen eigenen Kanälen <a class="link" href="{TIKTOK}" target="_blank" rel="noopener">@johannarotti</a> auf TikTok und <a class="link" href="{INSTA}" target="_blank" rel="noopener">@johannarottii</a> auf Instagram. Hier laufen sie ohne Ton, die Originale mit Musik gibt es dort.</p>
  </div>
</section>
{cta_band(("kooperationen/", "Kooperationen"))}
{lightbox()}
"""


def kooperationen():
    by = clip("byrokko")
    return phero("Kooperationen", "Kooperationen", "Für Marken <em>gedreht.</em>",
                 "So sieht es aus, wenn ich ein Produkt vorstelle: mit Hook, Gefühl, Kaufort und Produkt in der Hand.") + f"""
<section class="sec sec-ink" id="kooperation">
  <div class="wrap case">
    <button class="phone rv" type="button" data-lb="{vid_src('byrokko')}" data-poster="{poster('byrokko')}" data-t="{by[6]}" data-p="{by[7]}" aria-label="Video groß ansehen: {by[6]}">
      {phone_video('byrokko')}
      <span class="tag">Beauty</span><span class="tag wb">Werbung</span>
      <span class="play"><span>{I["play"]}</span></span>
    </button>
    <div>
      <p class="kicker rv">BYROKKO · ShineBrown</p>
      <h2 class="rv rv-d1">Summer with <em>BYROKKO</em></h2>
      <p class="lead rv rv-d2">Für BYROKKO habe ich ShineBrown vorgestellt, als es neu bei Rossmann und dm ins Regal kam. Ein Clip, der Sommergefühl und Kaufort zusammenbringt.</p>
      <ol class="beats rv rv-d2">
        <li><b>0 s</b><div><strong>Hook</strong>Sommer am Meer, Titel „Summer with BYROKKO“: in der ersten Sekunde ist klar, worum es geht.</div></li>
        <li><b>5 s</b><div><strong>Gefühl</strong>Beine im Pool, Sonne auf der Haut. Das Ergebnis, das man sich wünscht.</div></li>
        <li><b>13 s</b><div><strong>Kaufort</strong>Das Regal „Sonnenpflege“ in der Drogerie. Man sieht sofort, wo es das Produkt gibt.</div></li>
        <li><b>20 s</b><div><strong>Produkt</strong>ShineBrown in der Hand, dann ab in den Einkaufswagen.</div></li>
      </ol>
      <p class="rv"><span class="wb-hinweis">Werbung</span> <span class="small" data-u="hell">7.311 Aufrufe und 1.050 Likes auf TikTok, Stand {STAND}</span></p>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="head">
      <div>
        <p class="kicker rv">Warum UGC</p>
        <h2 class="rv rv-d1">Wirkt wie eine <em>Empfehlung.</em></h2>
      </div>
    </div>
    <ul class="offer">
      <li class="rv"><span class="n">01</span><div><strong>Echte Person, echter Alltag</strong><p>Euer Produkt taucht in meinem Leben auf, nicht in einem Studio. Genau so schauen Menschen auf TikTok und Instagram zu.</p></div></li>
      <li class="rv"><span class="n">02</span><div><strong>Für eure Kanäle gemacht</strong><p>Ihr bekommt die Videos als Datei und postet sie selbst, als Beitrag, Reel oder Anzeige. Meine Reichweite ist ein Bonus, nicht die Bedingung.</p></div></li>
      <li class="rv"><span class="n">03</span><div><strong>Schnell zu testen</strong><p>Mit mehreren Hooks und Rohmaterial könnt ihr in Anzeigen ausprobieren, welcher Einstieg am besten läuft.</p></div></li>
      <li class="rv"><span class="n">04</span><div><strong>Sauber gekennzeichnet</strong><p>Wo ich selbst poste, ist Werbung als Werbung markiert. Das schützt euch und mich.</p></div></li>
    </ul>
  </div>
</section>
{nums_section()}
{cta_band(("leistungen/", "Leistungen"))}
{lightbox()}
"""


def leistungen():
    leistungen = [
        ("Produktvideos", "Euer Produkt im echten Alltag: Anwendung, Ergebnis, ehrlicher Eindruck. Im Hochformat für TikTok, Reels und Shorts."),
        ("Unboxing &amp; erster Eindruck", "Paket auf, Produkt raus, erste Reaktion. Kurz, nah dran und ohne Hochglanz."),
        ("Hotel- &amp; Reise-Content", "Zimmer, Pool, Frühstück, Umgebung: Ich zeige, wie sich ein Aufenthalt anfühlt. Reisen ist mein liebstes Thema."),
        ("Food &amp; Gastro", "Vom Backmix bis zum Restaurantabend. Appetitlich gefilmt und schnell geschnitten."),
        ("Fotos", "Produkt- und Lifestylefotos passend zum Video, für Feed, Onlineshop und Anzeigen."),
        ("Rohmaterial &amp; Hook-Varianten", "Auf Wunsch bekommt ihr Rohmaterial und mehrere Einstiege, damit ihr in Anzeigen testen könnt, was am besten läuft."),
    ]
    offer = "".join(f'<li class="rv"><span class="n">{i:02d}</span><div><strong>{t}</strong><p>{p}</p></div></li>'
                    for i, (t, p) in enumerate(leistungen, 1))
    ablauf = [
        ("Anfrage", "Ihr erzählt mir über das Formular, worum es geht: Produkt, Ziel, Plattform und Zeitraum."),
        ("Idee &amp; Angebot", "Ich schicke euch Ideen für Hooks und Szenen und ein Angebot, das zu eurem Umfang passt."),
        ("Dreh &amp; Schnitt", "Ihr schickt mir das Produkt. Ich drehe, schneide und achte darauf, dass es nach mir aussieht und nicht nach Werbespot."),
        ("Lieferung", "Ihr bekommt die fertigen Dateien im vereinbarten Format. Feedback arbeite ich wie abgesprochen ein."),
    ]
    flow = "".join(f'<li class="rv rv-d{i % 3 + 1}"><strong>{t}</strong><p>{p}</p></li>' for i, (t, p) in enumerate(ablauf))
    return phero("Leistungen", "Leistungen", "Was ihr <em>bekommt.</em>",
                 "Alles im Hochformat und aus einer Hand: von der Idee über den Dreh bis zur fertigen Datei.",
                 "Was genau dazugehört, stimmen wir für jedes Projekt ab.") + f"""
<section class="sec" data-u="pt0">
  <div class="wrap">
    <ul class="offer">{offer}</ul>
  </div>
</section>

<section class="sec sec-paper" id="ablauf">
  <div class="wrap">
    <div class="head">
      <div>
        <p class="kicker rv">Ablauf</p>
        <h2 class="rv rv-d1">So arbeiten wir <em>zusammen.</em></h2>
      </div>
    </div>
    <ol class="flow">{flow}</ol>
  </div>
</section>
{cta_band(("preise/", "Preise &amp; Rechte"))}
"""


def preise():
    zettel = [
        ("Video", [("1 UGC-Video, 15 bis 30 Sek.", "auf Anfrage"), ("Paket mit 3 Videos", "auf Anfrage")]),
        ("Foto", [("Produkt- oder Lifestylefotos", "auf Anfrage")]),
        ("Extras", [("Zusätzliche Hooks", "+"), ("Rohmaterial", "+"), ("Nutzung für Paid Ads", "+"),
                    ("Whitelisting / Spark Ads", "+"), ("Express-Lieferung", "+")]),
    ]
    zl = "".join(f"<dt>{g}</dt>" + "".join(f"<dd><span>{a}</span><i></i><span>{b}</span></dd>" for a, b in rows) for g, rows in zettel)
    rechte = [
        ("Organische Nutzung", "Ihr postet das Video auf euren eigenen Kanälen, auf der Website oder im Shop."),
        ("Paid Ads", "Ihr schaltet das Video als Anzeige. Wie lange, legen wir fest, zum Beispiel 3, 6 oder 12 Monate."),
        ("Whitelisting / Spark Ads", "Die Anzeige läuft über meinen Account und wirkt wie ein normaler Beitrag von mir."),
        ("Wem gehört das Video?", "Ohne Vereinbarung bleiben die Rechte bei mir. Was ihr wie lange nutzen dürft, halten wir vorher schriftlich fest."),
    ]
    rl = "".join(f'<div class="rv"><strong>{t}</strong><p>{p}</p></div>' for t, p in rechte)
    return phero("Preise", "Preise &amp; Nutzungsrechte", "Fair <em>abgesprochen.</em>",
                 "Der Preis hängt davon ab, wie viele Videos ihr braucht und wie ihr sie nutzen wollt. Deshalb gibt es ein Angebot, das genau zu eurem Projekt passt.") + f"""
<section class="sec" id="preise" data-u="pt0">
  <div class="wrap zettel-wrap">
    <div class="zettel rv">
      <h2 class="zettel-h">Pakete</h2>
      <p class="sub">mein Preis-Zettel</p>
      <dl>{zl}</dl>
      <p class="summe">Euer Angebot kommt nach dem Briefing.</p>
    </div>
    <div>
      <p class="kicker rv">Nutzungsrechte kurz erklärt</p>
      <div class="rechte">{rl}</div>
    </div>
  </div>
</section>
{cta_band(("ueber-mich/", "Über mich"))}
"""


def ueber_mich():
    return f"""
<section class="sec sec-paper about-top">
  <div class="wrap about">
    <figure class="portrait rv">
      <img src="{r('assets/img/portrait.webp')}" alt="Schwarz-Weiß-Porträt von Johanna" width="720" height="900" fetchpriority="high" decoding="async">
      <figcaption class="note">Hi, das bin ich!</figcaption>
    </figure>
    <div>
      <nav class="crumbs rv" aria-label="Brotkrumen"><a href="{r('')}">Start</a><span aria-hidden="true">/</span><span>Über mich</span></nav>
      <p class="kicker rv">Über mich</p>
      <h1 class="rv rv-d1">Hi, ich bin <em>Johanna.</em></h1>
      <p class="lead rv rv-d2">Auf TikTok heiße ich Johanna Rotti, auf Instagram Johanna Marie. Ich filme, was mich glücklich macht: Reisen nach Bali, Thailand und Ibiza, Tage am Meer, Backen, mein Zuhause und das Eislaufen.</p>
      <p class="rv rv-d2">Genau das macht UGC aus: Menschen sehen jemanden wie sich selbst und keine Werbeanzeige. Für eure Marke heißt das: Ich zeige euer Produkt so, wie ich es selbst benutzen würde.</p>
      <ul class="facts rv rv-d3">
        <li><b>Basis</b><span>[PLATZHALTER Stadt]</span></li>
        <li><b>Themen</b><span>Beauty, Reisen, Food, Interior, Lifestyle</span></li>
        <li><b>Formate</b><span>Hochformat-Videos, Fotos, Rohmaterial</span></li>
        <li><b>Kanäle</b><span><a class="link" href="{TIKTOK}" target="_blank" rel="noopener">TikTok</a> und <a class="link" href="{INSTA}" target="_blank" rel="noopener">Instagram</a></span></li>
      </ul>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="head">
      <div>
        <p class="kicker rv">Was ich mag</p>
        <h2 class="rv rv-d1">Mein <em>Feed</em> in vier Bildern.</h2>
      </div>
      <p class="note rv rv-d2">alles von meinem Instagram</p>
    </div>
    <div class="grid">{"".join(foto(f, i) for i, f in enumerate(FOTOS))}</div>
  </div>
</section>
{nums_section()}
{cta_band(("kontakt/", "Kontakt"))}
"""


def kontakt():
    chips = "".join(f'<label><input type="checkbox" name="content-art[]" value="{v}"><span>{v}</span></label>'
                    for v in ["Produktvideo", "Unboxing", "Hotel / Reise", "Food / Gastro", "Fotos", "Rohmaterial"])
    return phero("Kontakt", "Kontakt", "Lasst uns <em>was drehen.</em>",
                 "Erzählt mir kurz von eurem Produkt. Ich melde mich mit Ideen und einem Angebot.") + f"""
<section class="sec" id="kontakt" data-u="pt0">
  <div class="wrap kontakt">
    <div>
      <div class="direkt rv">
        <a href="mailto:{MAIL}">{I["mail"]}{MAIL}</a>
        <a href="{TIKTOK}" target="_blank" rel="noopener">{I["tiktok"]}@johannarotti</a>
        <a href="{INSTA}" target="_blank" rel="noopener">{I["insta"]}@johannarottii</a>
      </div>
      <ol class="steps rv rv-d1">
        <li><b>1</b>Ihr schickt das Formular ab.</li>
        <li><b>2</b>Ich melde mich per E-Mail mit Ideen und Fragen.</li>
        <li><b>3</b>Ihr bekommt ein Angebot, das zu eurem Umfang passt.</li>
      </ol>
    </div>
    <form class="form rv" id="anfrage" name="anfrage" method="POST" action="{r('danke/')}" data-netlify="true" netlify-honeypot="bot-field">
      <input type="hidden" name="form-name" value="anfrage">
      <p class="hp"><label>Nicht ausfüllen: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <div class="field"><label for="f-marke">Marke / Unternehmen <span class="req" aria-hidden="true">*</span></label><input id="f-marke" name="marke" required autocomplete="organization"></div>
      <div class="field"><label for="f-name">Dein Name <span class="req" aria-hidden="true">*</span></label><input id="f-name" name="name" required autocomplete="name"></div>
      <div class="field"><label for="f-mail">E-Mail <span class="req" aria-hidden="true">*</span></label><input id="f-mail" name="email" type="email" required autocomplete="email"></div>
      <div class="field"><label for="f-web">Website oder Shop</label><input id="f-web" name="website" type="url" placeholder="https://" autocomplete="url"></div>
      <div class="field full"><label for="f-produkt">Produkt <span class="req" aria-hidden="true">*</span></label><input id="f-produkt" name="produkt" required placeholder="Was soll ich zeigen?"></div>
      <fieldset class="field full"><legend>Was braucht ihr?</legend><div class="chips">{chips}</div></fieldset>
      <div class="field"><label for="f-nutzung">Nutzung</label><select id="f-nutzung" name="nutzung"><option>Noch offen</option><option>Nur organisch</option><option>Paid Ads</option><option>Whitelisting / Spark Ads</option></select></div>
      <div class="field"><label for="f-budget">Budget</label><select id="f-budget" name="budget"><option>Noch offen</option><option>bis 250 €</option><option>250 bis 500 €</option><option>500 bis 1.000 €</option><option>über 1.000 €</option></select></div>
      <div class="field full"><label for="f-zeit">Zeitraum</label><input id="f-zeit" name="zeitraum" placeholder="z. B. Videos bis Mitte März"></div>
      <div class="field full"><label for="f-msg">Nachricht</label><textarea id="f-msg" name="nachricht" placeholder="Ziel, Zielgruppe, Ideen, Links"></textarea></div>
      <label class="check full"><input type="checkbox" name="datenschutz" value="ja" required><span>Ich bin einverstanden, dass meine Angaben zur Bearbeitung der Anfrage gespeichert werden. Mehr dazu in der <a href="{r('datenschutz/')}">Datenschutzerklärung</a>. <span class="req" aria-hidden="true">*</span></span></label>
      <button class="btn btn-rose full" type="submit">Anfrage senden{I["pfeil"]}</button>
    </form>
  </div>
</section>
"""


def danke():
    return f"""<section class="nf"><div>
  <p class="kicker rv">Gesendet</p>
  <h1 class="rv rv-d1">Danke, <em>ich melde mich!</em></h1>
  <p class="lead rv rv-d2" data-u="center">Eure Anfrage ist angekommen. Ich schaue sie mir an und antworte per E-Mail.</p>
  <div class="btn-row rv rv-d3">{btn(r(''), "Zur Startseite")}</div>
</div></section>
"""


def impressum():
    return phero("Impressum", "Rechtliches", "Impressum", "Angaben gemäß § 5 Digitale-Dienste-Gesetz (DDG).") + f"""
<section class="sec" data-u="pt0"><div class="wrap legal">
  <h2>Anbieterin</h2>
  <p>Johanna [PLATZHALTER Nachname]<br>[PLATZHALTER Straße und Hausnummer]<br>[PLATZHALTER PLZ und Ort]<br>Deutschland</p>
  <h2>Kontakt</h2>
  <p>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
  <h2>Umsatzsteuer</h2>
  <p>[PLATZHALTER: Umsatzsteuer-Identifikationsnummer nach § 27a UStG oder Hinweis auf Kleinunternehmerregelung]</p>
  <h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
  <p>Johanna [PLATZHALTER Nachname], Anschrift wie oben</p>
  <h2>Bild- und Videonachweis</h2>
  <p>Alle Fotos und Videos: Johanna Rotti, aus den eigenen Kanälen auf TikTok und Instagram. Genannte Marken und Produkte gehören ihren jeweiligen Inhaberinnen und Inhabern. Beiträge aus Kooperationen sind als Werbung gekennzeichnet.</p>
  <h2>Haftung für Links</h2>
  <p>Diese Website verlinkt auf TikTok und Instagram. Für die Inhalte dort sind die jeweiligen Betreiber verantwortlich.</p>
</div></section>
"""


def datenschutz():
    return phero("Datenschutz", "Rechtliches", "Datenschutz&shy;erklärung", "So gehe ich mit euren Daten um.") + f"""
<section class="sec" data-u="pt0"><div class="wrap legal">
  <h2>Auf einen Blick</h2>
  <p>Diese Website setzt keine Cookies und verwendet keine Analyse-, Tracking- oder Werbedienste. Schriften, Fotos und Videos liegen auf dem eigenen Webspace; es werden keine Inhalte von TikTok, Instagram oder anderen Anbietern eingebettet. Links zu TikTok und Instagram sind normale Links: Erst wenn ihr darauf klickt, verlasst ihr diese Website.</p>
  <h2>Verantwortliche</h2>
  <p>Johanna [PLATZHALTER Nachname]<br>[PLATZHALTER Anschrift]<br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
  <h2>Hosting und Server-Logfiles</h2>
  <p>Diese Website wird bei Netlify, Inc. (USA) gehostet. Beim Aufruf verarbeitet Netlify technisch notwendige Daten (IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Referrer, Browser und Betriebssystem), um die Seiten auszuliefern und vor Angriffen zu schützen. Rechtsgrundlage ist Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;f DSGVO. Netlify ist nach dem EU-US Data Privacy Framework zertifiziert; mit Netlify besteht ein Vertrag zur Auftragsverarbeitung nach Art.&nbsp;28 DSGVO.</p>
  <h2>Anfrageformular und E-Mail</h2>
  <p>Wenn ihr mir über das Formular oder per E-Mail schreibt, verarbeite ich eure Angaben (Marke, Name, E-Mail, Projektangaben und Nachricht), um die Anfrage zu beantworten und ein Angebot zu erstellen. Rechtsgrundlage ist Art.&nbsp;6 Abs.&nbsp;1 lit.&nbsp;b DSGVO (vorvertragliche Maßnahmen). Das Formular wird über den Formulardienst des Hosters Netlify übermittelt und dort gespeichert, bis ich es lösche; ich erhalte eine Benachrichtigung per E-Mail. Anfragen, aus denen kein Auftrag wird, lösche ich spätestens nach sechs Monaten, soweit keine gesetzlichen Aufbewahrungspflichten bestehen.</p>
  <h2>Eure Rechte</h2>
  <p>Ihr habt das Recht auf Auskunft (Art.&nbsp;15 DSGVO), Berichtigung (Art.&nbsp;16), Löschung (Art.&nbsp;17), Einschränkung der Verarbeitung (Art.&nbsp;18), Datenübertragbarkeit (Art.&nbsp;20) und Widerspruch (Art.&nbsp;21 DSGVO). Außerdem könnt ihr euch bei einer Datenschutz-Aufsichtsbehörde beschweren, zum Beispiel bei der Behörde des Bundeslandes, in dem ihr wohnt. [PLATZHALTER: zuständige Landesbehörde am Wohnort der Anbieterin]</p>
  <h2>Verschlüsselung</h2>
  <p>Diese Website nutzt eine SSL/TLS-Verschlüsselung. Eine verschlüsselte Verbindung erkennt ihr an „https://“ in der Adresszeile eures Browsers.</p>
  <p><small>Stand: Dezember 2026</small></p>
</div></section>
"""


def nf():
    return f"""<section class="nf"><div>
  <p class="kicker rv">Fehler 404</p>
  <h1 class="rv rv-d1">Diese Szene ist <em>rausgeschnitten.</em></h1>
  <p class="lead rv rv-d2" data-u="center">Die Seite gibt es nicht (mehr). Das Portfolio läuft aber weiter.</p>
  <div class="btn-row rv rv-d3">{btn(r(''), "Zur Startseite")}{btn(r('kontakt/'), "Anfrage", "line", False)}</div>
</div></section>
"""


LD = {
    "@context": "https://schema.org", "@type": "Person", "name": NAME, "alternateName": "Johanna Marie",
    "jobTitle": "UGC Creatorin", "email": "mailto:" + MAIL, "url": BASE, "sameAs": [TIKTOK, INSTA],
    "knowsAbout": ["User Generated Content", "Produktvideos", "Reise-Content", "Beauty", "Food"],
}


def build_pages():
    page("index.html", "", f"{NAME} · UGC Creatorin für Video und Foto",
         "Johanna Rotti dreht UGC für Marken: Produktvideos, Unboxing, Hotel- und Reise-Content, Food und Fotos im Hochformat für TikTok und Instagram.",
         home, ld=LD)
    page("portfolio/index.html", "portfolio/", "Portfolio",
         "UGC-Portfolio von Johanna Rotti: Videos und Fotos aus Beauty, Reise und Hotel, Home und Food sowie Lifestyle, filterbar nach Thema.", portfolio)
    page("leistungen/index.html", "leistungen/", "Leistungen und Ablauf",
         "Was Johanna Rotti für Marken dreht: Produktvideos, Unboxing, Hotel- und Reise-Content, Food, Fotos, Rohmaterial und Hook-Varianten. Plus der Ablauf in vier Schritten.", leistungen)
    page("kooperationen/index.html", "kooperationen/", "Kooperationen",
         "Kooperation mit BYROKKO: wie Johanna Rotti einen Marken-Clip aufbaut. Dazu, warum UGC wie eine Empfehlung wirkt.", kooperationen)
    page("preise/index.html", "preise/", "Preise und Nutzungsrechte",
         "Preise auf Anfrage und Nutzungsrechte bei UGC einfach erklärt: organische Nutzung, Paid Ads, Whitelisting und Spark Ads.", preise)
    page("ueber-mich/index.html", "ueber-mich/", "Über mich",
         "Johanna Rotti, auf Instagram Johanna Marie: UGC Creatorin mit Liebe zu Reisen, Beauty, Backen, Interior und Eislaufen.", ueber_mich)
    page("kontakt/index.html", "kontakt/", "Kontakt und Anfrage",
         "Projekt anfragen bei Johanna Rotti: Formular für Marken mit Produkt, Content-Art, Nutzung, Budget und Zeitraum.", kontakt)
    page("danke/index.html", None, "Danke", "Deine Anfrage ist angekommen.", danke, noindex=True)
    page("impressum/index.html", None, "Impressum", "Impressum von Johanna Rotti, UGC Creatorin.", impressum)
    page("datenschutz/index.html", None, "Datenschutz", "Datenschutzerklärung von Johanna Rotti: keine Cookies, kein Tracking, keine Einbettungen.", datenschutz)
    page("404.html", None, "Seite nicht gefunden", "Diese Seite wurde nicht gefunden.", nf, noindex=True)


UTIL_CSS = """
[data-u="pt0"]{padding-top:0}[data-u="mt"]{margin-top:28px}[data-u="center"]{margin-inline:auto}
.sec-ink [data-u="hell"],.lb [data-u="hell"]{color:#c9b3bb}
[data-u="hell-mt"]{margin-top:22px;color:#c9b3bb;max-width:44em}
[data-u="ft-hand"]{margin-top:10px;font-size:1.7rem;color:var(--blush)}
[data-u="mb"]{margin-bottom:clamp(26px,4vw,44px)}
"""


# ------------------------------------------------------------------
# Medien
# ------------------------------------------------------------------
def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def media():
    from PIL import Image, ImageOps
    vd = SITE / "assets" / "video"
    imgd = SITE / "assets" / "img"
    vd.mkdir(parents=True, exist_ok=True)
    imgd.mkdir(parents=True, exist_ok=True)
    for vid, slug, _c, start, dur, pt, *_ in CLIPS:
        src = CACHE / "tt" / f"{vid}.mp4"
        # 480 px breit, ohne Tonspur (-an), höchstens 30 fps, schnell startend
        ff("-ss", start, "-t", dur, "-i", src, "-an", "-vf", "scale=480:-2:flags=lanczos,fps=30",
           "-c:v", "libx264", "-crf", "30", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", vd / f"{slug}.mp4")
        tmp = vd / f"{slug}.png"
        ff("-ss", start + pt, "-i", src, "-frames:v", "1", "-vf", "scale=480:-2:flags=lanczos", tmp)
        Image.open(tmp).convert("RGB").save(vd / f"{slug}.webp", "WEBP", quality=70, method=6)
        tmp.unlink()
    for nr, slug, *_ in FOTOS:
        im = Image.open(CACHE / "ig" / f"{nr}.jpg").convert("RGB")
        ImageOps.fit(im, (720, 900), Image.LANCZOS, centering=(0.5, 0.4)).save(imgd / f"{slug}.webp", "WEBP", quality=74, method=6)
    im = Image.open(CACHE / "ig" / "01.jpg").convert("L").convert("RGB")
    ImageOps.fit(im, (720, 900), Image.LANCZOS, centering=(0.42, 0.3)).save(imgd / "portrait.webp", "WEBP", quality=76, method=6)


def icons_og():
    fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#e0628a"/>'
           '<text x="32" y="44" text-anchor="middle" font-family="Georgia,serif" font-style="italic" font-size="34" fill="#fff8f4">JR</text></svg>')
    (SITE / "favicon.svg").write_text(fav, encoding="utf-8")
    fonts = (SITE / "assets" / "fonts").as_uri()
    imgs = (SITE / "assets" / "img").as_uri()
    css = (f"@font-face{{font-family:IS;src:url({fonts}/instrument-serif-400.woff2)}}"
           f"@font-face{{font-family:ISI;src:url({fonts}/instrument-serif-400-italic.woff2)}}"
           f"@font-face{{font-family:CV;src:url({fonts}/caveat-700.woff2)}}"
           f"@font-face{{font-family:DM;src:url({fonts}/dm-sans-500.woff2)}}")
    og = (f"<html><head><style>{css}body{{margin:0;width:1200px;height:630px;background:#fff8f4;display:flex;align-items:center;font-family:DM;overflow:hidden;position:relative}}"
          ".b{position:absolute;right:-120px;top:-160px;width:760px;height:760px;border-radius:50%;background:radial-gradient(circle,#f8d7dc 0,rgba(248,215,220,.4) 45%,transparent 70%)}"
          ".t{padding-left:80px;position:relative}h1{margin:0;font:400 128px/.9 IS;color:#22161b}h1 i{font-family:ISI;color:#a8325a}"
          "p{margin:18px 0 0;font:700 52px/1 CV;color:#a8325a;transform:rotate(-3deg)}small{display:block;margin-top:34px;font-size:24px;color:#6f5a61}"
          ".ph{position:absolute;right:80px;top:60px;width:270px;height:480px;border-radius:30px;background:#22161b;padding:8px;box-sizing:border-box;transform:rotate(5deg)}"
          ".ph img{width:100%;height:100%;object-fit:cover;border-radius:23px}</style></head><body><div class=b></div>"
          f"<div class=t><h1>Johanna <i>Rotti</i></h1><p>UGC Creatorin</p><small>Produktvideos · Reise · Beauty · Food</small></div>"
          f"<div class=ph><img src='{imgs}/terrasse.webp'></div></body></html>")
    tmp = SITE / "_og.html"
    tmp.write_text(og, encoding="utf-8")
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          f"let p=await b.newPage({{viewport:{{width:1200,height:630}}}});await p.goto('{tmp.as_uri()}');await p.waitForTimeout(400);"
          f"await p.screenshot({{path:'{SITE / 'assets/img/og.png'}'}});"
          + "".join(f"p=await b.newPage({{viewport:{{width:{n},height:{n}}}}});await p.setContent(`<body style=\"margin:0\">{fav.replace('<svg ', f'<svg width={n} height={n} ')}</body>`);"
                    f"await p.screenshot({{path:'{SITE / f}',omitBackground:true}});"
                    for f, n in [("favicon-32.png", 32), ("apple-touch-icon.png", 180)])
          + "await b.close();})()")
    subprocess.run(["node", "-e", js], check=True)
    tmp.unlink()
    from PIL import Image
    pth = SITE / "assets" / "img" / "og.png"
    Image.open(pth).convert("RGB").save(SITE / "assets" / "img" / "og-image.jpg", "JPEG", quality=84, optimize=True)
    pth.unlink()


def copy_kit():
    (SITE / "css").mkdir(parents=True, exist_ok=True)
    (SITE / "js").mkdir(parents=True, exist_ok=True)
    css = (KIT / "css" / "ugc.css").read_text(encoding="utf-8") + UTIL_CSS
    (SITE / "css" / "ugc.css").write_text(css, encoding="utf-8")
    shutil.copy2(KIT / "js" / "ugc.js", SITE / "js" / "ugc.js")
    fd = SITE / "assets" / "fonts"
    fd.mkdir(parents=True, exist_ok=True)
    for src, dst in [("instrument-serif-latin-400-normal", "instrument-serif-400"),
                     ("instrument-serif-latin-400-italic", "instrument-serif-400-italic"),
                     ("dm-sans-latin-400-normal", "dm-sans-400"), ("dm-sans-latin-500-normal", "dm-sans-500"),
                     ("dm-sans-latin-600-normal", "dm-sans-600"), ("dm-sans-latin-700-normal", "dm-sans-700"),
                     ("caveat-latin-500-normal", "caveat-500"), ("caveat-latin-700-normal", "caveat-700")]:
        shutil.copy2(KIT / "fonts" / f"{src}.woff2", fd / f"{dst}.woff2")


INDEXABLE = ["", "portfolio/", "leistungen/", "kooperationen/", "preise/", "ueber-mich/", "kontakt/", "impressum/", "datenschutz/"]


def netlify():
    h = base64.b64encode(hashlib.sha256(b"document.documentElement.classList.add('js')").digest()).decode()
    (SITE / "_headers").write_text(f"""/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; media-src 'self'; font-src 'self'; style-src 'self'; script-src 'self' 'sha256-{h}'; form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'self'

/assets/*
  Cache-Control: public, max-age=2592000
""", encoding="utf-8")
    (SITE / "_redirects").write_text("# Kurzlinks für Bio und Mails\n/anfrage   /kontakt/   301\n/preis   /preise/   301\n", encoding="utf-8")
    urls = "\n".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in INDEXABLE)
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /danke/\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")


def zip_bauen(ziel):
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(SITE.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(SITE).as_posix())
    return ziel


if __name__ == "__main__":
    if "--ohne-medien" not in sys.argv and SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True, exist_ok=True)
    copy_kit()
    if "--ohne-medien" not in sys.argv:
        media()
        icons_og()
    build_pages()
    for path, html in PAGES.items():
        f = SITE / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html, encoding="utf-8")
    netlify()
    total = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file())
    print(f"{len(PAGES)} Seiten → {SITE}  ({total / 1e6:.2f} MB)")
    if "--zip" in sys.argv:
        z = zip_bauen(ROOT / "auslieferung" / "johanna-rotti-netlify.zip")
        print(f"ZIP {z.stat().st_size / 1e6:.2f} MB → {z}")
