#!/usr/bin/env python3
"""Build the primeedge.in website.

Each file in build/pages/ holds the <main> content of one page, with a small
comment block on top (title, description, nav). This script wraps it in the
shared <head>, header, footer and icon library, fills in the {{tokens}}, and
writes the finished pages to the repository root, where GitHub Pages serves
them.

    python3 build/build.py

Python 3.8+, no packages. Never edit the root .html files by hand.

Tokens a page can use:
    {{home}}        "" on the home page, "index.html" elsewhere (for #links)
    {{phone}} {{phone:link}} {{email}} {{address}} {{maps}}
    {{arrow}} {{diag}} {{svg:name}}   icons from SYMBOLS
    {{solutions}}   the solution cards (home page), from SOLUTIONS below
    {{contact}}     the contact section with the enquiry form

The look comes from the Nookwell template (MIT); see licenses/.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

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
VERSION = "2"  # raise after changing CSS or JS so browsers fetch the new files

# (key, link, label) in the header. Links starting with "#" point into the home page.
NAV = [
    ("solutions", "#solutions", "Solutions"),
    ("sectors", "#sectors", "Who we serve"),
    ("approach", "#approach", "How we work"),
    ("about", "about.html", "About"),
]
MENU = NAV + [("careers", "about.html#careers", "Careers"), ("contact", "contact.html", "Contact")]

SECTORS = {
    "transit": ("Public transport", "Safer, more punctual services"),
    "logistics": ("Logistics", "Know where every vehicle is"),
    "cities": ("Smart cities", "A live picture of the network"),
    "makers": ("Vehicle makers", "Electronics fitted at the factory"),
}
KINDS = {"vehicle": "On the vehicle", "control": "In the control room"}

# The solution cards on the home page and the details shown when one is opened.
# General descriptions only: no specifications, certifications or client names.
SOLUTIONS = [
    {
        "key": "tracking", "title": "Live tracking", "kind": "vehicle",
        "sectors": ["transit", "logistics", "cities", "makers"],
        "image": "tracking.jpg", "w": 1200, "h": 800,
        "alt": "A phone on a car dashboard showing a live route map",
        "summary": "Every vehicle on one live map.",
        "points": [("pin", "Live location"), ("clock", "Trip history"), ("bell", "Alerts")],
        "description": "Each vehicle reports where it is and how it is moving. Your control room sees "
                       "the whole fleet on one live map, is told when something needs attention, and can "
                       "look back over any trip.",
    },
    {
        "key": "video", "title": "On-board video", "kind": "vehicle",
        "sectors": ["transit", "logistics"],
        "image": "city-night.jpg", "w": 1200, "h": 1500,
        "alt": "A city road at night lit by street lights and tall buildings",
        "summary": "Cameras on board, viewed live or later.",
        "points": [("camera", "Inside and out"), ("record", "Recorded"), ("screen", "Live view")],
        "description": "Cameras on the vehicle record every trip on board. Staff can watch them live from "
                       "the control room, or find the footage later when something needs checking.",
    },
    {
        "key": "safety", "title": "Driver safety", "kind": "vehicle",
        "sectors": ["transit", "logistics"],
        "image": "driver-night.jpg", "w": 2000, "h": 1331,
        "alt": "A driver's hand on the steering wheel at night, with the dashboard screens lit",
        "summary": "Alerts that help drivers stay safe.",
        "points": [("eye", "Attention"), ("user", "Coaching"), ("shield", "Event reports")],
        "description": "In-cab alerts help drivers stay attentive through long shifts. Safety events are "
                       "reported back, so teams can coach drivers and improve over time.",
    },
    {
        "key": "control", "title": "Control room", "kind": "control",
        "sectors": ["transit", "cities"],
        "image": "monitors.jpg", "w": 1200, "h": 1600,
        "alt": "A dark control room with a wall of monitors",
        "summary": "Vehicles, video and alerts on one screen.",
        "points": [("screen", "One view"), ("bell", "All alerts"), ("users", "Team access")],
        "description": "Software that brings vehicles, video and alerts together, so operators can see what "
                       "is happening across the network and act quickly.",
    },
    {
        "key": "insight", "title": "Fleet insight", "kind": "control",
        "sectors": ["transit", "logistics", "cities"],
        "image": "truck.jpg", "w": 2000, "h": 1333,
        "alt": "A lorry on an open highway at dusk",
        "summary": "Clear reports for better decisions.",
        "points": [("chart", "Reports"), ("clock", "Punctuality"), ("tool", "Maintenance")],
        "description": "Clear reports on how vehicles and services perform, so managers can plan routes, "
                       "schedules and maintenance with confidence.",
    },
    {
        "key": "electronics", "title": "Custom electronics", "kind": "vehicle",
        "sectors": ["makers", "transit"],
        "image": "circuit.jpg", "w": 2000, "h": 1333,
        "alt": "Close-up of a circuit board with its components",
        "summary": "Our own hardware, made to fit.",
        "points": [("chip", "In-house"), ("layers", "Full stack"), ("tool", "Made to fit")],
        "description": "We design our own electronics and firmware in Chennai, so a product can be shaped "
                       "around a vehicle maker's or operator's needs instead of forcing a fit.",
    },
]

# Addresses of the original primeedge.in site, sent to the closest new page
# so old links and search results keep working when the domain moves here.
REDIRECTS = {
    "about-us.html": "about.html", "our-philosophy.html": "about.html", "our-team.html": "about.html",
    "services.html": "index.html#solutions", "prime-edge-advantage.html": "about.html", "clients.html": "about.html",
    "careers.html": "about.html#careers", "consultation.html": "contact.html", "reachus.html": "contact.html",
    "prime-edge-its.html": "index.html", "intelligent-transportation-system.html": "index.html#solutions",
    "customization-solutions.html": "index.html#solutions", "fleet-management-systems.html": "index.html#solutions",
    "logistics-management-system.html": "index.html#solutions",
    "public-transport-management-system.html": "index.html#solutions",
    "school-transport-management-systems.html": "index.html#solutions",
    "surveillance-and-monitoring.html": "index.html#solutions", "vehicle-tracking-system.html": "index.html#solutions",
    "long-range-surveillance-camera.html": "index.html#solutions",
    "automatic-fare-collection-systems.html": "index.html#solutions", "onboard-wifi.html": "index.html#solutions",
    "passenger-counting-systems.html": "index.html#solutions",
    "passenger-infotainment-system.html": "index.html#solutions",
    "tyre-pressure-monitoring-system.html": "index.html#solutions",
}

# Line icons, 24 x 24, drawn with the current text colour.
SYMBOLS = {
    "arrow": '<path d="M4 12h15m-6-6 6 6-6 6"/>',
    "diagonal": '<path d="M6 18 18 6M6 6h12v12"/>',
    "pin": '<path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0Z"/><circle cx="12" cy="10" r="2.5"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
    "check": '<path d="m5 12 4 4L19 6"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15Z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
    "camera": '<rect x="3" y="7" width="13" height="10" rx="2.5"/><path d="m16 11 5-3v8l-5-3"/>',
    "record": '<rect x="3.5" y="5" width="17" height="14" rx="3"/><circle cx="12" cy="12" r="3"/>',
    "screen": '<rect x="3" y="4" width="18" height="12" rx="2.5"/><path d="M8 20h8m-4-4v4"/>',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5a7.5 7.5 0 0 1 15 0"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.8a3.5 3.5 0 0 1 0 6.4M18 14.2A6.5 6.5 0 0 1 21.5 20"/>',
    "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6Z"/><path d="m8.8 12 2.2 2.2 4.2-4.4"/>',
    "chart": '<path d="M4 4v16h16"/><path d="m7.5 15 3.5-4 3 2.5 5-6.5"/>',
    "tool": '<path d="M14.5 6.5a4 4 0 0 0 5 5L12 19a2.1 2.1 0 0 1-3-3l7.5-7.5a4 4 0 0 0-2-2Z"/><path d="M14.5 6.5 17 4l3 3-2.5 2.5"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9.5 9.5h5v5h-5ZM9 2.5V6m6-3.5V6M9 18v3.5m6-3.5v3.5M2.5 9H6m-3.5 6H6m12-6h3.5M18 15h3.5"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5Z"/><path d="m3 12.5 9 5 9-5M3 16.5l9 5 9-5"/>',
}


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def attr(s: str) -> str:
    return html.escape(s, quote=True)


def svg(name: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c}><use href="#{name}"/></svg>'


ARROW = svg("arrow", "arrow")
DIAG = svg("diagonal", "arrow")


def link_for(href: str, page: str) -> str:
    """Home-page anchors stay in-page on the home page and point to index.html elsewhere."""
    if href.startswith("#") and page != "index.html":
        return "index.html" + href
    return href


def svg_library() -> str:
    syms = "".join(f'<symbol id="{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in SYMBOLS.items())
    return f'<svg class="svg-library" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs>{syms}</defs></svg>'


def header(nav: str, page: str) -> str:
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{link_for(h, page)}"{cur if k == nav else ""}>{l}</a>' for k, h, l in NAV)
    menu = "".join(f'<a href="{link_for(h, page)}">{l} {DIAG}</a>' for _, h, l in MENU)
    home = "#top" if page == "index.html" else "index.html"
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header" id="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{home}" aria-label="Prime Edge home"><img src="assets/img/logo.svg" width="179" height="30" alt="Prime Edge"></a>
    <nav class="primary-nav" aria-label="Main navigation">{links}</nav>
    <div class="header-actions">
      <a class="button button-small button-outline" href="contact.html">Let's talk {DIAG}</a><button type="button" id="menu-toggle" class="menu-toggle" hidden aria-controls="mobile-menu" aria-expanded="false" aria-label="Open navigation"><span class="menu-stroke"></span><span class="menu-stroke"></span><span class="menu-stroke"></span><span class="menu-stroke"></span></button>
    </div>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu" hidden role="dialog" aria-modal="true" aria-label="Navigation">
  <div class="menu-scroll" id="menu-scroll">
    <div class="menu-content wrap">
      <p class="menu-intro">Moving cities, safely forward.</p>
      <nav aria-label="Mobile navigation">{menu}</nav>
      <p class="menu-footnote"><a href="tel:{PHONE_LINK}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </div>
</div>"""


