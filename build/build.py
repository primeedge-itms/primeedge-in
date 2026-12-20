#!/usr/bin/env python3
"""Build the primeedge.in website.

Each file in build/pages/ holds the <main> content of one page, with a small
comment block on top (title, description, nav). This script wraps it in the
shared <head>, header and footer, fills in the {{tokens}}, and writes the
finished pages to the repository root, where GitHub Pages serves them.

    python3 build/build.py

Python 3.8+, no packages. Never edit the root .html files by hand.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from icons import ICONS
import avls_modules as AVLS
import catalog as CATALOG

ROOT = Path(__file__).resolve().parent.parent
PAGES = Path(__file__).resolve().parent / "pages"

SITE_URL = "https://primeedge.in/"
# Path the site is served from. "/" on primeedge.in; "/primeedge-in/" on the github.io preview.
BASE_PATH = "/primeedge-in/"
COMPANY = "Prime Edge Info Solutions Pvt Ltd"
PHONE = "+91 44 4276 9950"
PHONE_LINK = "+914442769950"
EMAIL = "info@primeedge.in"
ADDRESS = "No. 36, 4th Floor, GRR Business Centre, Vaidhyaraman Street, T. Nagar, Chennai – 600 017"
MAPS = "https://www.google.com/maps/search/?api=1&query=GRR+Business+Centre+Vaidhyaraman+Street+T+Nagar+Chennai"
VERSION = "5"  # raise after changing CSS or JS so browsers fetch the new files

NAV = [
    ("home", "index.html", "Home"),
    ("solutions", "solutions.html", "Solutions"),
    ("products", "products.html", "Products"),
    ("avls", "avls.html", "AVLS Platform"),
    ("about", "about.html", "About"),
    ("contact", "contact.html", "Contact"),
]

# --------------------------------------------------------------------------- products
CAT_NAME = dict(CATALOG.CATEGORIES)
BY_SLUG = {p["slug"]: p for p in CATALOG.PRODUCTS}


def product_url(p: dict) -> str:
    return p.get("page", p["slug"] + ".html")


def product_photo(p: dict):
    """Image for a product, best first:
    1. assets/img/products/<slug>.*      Prime Edge's own photo (gets the logo mark)
    2. the AVLS screen, for the platform
    3. assets/img/illustrative/<slug>.*  licensed photo of the kind of equipment (labelled, credited)
    """
    for ext in ("jpg", "png", "webp"):
        f = ROOT / "assets/img/products" / f"{p['slug']}.{ext}"
        if f.exists():
            return f"assets/img/products/{p['slug']}.{ext}", "photo"
    if p["slug"] == "avls":
        return "assets/img/screens/fleet-map.jpg", "screen"
    for ext in ("jpg", "png", "webp"):
        f = ROOT / "assets/img/illustrative" / f"{p['slug']}.{ext}"
        if f.exists():
            return f"assets/img/illustrative/{p['slug']}.{ext}", "stock"
    return None, None


def credits() -> dict:
    f = ROOT / "assets/img/illustrative/credits.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def product_media(p: dict, big: bool = False) -> str:
    src, kind = product_photo(p)
    if src:
        mark = ('<img class="pm-mark" src="assets/img/logo-dark.png" alt="" width="125" height="40">'
                if kind == "photo" else
                '<span class="pm-label">Illustrative image</span>' if kind == "stock" else "")
        return (f'<img class="pm-{kind}" src="{src}" alt="{html.escape(p["name"])}" '
                f'loading="{"eager" if big else "lazy"}">{mark}')
    return (f'<span class="ph" aria-hidden="true">{tiles("tiles ph-tiles")}'
            f'<span class="ph-ico">{icon(p["icon"])}</span></span>')


def product_doc(p: dict):
    """The product's commercial document, assets/docs/<slug>.pdf, with its size, if it has been added."""
    f = ROOT / "assets/docs" / f"{p['slug']}.pdf"
    if not f.exists():
        return None, None
    kb = f.stat().st_size / 1024
    return f"assets/docs/{p['slug']}.pdf", (f"{kb / 1024:.1f} MB" if kb > 1024 else f"{kb:.0f} KB")


