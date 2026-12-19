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

ROOT = Path(__file__).resolve().parent.parent
PAGES = Path(__file__).resolve().parent / "pages"

SITE_URL = "https://primeedge.in/"
COMPANY = "Prime Edge Info Solutions Pvt Ltd"
PHONE = "+91 44 4276 9950"
PHONE_LINK = "+914442769950"
EMAIL = "info@primeedge.in"
ADDRESS = "No. 36, 4th Floor, GRR Business Centre, Vaidhyaraman Street, T. Nagar, Chennai – 600 017"
MAPS = "https://www.google.com/maps/search/?api=1&query=GRR+Business+Centre+Vaidhyaraman+Street+T+Nagar+Chennai"
VERSION = "1"  # raise after changing CSS or JS so browsers fetch the new files

NAV = [
    ("home", "index.html", "Home"),
    ("solutions", "solutions.html", "Solutions"),
    ("products", "products.html", "Products"),
    ("avls", "avls.html", "AVLS Platform"),
    ("about", "about.html", "About"),
    ("contact", "contact.html", "Contact"),
]

# --------------------------------------------------------------------------- products
# The ITMS devices that connect through the MNVR. Copy from the earlier site's
# product pages. No specifications: datasheets are sent on request.
DEVICE_GROUPS = [
    ("Safety & compliance", [
        ("ais140", "shield", "AIS-140 Tracking Device", "Vehicle location tracking with emergency buttons, built for the AIS-140 standard. Positions reach the State backend and AVLS."),
        ("panic-button", "alert", "Panic Buttons", "For passengers and the driver. One press raises an alarm in the control room with the bus's location and live cameras."),
        ("hooter", "megaphone", "Hooter & Alarm", "An on-board hooter and beacon for a panic press, overspeed, a door opened on the move or a command from the control room."),
        ("alcohol-sensor", "activity", "Alcohol Sensor", "A breath-alcohol test in the cab, with a photo for every test and the result sent to the control room."),
        ("tpms", "tyre", "Tyre Pressure Monitoring", "A sensor in each tyre reports pressure and temperature. The driver and the control room are warned when a tyre runs low or hot."),
    ]),
    ("Passenger information", [
        ("led-destination-board", "sign", "LED Destination Boards", "Front, side, rear and inside boards with route number, destination and messages in English and regional languages."),
        ("stop-display", "clock", "Bus Stop LED Display", "Arrival boards at stops and terminals with the next buses and predicted arrival times from AVLS."),
        ("monitor-10", "display", "10\" Passenger Display", "Route, next stop and arrival information inside the bus, with announcements and media managed from AVLS."),
    ]),
    ("Operations & revenue", [
        ("afc", "ticket", "Automatic Fare Collection", "Validators and conductor ticketing for card, QR, UPI and cash, working offline and feeding AVLS revenue reports."),
        ("people-counter", "users", "People Counting Camera", "A 3D depth camera above each door counts boarding and alighting, stop by stop, for load profiles and revenue checks."),
    ]),
    ("Driver & connectivity", [
        ("cluster", "gauge", "Digital Instrument Cluster", "A configurable digital cluster for speed, RPM, fuel or charge and warnings, with ITMS alerts on the dash."),
        ("monitor-7", "mobile", "7\" Driver Console", "A touch console for camera views, reversing and 360° pictures, route selection, messages and two-way voice."),
        ("wifi-box", "wifi", "Mobile Wi-Fi & Streaming Box", "An on-board cellular gateway that streams live video, uploads event clips and offloads recordings over depot Wi-Fi."),
    ]),
]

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
    "vehicle-tracking-system.html": "products.html#ais140",
    "long-range-surveillance-camera.html": "products.html#mnvr",
    "automatic-fare-collection-systems.html": "products.html#afc",
    "onboard-wifi.html": "products.html#wifi-box",
    "passenger-counting-systems.html": "products.html#people-counter",
    "passenger-infotainment-system.html": "products.html#monitor-10",
    "tyre-pressure-monitoring-system.html": "products.html#tpms",
    # 2026 redesign (one page per product)
    "mnvr.html": "products.html#mnvr", "vision.html": "products.html#vision",
    "adas.html": "products.html#adas", "dms.html": "products.html#dms",
    "surround-360.html": "products.html#surround-360",
    **{slug + ".html": "products.html#" + slug
       for _, items in DEVICE_GROUPS for slug, *_ in items},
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
            out.append(f'<rect x="{x}" y="{y}" width="18" height="18" rx="3" opacity="{o:.2f}"/>')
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
    <a class="brand" href="index.html" aria-label="Prime Edge home"><img src="assets/img/logo-dark.png" alt="Prime Edge" width="125" height="40"></a>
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
    prod = [("products.html#avls", "AVLS platform"), ("products.html#mnvr", "MNVR on-board unit"),
            ("products.html#vision", "Vision Safety Suite"), ("products.html#devices", "ITMS devices")]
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
      <img src="assets/img/logo-dark.png" alt="Prime Edge" width="125" height="40" loading="lazy">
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
    <span>© <span data-year>2026</span> {COMPANY}</span>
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
    robots = '<meta name="robots" content="noindex">\n<base href="/">' if name == "404.html" else ""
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
def render_devices() -> str:
    out = []
    for group, items in DEVICE_GROUPS:
        cards = "".join(f"""
      <article class="device reveal" id="{slug}">
        <span class="tile-ico">{icon(ic)}</span>
        <h4>{esc(name)}</h4>
        <p>{esc(text)}</p>
        <a class="link" href="contact.html?about={slug}">Request datasheet {icon("arrow")}</a>
      </article>""" for slug, ic, name, text in items)
        out.append(f'<div class="device-group"><h3 class="group-title">{group}</h3><div class="device-grid">{cards}</div></div>')
    return "\n".join(out)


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
    n_devices = sum(len(i) for _, i in DEVICE_GROUPS)
    values = {
        "avls:total": str(c["total"]), "avls:areas": str(c["areas"]), "avls:live": str(c["live"]),
        "avls:explorer": render_avls(), "devices": render_devices(), "devices:count": str(n_devices),
        "tiles": tiles(), "tiles:cta": tiles("tiles tiles-cta"),
        "phone": PHONE, "phone:link": PHONE_LINK, "email": EMAIL, "address": ADDRESS, "maps": MAPS,
    }
    body = re.sub(r"\{\{icon:([\w-]+)\}\}", lambda m: icon(m.group(1)), body)
    return re.sub(r"\{\{([\w:]+)\}\}", lambda m: values[m.group(1)], body)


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