def footer(page: str) -> str:
    top = "#top" if page == "index.html" else "#main"
    home = "#top" if page == "index.html" else "index.html"
    nav = "".join(f'<a href="{link_for(h, page)}">{l}</a>' for _, h, l in MENU)
    return f"""<footer id="site-footer" class="site-footer">
  <div class="wrap">
    <div class="footer-main">
      <div>
        <a class="brand" href="{home}" aria-label="Prime Edge home"><img src="assets/img/logo.svg" width="179" height="30" alt="Prime Edge" loading="lazy"></a>
        <p>Transport technology, engineered in Chennai.</p>
      </div>
      <nav aria-label="Footer navigation">{nav}</nav>
      <a class="back-top" href="{top}" aria-label="Back to top">{ARROW}</a>
    </div>
    <div class="footer-contact">
      <a href="tel:{PHONE_LINK}">{svg("phone")}{PHONE}</a><a href="mailto:{EMAIL}">{svg("mail")}{EMAIL}</a><a href="{MAPS}" target="_blank" rel="noopener">{svg("pin")}{esc(ADDRESS)}</a>
    </div>
    <div class="footer-meta">
      <span>© <span data-year>2026</span> {COMPANY}. All rights reserved.</span><span><a href="licenses/NOTICES.txt">Credits</a> · <a href="sitemap.xml">Sitemap</a></span>
    </div>
  </div>
</footer>"""