def doc_panel(p: dict) -> str:
    href, size = product_doc(p)
    title = f"{esc(p['name'])}: commercial document"
    if href:
        action = (f'<a class="btn btn-primary" href="{href}" download="Prime-Edge-{p["slug"]}.pdf">'
                  f'{icon("download")} Download PDF</a>')
        meta = f"PDF · {size}"
    else:
        action = (f'<a class="btn btn-line" href="contact.html?about={p["slug"]}&amp;doc=1">'
                  f'{icon("mail")} Request by email</a>')
        meta = "PDF · Available soon"
    return f"""<div class="doc reveal" id="downloads">
      <span class="doc-ico">{icon("file")}<em>PDF</em></span>
      <div class="doc-txt"><b>{title}</b><span>Product overview, features and commercial details. {meta}</span></div>
      {action}
    </div>"""


def product_card(p: dict, cls: str = "pcard") -> str:
    return f"""<a class="{cls}" href="{product_url(p)}" data-cat="{p['cat']}" data-name="{html.escape(p['name'].lower())}"
   data-text="{html.escape((p['name'] + ' ' + p['short'] + ' ' + p['eyebrow'] + ' ' + p['tagline'] + ' ' + p['lead']).lower())}">
  <span class="pc-img">{product_media(p)}</span>
  <span class="pc-body">
    <span class="tag-cat">{esc(CAT_NAME[p['cat']])}</span>
    <h3>{esc(p['name'])}</h3>
    <span class="pc-tagline">{esc(p['tagline'])}</span>
    <span class="pc-text">{esc(p['lead'])}</span>
  </span>
  <span class="pc-go" aria-hidden="true">{icon("arrow-ur")}</span>
</a>"""


# Addresses from the original primeedge.in site and the 2026 redesign, sent to
# the closest page of this site so old links and search results keep working.
REDIRECTS = {
    # original site
    "about-us.html": "about.html", "our-philosophy.html": "about.html", "our-team.html": "about.html",
    "services.html": "about.html#services", "prime-edge-advantage.html": "about.html#advantage",
    "clients.html": "about.html", "careers.html": "about.html#careers",
    "consultation.html": "contact.html", "reachus.html": "contact.html",
    "prime-edge-its.html": "solutions.html#smart-city",
    "intelligent-transportation-system.html": "solutions.html#smart-city",
    "customization-solutions.html": "solutions.html",
    "fleet-management-systems.html": "solutions.html#fleet",
    "logistics-management-system.html": "solutions.html#fleet",
    "public-transport-management-system.html": "solutions.html#public-transport",
    "school-transport-management-systems.html": "solutions.html#school",
    "surveillance-and-monitoring.html": "solutions.html#surveillance",
    "vehicle-tracking-system.html": "ais140.html",
    "long-range-surveillance-camera.html": "mnvr.html",
    "automatic-fare-collection-systems.html": "afc.html",
    "onboard-wifi.html": "wifi-box.html",
    "passenger-counting-systems.html": "people-counter.html",
    "passenger-infotainment-system.html": "monitor-10.html",
    "tyre-pressure-monitoring-system.html": "tpms.html",
    # 2026 redesign
    "vision.html": "products.html?cat=safety",
}


# --------------------------------------------------------------------------- helpers
def icon(name: str, cls: str = "i") -> str:
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS[name]}</svg>')


def tiles(cls: str = "tiles") -> str:
    """The brand motif: the blue tile chevron from the Prime Edge logo, as a field of squares."""
    out = []
    cols, rows = 16, 11
    for r in range(rows):
        for c in range(cols):
            # strongest along a diagonal band, fading out like the logo's tiles
            d = abs((c - r * 0.9) - 6.5)
            o = max(0.0, 1 - d / 6.5) * (0.35 + 0.65 * c / cols)
            if o < 0.06:
                continue
            x, y = c * 26 + r * 7, r * 26
            # --d staggers the slow twinkle so it travels across the field as a wave
            out.append(f'<rect x="{x}" y="{y}" width="18" height="18" rx="3" opacity="{o:.2f}" '
                       f'style="--d:{-(c * 0.32 + r * 0.18):.2f}s"/>')
    return (f'<svg class="{cls}" viewBox="0 0 500 290" aria-hidden="true" focusable="false">'
            f'<g transform="skewX(-14)">{"".join(out)}</g></svg>')


def esc(s: str) -> str:
    return html.escape(s, quote=False)


