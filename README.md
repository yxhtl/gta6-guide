# GTA6 Guide — Cheat Code Finder

**Live site:** [gta6.yxhtl.com](https://gta6.yxhtl.com/) · **Updated:** 20 December 2026

A focused, fan-made GTA 6 cheat finder. GTA VI released on 19 November 2026 for PS5 and Xbox Series X|S; this site was rebuilt after launch around one useful tool:

- All 61 cheats in a searchable, filterable list.
- All 61 D-pad sequences, matched across two full updated guide tables, with one-click copy.
- Every unlock requirement, including notes where the checked guides disagree.
- No recycled GTA 5 phone cheats, fake sequences, accounts or downloads.

The old pre-launch pages (pre-order predictions, empty mission/weapon/vehicle sections) were removed from the repository so they cannot mislead visitors.

## Stack

- Plain HTML, CSS and JavaScript — no framework, no runtime dependencies, no build on deploy.
- GitHub Pages with the custom domain in `CNAME`.
- `python scripts/build.py` (standard library only) regenerates the HTML pages, sitemap and robots file from `data/cheats.json`.
- Microsoft Clarity (existing project `x9iflmg36h`) and Google Analytics 4 (property tag `G-HM32STKNVV`, shared with `yxhtl.com`) measure page views and copy/filter interactions. The GA4 property is the accessible traffic source for this account; the Clarity project ID was not accessible under the available Google login.
- `css/og-image.png` is a 1200×630 share card. `python scripts/make_og.py` regenerates it if Pillow is available.
- `favicon.svg` is self-contained.

## Commands

```powershell
python scripts/build.py                    # generate HTML, sitemap and robots.txt
python -m unittest discover -s tests -v    # data, links, canonical, stale-content checks
```

`sitemap.xml` and `robots.txt` are generated; edit the builder rather than the outputs. Hand-edit only the static assets (`css/`, `js/`, `favicon.svg`) and `data/cheats.json`.

## Editing the cheat data

Each entry in `data/cheats.json` has `id`, `category`, `name`, `effect`, `unlock`, `code` and an optional `note`. `code` is a string of D-pad arrows (`↑ ↓ ← →`). Keep a sequence only when a reliable public source publishes it and the builder/tests pass. Unlock conflicts go in `note`, not an invented certainty. Category totals in the JSON are checked by the builder and tests.

## Evidence and limits

- Launch status: Rockstar Games, "Grand Theft Auto VI Now Available" (19 Nov 2026).
- Full 61-code tables: ShiftDelete (updated 2 Dec 2026; says it cross-checked PowerPyx, GameSpot and GamesRadar) and Game8 (updated 16 Dec 2026). All 61 sequences matched between them when compared on 20 Dec 2026.
- Unlock conditions and save/trophy warning: VGC (updated 4 Dec 2026), Eurogamer (updated 28 Nov 2026), plus earlier checks against GameLeap (22 Nov 2026) and Vandal (19 Nov 2026).
- We have not personally play-tested every input. Codes and requirements can change with game updates; the site states this and flags disputed requirements (for example Cycle Weather's unlock condition).
- Source URLs and the check date are shown on the cheat page.

## Deploy

Push `master` to [yxhtl/gta6-guide](https://github.com/yxhtl/gta6-guide). GitHub Pages serves the repository root at `gta6.yxhtl.com`; keep `CNAME` and `BingSiteAuth.xml` in the root.

## Disclaimer

GTA6 Guide is an independent fan project. It is not affiliated with, endorsed by or connected to Rockstar Games or Take-Two Interactive. Grand Theft Auto and related marks belong to their respective owners.
