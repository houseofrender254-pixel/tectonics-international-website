# Tectonics International

[Live website](https://houseofrender254-pixel.github.io/tectonics-international-website/)

The only publication source is the static site in `site/` on `main`. GitHub Pages publishes this directory after validation. No ZIP extraction, historical upgrade scripts, external media import or earlier build artifacts are needed.

## Editing

Edit HTML directly. Keep shared navigation and footer links consistent across the pages. Shared styles and interactions live in styles.css and motion.js. Keep portfolio.json, regional-portfolio.json, the project directory, geography index, individual project pages and sitemap.xml in sync when changing records. Images, fonts, licences and the interactive model are in assets/. The enquiry form prepares a draft in the visitor's email application.

## Local preview and tests

Run from the repository root with Python 3.13 or later.

```
python -m http.server 8080 --bind 127.0.0.1 --directory site
```

Open http://127.0.0.1:8080/. The custom 404 page uses the production GitHub Pages path.

```
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
python tests/check.py
python tests/website.py
python tests/atlas.py
```

The browser tests serve the production subpath. CI adds a release.json containing the deployed commit and verifies it over HTTPS. For rollback revert the relevant commit on main and let the same checks run.
