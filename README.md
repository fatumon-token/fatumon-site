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

| Path | What it is |
|---|---|
| `index.html`, `games/`, `trader/`, `about/`, `contact/`, `delete-account/` | site pages, built by `tools/build_site.py` |
| `terms/`, `privacy/` | Terms of Use and Privacy Policy, one page per language (English is the binding version) |
| `i18n/en.json`, `i18n/ru.json` | interface texts for the EN / RU switch |
| `assets/` | styles, script, brand and game artwork |
| `tools/build_site.py` | static page builder (no dependencies) |
| `tools/check_texts.py` | public text check before every change |

The site is static (GitHub Pages), with no cookies and no trackers.

## License

Code: [MIT](LICENSE). Brand, characters and artwork: all rights reserved.
