# Night Owl Roadside Assistance website

A static site (plain HTML, CSS and JS, with no build step) for Night Owl Roadside Assistance.

- `index.html`: the main site: services and prices, hours with a live "Open now" badge (Central Time), how it works, and a tap-to-call button on phones
- `brand.html`: the brand kit: every logo as an SVG and PNG download, shirt and hat mockups, colors and print tips. It isn't linked from the site; go to `/brand.html` to open it.
- `invoice.html`: private invoice/receipt maker for the owner's phone (not linked from the site, hidden from search). Numbers count up from #1001; everything is saved in that phone's browser only, and Send shares the invoice as a picture.
- `brand-kit/`: everything for merch and marketing, grouped by use (logos, owl, social, print, mockups, fonts) with a READ-ME-FIRST.txt. Zipped as `assets/night-owl-brand-kit.zip`, which the brand kit page links to.
- `brand-src/`: scripts that regenerate the logos

## Editing common things

| Change | Where |
| --- | --- |
| Prices / services | `index.html`, `#services` section |
| Hours | `index.html` hours table, the footer, the JSON-LD block in `<head>`, **and** `HOURS` in `js/main.js` |
| Phone number | Search `index.html` for `682-408-2739` **and** `16824082739` |
| Service area | `areaServed` in the JSON-LD block in `index.html` |

## Publishing on GitHub Pages

1. Merge this branch into `main`.
2. On GitHub, go to **Settings → Pages**. Under **Source**, pick "Deploy from a branch", then choose `main` and `/ (root)`.
3. After a minute or two the site goes live at `https://arredondo-juan.github.io/nightowlroadservice/`.

## Moving to a custom domain later

1. Buy the domain (for example `nightowlroadside.com`).
2. Add a file named `CNAME` at the repo root containing only the domain, e.g. `nightowlroadside.com`. You can also enter it under **Settings → Pages → Custom domain**, which creates the file for you.
3. At the domain registrar, add these DNS records:
   - `A` records for `@` pointing to `185.199.108.153`, `185.199.109.153`, `185.199.110.153` and `185.199.111.153`
   - a `CNAME` record for `www` pointing to `arredondo-juan.github.io`
4. Once DNS has spread, which can take up to a day, tick **Enforce HTTPS** in **Settings → Pages**.
5. In `index.html`, change the `og:image` URL and the JSON-LD `image` URL to the new domain.

## Regenerating logos

```bash
pip install fonttools vtracer pillow numpy
python3 brand-src/trace_owl.py    # traces brand-src/owl-original.jpg into the owl SVGs
python3 brand-src/build.py        # writes the logo SVGs to brand-kit/
node brand-src/export-png.js      # writes the PNGs, website images, og-image.png and icons (needs Playwright)
node brand-src/make-kit.js        # social posts, print files, mockups, and the zip
```

The owl is the cousin's own original drawing (`brand-src/owl-original.jpg`), traced to vector. If he redraws it, replace that file and rerun the three steps.

The font is Bebas Neue (SIL Open Font License), self-hosted in `assets/fonts/`.
