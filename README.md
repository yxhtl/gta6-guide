# GTA6 Guide — Cheat Code Finder

**Live site:** [gta6.yxhtl.com](https://gta6.yxhtl.com/) · **Updated:** 20 December 2026

A focused, fan-made GTA 6 cheat finder. GTA VI released on 19 November 2026 for PS5 and Xbox Series X|S; this site was rebuilt after launch around one useful tool:

- All 61 cheats in a searchable, filterable list.
- The 17 D-pad sequences that public guides have published, with one-click copy.
- Every unlock requirement, including notes where the checked guides disagree.
- Clear labels for the 44 cheats whose inputs are not yet published.
- No recycled GTA 5 phone cheats, fake sequences, accounts or downloads.

The old pre-launch pages (pre-order predictions, empty mission/weapon/vehicle sections) were removed from the repository so they cannot mislead visitors.

## Stack

- Plain HTML, CSS and JavaScript — no framework, no runtime dependencies, no build on deploy.
- GitHub Pages with the custom domain in `CNAME`.
- `python scripts/build.py` (standard library only) regenerates the HTML pages, sitemap and robots file from `data/cheats.json`.
- Microsoft Clarity (existing project `x9iflmg36h`) measures page views and copy/filter interactions.
- `css/og-image.png` is a 1200×630 share card. `python scripts/make_og.py` regenerates it if Pillow is available.
- `favicon.svg` is self-contained.

## Commands

```powershell
python scripts/build.py                    # generate HTML, sitemap and robots.txt
python -m unittest discover -s tests -v    # data, links, canonical, stale-content checks
```

`sitemap.xml` and `robots.txt` are generated; edit the builder rather than the outputs. Hand-edit only the static assets (`css/`, `js/`, `favicon.svg`) and `data/cheats.json`.

## Editing the cheat data

Each entry in `data/cheats.json` has `id`, `category`, `name`, `effect`, `unlock` and an optional `code` and `note`. `code` is either `null` or a string of D-pad arrows (`↑ ↓ ← →`). Keep a sequence out of the file unless a reliable public source publishes it. Unlock conflicts go in `note`, not an invented certainty. Category totals in the JSON are checked by the builder and tests.

## Evidence and limits

- Launch status: Rockstar Games, "Grand Theft Auto VI Now Available" (19 Nov 2026).
- 61-cheat total, entry method and save warning: Eurogamer (updated 28 Nov 2026).
- Published sequences and unlock requirements: GameLeap (22 Nov 2026) and Vandal (19 Nov 2026), compared on 20 Dec 2026.
- We have not personally play-tested every input. Codes and requirements can change with game updates; the site states this and flags disputed requirements.
- Source URLs and the check date are shown on the cheat page.

## Deploy

Push `master` to [yxhtl/gta6-guide](https://github.com/yxhtl/gta6-guide). GitHub Pages serves the repository root at `gta6.yxhtl.com`; keep `CNAME` and `BingSiteAuth.xml` in the root.

## Disclaimer

GTA6 Guide is an independent fan project. It is not affiliated with, endorsed by or connected to Rockstar Games or Take-Two Interactive. Grand Theft Auto and related marks belong to their respective owners.