# --------------------------------------------------------------------------- page parts
def header(nav: str) -> str:
    cur = ' aria-current="page"'
    links = "".join(
        f'<a href="{href}"{cur if key == nav else ""}>{label}</a>'
        for key, href, label in NAV if key != "home")
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header" id="top">
  <div class="wrap bar">
    <a class="brand" href="index.html" aria-label="Prime Edge home"><img src="assets/img/logo-light.png" alt="Prime Edge" width="125" height="40"></a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <a class="btn btn-sm btn-primary bar-cta" href="contact.html">Book a demo</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Open menu">{icon("menu")}</button>
  </div>
  <div class="drawer" id="drawer" hidden>
    <nav aria-label="Mobile">{"".join(f'<a href="{h}">{l}</a>' for _, h, l in NAV)}</nav>
    <a class="btn btn-primary" href="contact.html">Book a demo</a>
  </div>
</header>"""


def footer() -> str:
    prod = [("avls.html", "AVLS platform"), ("mnvr.html", "MNVR on-board unit"),
            ("adas.html", "ADAS camera"), ("dms.html", "Driver monitoring"), ("products.html", "All products")]
    sol = [("solutions.html#smart-city", "Smart City & ITMS"), ("solutions.html#bus-oem", "Bus manufacturers"),
           ("solutions.html#public-transport", "Public transport"), ("solutions.html#school", "School transport"),
           ("solutions.html#fleet", "Fleet & logistics")]
    co = [("about.html", "About us"), ("about.html#advantage", "Why Prime Edge"),
          ("about.html#careers", "Careers"), ("contact.html", "Contact")]

    def col(title, items):
        links = "".join(f'<a href="{h}">{t}</a>' for h, t in items)
        return f"<div><h4>{title}</h4>{links}</div>"

    return f"""<footer class="site-footer">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <img src="assets/img/logo-light.png" alt="Prime Edge" width="125" height="40" loading="lazy">
      <p>On-board video, live tracking and fleet intelligence for buses, fleets and smart cities. Designed and supported from Chennai.</p>
    </div>
    {col("Products", prod)}
    {col("Solutions", sol)}
    {col("Company", co)}
    <div class="foot-contact"><h4>Talk to us</h4>
      <a href="tel:{PHONE_LINK}">{icon("phone")}{PHONE}</a>
      <a href="mailto:{EMAIL}">{icon("mail")}{EMAIL}</a>
      <a href="{MAPS}" target="_blank" rel="noopener">{icon("pin")}T. Nagar, Chennai</a>
    </div>
  </div>
  <div class="wrap foot-base">
    <span>© <span data-year>2026</span> {COMPANY} · <a href="credits.html">Image credits</a></span>
    <a href="#top">Back to top {icon("arrow-up")}</a>
  </div>
</footer>"""


def shell(meta: dict, body: str, name: str) -> str:
    title = meta["title"]
    desc = meta["description"]
    url = SITE_URL + ("" if name == "index.html" else name)
    ld = ""
    if name == "index.html":
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Organization", "name": COMPANY,
            "alternateName": "Prime Edge", "url": SITE_URL, "logo": SITE_URL + "assets/img/logo-dark.png",
            "email": EMAIL, "telephone": PHONE,
            "address": {"@type": "PostalAddress", "streetAddress": "No. 36, 4th Floor, GRR Business Centre, Vaidhyaraman Street, T. Nagar",
                        "addressLocality": "Chennai", "postalCode": "600017", "addressRegion": "Tamil Nadu", "addressCountry": "IN"},
        }, ensure_ascii=False) + "</script>"
    # 404.html is served for any missing address, so pin its links to the site root
    robots = '<meta name="robots" content="noindex">\n<base href="' + BASE_PATH + '">' if name == "404.html" else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
{robots}<meta property="og:type" content="website">
<meta property="og:site_name" content="Prime Edge">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f4c6e">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@500&display=swap">
<link rel="stylesheet" href="assets/css/site.css?v={VERSION}">
<script>document.documentElement.classList.add('js')</script>
{ld}
</head>
<body data-page="{meta.get('nav', '')}">
{header(meta.get("nav", ""))}
<main id="main">
{body}
</main>
{footer()}
<script src="assets/js/site.js?v={VERSION}" defer></script>
</body>
</html>
"""


