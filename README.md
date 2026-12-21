<p align="center">
  <a href="https://fatumon.com">
    <img src="assets/brand/logo.svg" alt="Fatumon" width="160">
  </a>
</p>

<h1 align="center">Fatumon</h1>

<p align="center">
  Candle heroes, quick games and charts made clear.
</p>

<p align="center">
  <a href="https://fatumon.com">fatumon.com</a> ·
  <a href="https://play.fatumon.com/">Play</a> ·
  <a href="mailto:support@fatumon.com">support@fatumon.com</a>
</p>

## About

This repository is the source of [fatumon.com](https://fatumon.com), the website of two Fatumon products:

- **Fatumon Games** — 20+ quick games with candle heroes, free to play in Telegram at [play.fatumon.com](https://play.fatumon.com/).
- **Fatumon Trader** — an app in development that explains market charts in plain words. Educational, not financial advice.

## Structure

Only the `docs/` folder is published (GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / `/docs`**).
Everything outside it — this README, `LICENSE`, `tools/` — stays in the repository and is never served.

| Path | What it is |
|---|---|
| `docs/index.html`, `docs/games/`, `docs/trader/`, `docs/about/`, `docs/contact/`, `docs/delete-account/` | site pages |
| `docs/terms/`, `docs/privacy/` | Terms of Use and Privacy Policy, one page per language (English is the binding version) |
| `docs/404.html` | "page not found" page (EN / RU) |
| `docs/i18n/en.json`, `docs/i18n/ru.json` | interface texts for the EN / RU switch |
| `docs/assets/` | styles, script, brand and game artwork |
| `docs/CNAME`, `docs/.nojekyll` | custom domain and "serve files as they are" for GitHub Pages |
| `tools/build_site.py` | static page builder (no dependencies); writes into `docs/` |
| `tools/check_texts.py` | public text check before every change |

The site is static, with no cookies and no trackers.

### Before publishing

1. `python -I tools/check_texts.py` → 0 hits.
2. The publish folder holds only pages and assets: no `.py`, `.bak*` or other working files inside `docs/`
   (the font licence `docs/assets/fonts/LICENSES.md` stays next to the fonts on purpose).
3. Switching the live site to this layout: merge into `main` **and** in the same step set Pages to `main` / `/docs`.
   With the old setting (`/` root) the site would show this README instead of the home page.

## License

Code: [MIT](LICENSE). Brand, characters and artwork: all rights reserved.
