# primeedge.in

The Prime Edge Info Solutions website. Plain HTML/CSS/JS, no packages, served by GitHub Pages at https://primeedge.in.

## Edit and build

Pages are generated. Never edit the `.html` files in the root by hand.

```
python3 build/build.py      # rebuilds every page, the old-address redirects, sitemap.xml and robots.txt
open index.html             # preview locally
```

| File | Holds |
|---|---|
| `build/build.py` | Contact details, menu, header, footer, page shell, ITMS device list (`DEVICE_GROUPS`), old-address `REDIRECTS` |
| `build/pages/*.html` | The six pages (index, solutions, products, avls, about, contact) and 404 |
| `build/avls_modules.py` | The AVLS modules shown on avls.html. Remove `soon` from a module's flags when it goes live |
| `build/icons.py` | Line icons, used in pages as `{{icon:name}}` |
| `assets/css/site.css` | The whole theme. Brand colours at the top: navy `#0f4c6e`, blue `#1f7fb8`, sky `#2fb0ea` (from the logo) |
| `assets/js/site.js` | Menu, scroll reveal, tabs, contact form (opens the visitor's mail app) |

After changing CSS or JS, raise `VERSION` in `build/build.py` so browsers fetch the new files.

## Images: rules

- Only sharp, real images. No cartoon or illustrated product renders.
- AVLS screenshots must be redacted (vehicle numbers, plates, IMEIs, client names blurred) and cropped so fleet totals do not show.
- Bus photos: only the new MTC low-floor / electric buses, from Prime Edge's own photos.
- Stock photos are from Unsplash (free for commercial use).
- Product photos, when available: add them to the product's section in `build/pages/products.html`.

## Hosting

Live preview: https://primeedge-itms.github.io/primeedge-in/ (GitHub Pages, branch `main`, root).

To move to primeedge.in:
1. In Hostinger DNS, set `A` records for `@` to 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153, and a `CNAME` for `www` to `primeedge-itms.github.io`.
2. Add a `CNAME` file containing `primeedge.in`, set `BASE_PATH = "/"` in `build/build.py`, rebuild, commit, push.
3. In the repository's Pages settings, tick "Enforce HTTPS" once the certificate is issued.