# --------------------------------------------------------------------------- tokens
def render_catalog() -> str:
    """The product range: category pills, search, sort and a card grid (filtered by site.js)."""
    n = len(CATALOG.PRODUCTS)
    pills = [f'<button type="button" data-cat="all" aria-pressed="true">All products <em>{n}</em></button>']
    for key, name in CATALOG.CATEGORIES:
        k = sum(1 for p in CATALOG.PRODUCTS if p["cat"] == key)
        pills.append(f'<button type="button" data-cat="{key}" aria-pressed="false">{esc(name)} <em>{k}</em></button>')
    cards = "\n".join(product_card(p) for p in CATALOG.PRODUCTS)
    return f"""<div class="catalog" data-catalog>
  <div class="cat-pills" role="group" aria-label="Filter by category">{"".join(pills)}</div>
  <div class="cat-tools">
    <label class="cat-search">{icon("search")}<span class="sr">Search products</span><input type="search" placeholder="Search products, e.g. camera, display, tracking" autocomplete="off"></label>
    <label class="cat-sort"><span>Sort by</span><select aria-label="Sort products"><option value="featured">Featured</option><option value="az">Name A–Z</option><option value="za">Name Z–A</option></select></label>
  </div>
  <p class="cat-found" aria-live="polite"><b>{n}</b> products found</p>
  <div class="pgrid">{cards}</div>
  <div class="cat-empty" hidden><p>No product matches your search.</p><button type="button" class="btn btn-line btn-sm" data-clear>Clear filters</button></div>
</div>"""


def render_marquee() -> str:
    names = [p["name"] for p in CATALOG.PRODUCTS if p["cat"] in ("software", "onboard", "safety", "passenger", "revenue")][:16]
    items = "".join(f'<span>{esc(n)}</span>' for n in names)
    return (f'<section class="marquee" aria-hidden="true"><div class="mq-track">'
            f'<div class="mq-set">{items}</div><div class="mq-set">{items}</div></div></section>')


def render_slider() -> str:
    cards = "\n".join(product_card(p, "pcard") for p in CATALOG.PRODUCTS)
    return f'<div class="slider" data-slider><div class="track" tabindex="0" aria-label="Products">{cards}</div></div>'


def contact_options() -> str:
    opts = ['<option>General enquiry</option>']
    for key, name in CATALOG.CATEGORIES:
        items = "".join(f'<option data-slug="{p["slug"]}">{esc(p["name"])}</option>'
                        for p in CATALOG.PRODUCTS if p["cat"] == key)
        opts.append(f'<optgroup label="{html.escape(name)}">{items}</optgroup>')
    opts.append('<optgroup label="Other"><option>Factory fitment (bus manufacturer)</option>'
                '<option>Smart city / ITMS programme</option><option>Careers</option></optgroup>')
    return "".join(opts)


