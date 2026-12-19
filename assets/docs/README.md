Commercial documents, one PDF per product, named after the product's slug:

    assets/docs/<slug>.pdf      e.g. assets/docs/mnvr.pdf, assets/docs/ais140.pdf

Slugs are listed in build/catalog.py. Add the PDF, run `python3 build/build.py`,
and the product page's "Download" button goes live automatically.