def solution_cards() -> str:
    out = []
    for i, s in enumerate(SOLUTIONS, 1):
        k, t = s["key"], s["title"]
        specs = "".join(f"<li>{svg(ic)}{esc(txt)}</li>" for ic, txt in s["points"])
        out.append(f"""<article class="property-card" data-type="{s['kind']}" data-area="{' '.join(s['sectors'])}">
  <div class="property-image"><a href="#contact" data-property="{k}" aria-label="More about {attr(t.lower())}"><img src="assets/img/photos/{s['image']}" width="{s['w']}" height="{s['h']}" alt="{attr(s['alt'])}" loading="lazy"></a><span class="listing-badge">{KINDS[s['kind']]}</span></div>
  <div class="property-top"><h3><a href="#contact" data-property="{k}">{esc(t)}</a></h3><p class="price">{i:02d}</p></div>
  <p class="address">{esc(s['summary'])}</p>
  <ul class="property-specs" aria-label="{attr(t)} at a glance">{specs}</ul>
  <a class="text-action property-link" href="#contact" data-property="{k}">Take a closer look {DIAG}</a>
</article>""")
    return "\n".join(out)


def solutions_json() -> str:
    data = {s["key"]: {
        "title": s["title"], "where": KINDS[s["kind"]],
        "sectors": " · ".join(SECTORS[x][0] for x in s["sectors"]),
        "image": "assets/img/photos/" + s["image"], "alt": s["alt"],
        "points": [p for _, p in s["points"]], "description": s["description"],
    } for s in SOLUTIONS}
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" id="solutions-data">{text}</script>'