def product_body(p: dict) -> str:
    i = CATALOG.PRODUCTS.index(p)
    prev_p = CATALOG.PRODUCTS[i - 1]
    next_p = CATALOG.PRODUCTS[(i + 1) % len(CATALOG.PRODUCTS)]
    cat = CAT_NAME[p["cat"]]
    hl = "".join(f"<li>{esc(h)}</li>" for h in p["highlights"])
    feats = "".join(f'<div class="card feature reveal"><span class="tile-ico">{icon(ic)}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></div>'
                    for ic, t, d in p["features"])
    grid = "grid-2" if len(p["features"]) in (2, 4) else "grid-3"
    steps = "".join(f'<div class="step reveal"><span class="tile-ico">{icon(ic)}</span><span class="kicker">{n:02d} · {esc(t)}</span><p>{esc(d)}</p></div>'
                    for n, (ic, t, d) in enumerate(p["steps"], 1))
    works = "".join(product_card(BY_SLUG[s], "pcard pcard-sm") for s in p["works"] if s in BY_SLUG)
    for_ = "".join(f'<span class="chip">{icon("check")}{esc(f)}</span>' for f in p["for"])
    note = f'<p class="note">{icon("check")} {esc(p["note"])}</p>' if p.get("note") else ""
    photo_note = "" if product_photo(p)[0] else '<span class="ph-note">Product photo coming soon</span>'
    if product_photo(p)[1] == "stock":
        c = credits().get(p["slug"], {})
        photo_note = (f'<a class="ph-credit" href="credits.html#{p["slug"]}">Photo: {esc(c.get("artist", "see credits"))}'
                      f' · {esc(c.get("license", ""))}</a>')
    steps_sec = ("""<section class="sec sec-soft">
  <div class="wrap">
    <div class="sec-head center"><span class="eyebrow">How it works</span><h2 class="h2">From the vehicle to the control room</h2></div>
    <div class="steps">""" + steps + """</div>
  </div>
</section>""") if p["steps"] else ""
    return f"""<section class="p-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><a href="products.html">Products</a><span>/</span><a href="products.html?cat={p['cat']}">{esc(cat)}</a></nav>
    <div class="p-top">
      <div class="p-media">{product_media(p, big=True)}{photo_note}</div>
      <div class="p-copy">
        <span class="tag-cat">{esc(cat)}</span>
        <h1 class="h1">{esc(p['name'])}</h1>
        <p class="p-eyebrow">{esc(p['eyebrow'])}</p>
        <p class="p-tagline">{esc(p['tagline'])}</p>
        <p class="lead">{esc(p['lead'])}</p>
        <ul class="ticks">{hl}</ul>
        <div class="btns"><a class="btn btn-primary" href="contact.html?about={p['slug']}">Get a quote {icon("arrow")}</a><a class="btn btn-line" href="#downloads">{icon("download")} Commercial document</a></div>
        {note}
      </div>
    </div>
  </div>
</section>

<section class="sec" style="padding-bottom:0">
  <div class="wrap">{doc_panel(p)}</div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><span class="eyebrow">Key features</span><h2 class="h2">{esc(" ".join(p['h1']))}</h2></div>
    <div class="{grid}">{feats}</div>
  </div>
</section>

{steps_sec}

<section class="sec">
  <div class="wrap">
    <div class="sec-head split"><span class="eyebrow">Works with</span><h2 class="h2">Better together</h2>
      <div class="for"><span class="kicker">Built for</span><div class="chips">{for_}</div></div></div>
    <div class="pgrid pgrid-4">{works}</div>
    <nav class="p-nav" aria-label="More products">
      <a href="{product_url(prev_p)}">{icon("arrow-left")}<span><em>Previous</em>{esc(prev_p['name'])}</span></a>
      <a href="products.html" class="p-all">{icon("dashboard")} All products</a>
      <a href="{product_url(next_p)}" class="p-next"><span><em>Next</em>{esc(next_p['name'])}</span>{icon("arrow")}</a>
    </nav>
  </div>
</section>

<section class="sec" style="padding-top:0">
  <div class="wrap">
    <div class="cta reveal">
      {tiles("tiles tiles-cta")}
      <div><h2 class="h2">Interested in the {esc(p['name'])}?</h2>
        <p>Tell us your vehicles and programme. We'll send the datasheet and a proposal for a pilot, factory fitment or retrofit.</p></div>
      <div class="btns"><a class="btn btn-white" href="contact.html?about={p['slug']}">Request datasheet {icon("arrow")}</a></div>
    </div>
  </div>
</section>"""


def render_avls() -> str:
    tabs, panels = [], []
    for n, area in enumerate(AVLS.AREAS):
        if "groups" in area:
            mods = [m for _, ms in area["groups"] for m in ms]
        else:
            mods = list(area["modules"])
        sel = "true" if n == 0 else "false"
        tabs.append(f'<button type="button" role="tab" id="t-{area["id"]}" aria-controls="p-{area["id"]}" '
                    f'aria-selected="{sel}">{icon(area["icon"] if area["icon"] in ICONS else "layers")}'
                    f'<span>{esc(area["name"])}</span><em>{len(mods)}</em></button>')
        cards = []
        for name, summary, points, flags in mods:
            tags = ""
            if "rev" in flags:
                tags += '<span class="tag tag-rev">Revenue</span>'
            if "soon" in flags:
                tags += '<span class="tag tag-soon">Coming soon</span>'
            pts = "".join(f"<li>{esc(p)}</li>" for p in points)
            cards.append(f'<article class="mod"><h4>{esc(name)}</h4><p>{esc(summary)}</p><ul>{pts}</ul>'
                         + (f'<div class="tags">{tags}</div>' if tags else "") + "</article>")
        panels.append(f'<div class="ex-panel" role="tabpanel" id="p-{area["id"]}" aria-labelledby="t-{area["id"]}"'
                      f'{"" if n == 0 else " hidden"}><div class="ex-head"><h3>{esc(area["name"])}</h3>'
                      f'<p>{esc(area["lead"])}</p></div><div class="mod-grid">{"".join(cards)}</div></div>')
    return (f'<div class="explorer" data-tabs><div class="ex-tabs" role="tablist" aria-label="AVLS areas">'
            f'{"".join(tabs)}</div><div class="ex-panels">{"".join(panels)}</div></div>')


