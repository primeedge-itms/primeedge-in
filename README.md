# primeedge.in

The Prime Edge Info Solutions website. Plain HTML/CSS/JS, no packages, served by GitHub Pages.

Fresh site, December 2026: four pages (home, about, contact, 404). The design is adapted from the free Nookwell template (MIT, Usman Khair Din): light grey page, large Outfit headings, big rounded photos with a white caption card, filterable cards, a numbered "how we work" list, FAQ and an enquiry form. Template purple is replaced by Prime Edge blue. Our own logo, photos and words. Licence notices for the template, font and scroll library are in `licenses/` (linked from "Credits" in the footer); keep them.

## Edit and build

Pages are generated. Never edit the `.html` files in the root by hand.

```
python3 build/build.py      # rebuilds the pages, the old-address redirects, sitemap.xml and robots.txt
open index.html             # preview locally (404.html only looks right when served from the site)
```

| File | Holds |
|---|---|
| `build/build.py` | Contact details, menu, header, footer, icon library (`SYMBOLS`), the home-page solution cards (`SOLUTIONS`, `SECTORS`), the contact section, page shell, old-address `REDIRECTS` |
| `build/pages/*.html` | The pages. Header comment sets `title`, `description`, `nav` |
| `assets/css/site.css` | The whole theme (Nookwell, rethemed). Colours at the top (`--ink`, `--accent`, `--tint`); Prime Edge additions at the end. Class names still follow the template (`property-card` = solution card, `neighborhood-section` = photo + link list, `approach-section` = numbered steps) |
| `assets/js/site.js` | Smooth scrolling, scrollbar, mobile menu, FAQ, solution filters and detail pop-up, enquiry form (opens the visitor's own mail app) |
| `assets/js/lenis-1.3.27.min.js`, `assets/css/lenis.css`, `assets/fonts/outfit-variable.ttf` | Bundled, unmodified |
| `assets/img/photos/` | Photos (Unsplash License). Who took each one: `CREDITS.md` |
| `licenses/` | Template, font and library licences, plus `NOTICES.txt` |

Page tokens: `{{home}}`, `{{phone}}`, `{{phone:link}}`, `{{email}}`, `{{address}}`, `{{maps}}`, `{{arrow}}`, `{{diag}}`, `{{svg:name}}`, `{{solutions}}`, `{{contact}}`.

To add or change a solution card, edit `SOLUTIONS` in `build/build.py`: the card and its pop-up both come from there. Keep the words general: no specifications, certifications or client names until they are confirmed.

After changing CSS or JS, raise `VERSION` in `build/build.py` so browsers fetch the new files.

## Images: rules

- Only sharp, real photos. No stock photos of buses: bus pictures must be Prime Edge's own photos of the new MTC low-floor / electric buses.
- Stock photos only under the free Unsplash License (not Unsplash+). Add each one to `assets/img/photos/CREDITS.md`.

## Hosting

Live preview: https://primeedge-itms.github.io/primeedge-in/ (GitHub Pages, branch `main`, root).

To move to primeedge.in:
1. In Hostinger DNS, set `A` records for `@` to 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153, and a `CNAME` for `www` to `primeedge-itms.github.io`.
2. Add a `CNAME` file containing `primeedge.in`, set `BASE_PATH = "/"` in `build/build.py`, rebuild, commit, push.
3. In the repository's Pages settings, tick "Enforce HTTPS" once the certificate is issued.