DIALOG = f"""<dialog class="property-dialog" id="property-dialog" aria-labelledby="dialog-title">
  <div class="dialog-scroll" id="dialog-scroll">
    <div class="dialog-content">
      <div class="dialog-top"><span>Take a closer look</span><button type="button" class="dialog-close" aria-label="Close details">{svg("close")}</button></div>
      <img class="dialog-image" id="dialog-image" src="assets/img/photos/tracking.jpg" width="1200" height="800" alt="">
      <div class="dialog-description">
        <p class="eyebrow" id="dialog-area"></p>
        <h2 id="dialog-title"></h2>
        <p class="dialog-price" id="dialog-price"></p>
        <p id="dialog-description"></p>
        <ul class="dialog-specs" id="dialog-specs"></ul>
        <p class="dialog-demo">Designed, installed and supported by our own team in Chennai.</p>
        <button type="button" class="button" id="ask-property"><span id="ask-label">Ask about this</span> {ARROW}</button>
      </div>
    </div>
  </div>
</dialog>"""


CONTACT = f"""<section class="contact-section" id="contact" aria-labelledby="contact-title">
  <div class="wrap contact-layout">
    <div class="contact-copy">
      <p class="eyebrow"><span class="small-roof" aria-hidden="true"></span>Let's talk</p>
      <h2 id="contact-title">Tell us where<br> you're headed.</h2>
      <p>Share a little about your fleet, your city or your vehicle programme. Our team will get back to you.</p>
      <ul class="contact-lines">
        <li>{svg("phone")}<span><small>Call us</small><a href="tel:{PHONE_LINK}">{PHONE}</a></span></li>
        <li>{svg("mail")}<span><small>Email us</small><a href="mailto:{EMAIL}">{EMAIL}</a></span></li>
        <li>{svg("pin")}<span><small>Visit us</small><a href="{MAPS}" target="_blank" rel="noopener">{esc(ADDRESS)}</a></span></li>
      </ul>
    </div>
    <form id="enquiry-form" class="enquiry-form" data-to="{EMAIL}" action="mailto:{EMAIL}" method="post" enctype="text/plain">
      <div class="form-row">
        <label>Your name<input name="name" autocomplete="name" required maxlength="100" placeholder="Your full name"></label><label>Company<input name="company" autocomplete="organization" maxlength="120" placeholder="Optional"></label>
      </div>
      <div class="form-row">
        <label>Email address<input name="email" type="email" autocomplete="email" required maxlength="180" placeholder="you@company.com"></label><label>Phone<input name="phone" type="tel" autocomplete="tel" maxlength="40" placeholder="Optional"></label>
      </div>
      <label>How can we help?<textarea name="message" id="enquiry-message" rows="4" required maxlength="2000" placeholder="Your fleet, your city, or the project you have in mind…"></textarea></label>
      <p class="form-note">This prepares an email to {EMAIL} in your own email app. Nothing is sent from this page.</p>
      <button class="button button-dark" type="submit">Prepare my email {ARROW}</button><noscript><p>This form needs JavaScript. Please email us at {EMAIL} or call {PHONE}.</p></noscript>
      <div class="draft-result" id="draft-result" hidden role="status">
        <h3>Your email is ready.</h3>
        <p>Open it in your email app and press send, or copy the text into any email to {EMAIL}.</p>
        <textarea readonly aria-label="Your email" id="draft-text" rows="5"></textarea>
        <div class="draft-actions"><a class="text-action" id="open-email" href="mailto:{EMAIL}">Open email app {DIAG}</a><button type="button" class="text-action" id="copy-draft">Copy text {svg("mail")}</button></div>
        <p id="copy-status" role="status"></p>
      </div>
    </form>
  </div>
</section>"""