def fill(body: str) -> str:
    c = AVLS.counts()
    values = {
        "avls:total": str(c["total"]), "avls:areas": str(c["areas"]), "avls:live": str(c["live"]),
        "avls:explorer": render_avls(), "catalog": render_catalog(), "slider": render_slider(),
        "products:count": str(len(CATALOG.PRODUCTS)), "marquee": render_marquee(), "contact:options": contact_options(),
        "tiles": tiles(), "tiles:cta": tiles("tiles tiles-cta"),
        "phone": PHONE, "phone:link": PHONE_LINK, "email": EMAIL, "address": ADDRESS, "maps": MAPS,
    }
    body = re.sub(r"\{\{icon:([\w-]+)\}\}", lambda m: icon(m.group(1)), body)
    return re.sub(r"\{\{([\w:]+)\}\}", lambda m: values[m.group(1)], body)


def credits_body() -> str:
    rows = []
    for p in CATALOG.PRODUCTS:
        c = credits().get(p["slug"])
        if not c:
            continue
        lic = f'<a href="{html.escape(c["license_url"])}" rel="noopener">{esc(c["license"])}</a>' if c.get("license_url") else esc(c["license"])
        rows.append(f'<tr id="{p["slug"]}"><td><a href="{product_url(p)}">{esc(p["name"])}</a></td>'
                    f'<td><a href="{html.escape(c["page"])}" rel="noopener">{esc(c["title"])}</a></td>'
                    f'<td>{esc(c["artist"]) or "Unknown"}</td><td>{lic}</td><td>{esc(c.get("changes", "Cropped and resized"))}</td></tr>')
    return f"""<section class="page-hero"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span>Image credits</span></nav>
  <span class="eyebrow">Image credits</span><h1 class="h1">Image credits</h1>
  <p class="lead">Images marked "Illustrative image" show the kind of equipment or where it is used. They are not photographs of Prime Edge products. They are used under the licences below, with thanks to their authors.</p>
</div></section>
<section class="sec"><div class="wrap"><div class="table-wrap"><table class="credits">
<thead><tr><th>Used on</th><th>Image</th><th>Author</th><th>Licence</th><th>Changes</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>
<p class="note" style="margin-top:20px">Screenshots of AVLS are Prime Edge's own. Photographs on the home, about and products pages are from Unsplash, used under the Unsplash licence.</p>
</div></section>"""


def redirect_page(target: str) -> str:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Prime Edge</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{SITE_URL}{target.split('#')[0]}">
<meta http-equiv="refresh" content="0; url={target}"></head>
<body><p>This page has moved: <a href="{target}">{target}</a>.</p>
<script>location.replace({json.dumps(target)})</script></body></html>
"""


# --------------------------------------------------------------------------- build
def main() -> None:
    built = []
    for src in sorted(PAGES.glob("*.html")):
        text = src.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->\s*", text, re.S)
        meta = dict(re.findall(r"^\s*(\w+):\s*(.+?)\s*$", m.group(1), re.M))
        body = fill(text[m.end():])
        (ROOT / src.name).write_text(shell(meta, body, src.name), encoding="utf-8")
        built.append(src.name)
    for p in CATALOG.PRODUCTS:
        if "page" in p:
            continue
        name = product_url(p)
        meta = {"title": f"{p['name']} — {p['eyebrow']} | Prime Edge", "description": p["tagline"] + " " + p["lead"], "nav": "products"}
        (ROOT / name).write_text(shell(meta, product_body(p), name), encoding="utf-8")
        built.append(name)
    meta = {"title": "Image credits | Prime Edge", "description": "Credits and licences for illustrative images used on the Prime Edge website.", "nav": "none"}
    (ROOT / "credits.html").write_text(shell(meta, credits_body(), "credits.html"), encoding="utf-8")
    built.append("credits.html")
    for old, new in REDIRECTS.items():
        if old in built:
            continue
        (ROOT / old).write_text(redirect_page(new), encoding="utf-8")
    urls = "".join(f"  <url><loc>{SITE_URL}{'' if p == 'index.html' else p}</loc></url>\n"
                   for p in built if p != "404.html")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    print(f"built {len(built)} pages, {len(REDIRECTS)} redirects")


if __name__ == "__main__":
    main()