def shell(meta: dict, body: str, name: str) -> str:
    title, desc = meta["title"], meta["description"]
    url = SITE_URL + ("" if name == "index.html" else name)
    ld = ""
    if name == "index.html":
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Organization", "name": COMPANY,
            "alternateName": "Prime Edge", "url": SITE_URL, "logo": SITE_URL + "assets/img/logo-dark.png",
            "email": EMAIL, "telephone": PHONE,
            "address": {"@type": "PostalAddress", "streetAddress": "No. 36, 4th Floor, GRR Business Centre, Vaidhyaraman Street, T. Nagar",
                        "addressLocality": "Chennai", "postalCode": "600017", "addressRegion": "Tamil Nadu", "addressCountry": "IN"},
        }, ensure_ascii=False) + "</script>\n"
    robots = '<meta name="robots" content="noindex">\n' if name == "404.html" else ""
    extra = (DIALOG + "\n" + solutions_json()) if 'class="property-card"' in body else ""
    return f"""<!doctype html>
<html lang="en" id="page-scroll">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f3f5f7">
<title>{esc(title)}</title>
<meta name="description" content="{attr(desc)}">
<link rel="canonical" href="{url}">
{robots}<meta property="og:type" content="website">
<meta property="og:site_name" content="Prime Edge">
<meta property="og:title" content="{attr(title)}">
<meta property="og:description" content="{attr(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/outfit-variable.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="assets/css/lenis.css?v={VERSION}">
<link rel="stylesheet" href="assets/css/site.css?v={VERSION}">
<script src="assets/js/lenis-1.3.27.min.js" defer></script>
<script src="assets/js/site.js?v={VERSION}" defer></script>
{ld}</head>
<body>
{svg_library()}
{header(meta.get("nav", ""), name)}
<main id="main">
{body}
</main>
{footer(name)}
{extra}
</body>
</html>
"""


def pin_to_root(page: str) -> str:
    """404.html is served for any missing address, at any depth, so its own links and
    files must start from the site root. (A <base> tag would break the #icon links.)"""
    return re.sub(r'(src|href)="(?!https?:|mailto:|tel:|#|/)', lambda m: f'{m.group(1)}="{BASE_PATH}', page)


def fill(body: str, name: str) -> str:
    values = {"phone": PHONE, "phone:link": PHONE_LINK, "email": EMAIL, "address": esc(ADDRESS), "maps": MAPS,
              "home": "" if name == "index.html" else "index.html",
              "solutions": solution_cards(), "contact": CONTACT}
    body = re.sub(r"\{\{svg:([\w-]+)\}\}", lambda m: svg(m.group(1)), body)
    body = body.replace("{{arrow}}", ARROW).replace("{{diag}}", DIAG)
    return re.sub(r"\{\{([\w:-]+)\}\}", lambda m: values[m.group(1)], body)


def redirect_page(target: str) -> str:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Prime Edge</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{SITE_URL}{target.split('#')[0]}">
<meta http-equiv="refresh" content="0; url={target}"></head>
<body><p>This page has moved: <a href="{target}">{target}</a>.</p>
<script>location.replace({json.dumps(target)})</script></body></html>
"""


def main() -> None:
    built = []
    for src in sorted(PAGES.glob("*.html")):
        text = src.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->\s*", text, re.S)
        meta = dict(re.findall(r"^\s*(\w+):\s*(.+?)\s*$", m.group(1), re.M))
        page = shell(meta, fill(text[m.end():], src.name), src.name)
        if src.name == "404.html":
            page = pin_to_root(page)
        (ROOT / src.name).write_text(page, encoding="utf-8")
        built.append(src.name)
    for old, new in REDIRECTS.items():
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
