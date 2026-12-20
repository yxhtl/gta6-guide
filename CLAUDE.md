# CLAUDE.md

## Project

GTA6 Guide is a focused GTA 6 cheat-code finder, rebuilt after launch. Live at https://gta6.yxhtl.com — pushed to `master`, served by GitHub Pages from the repository root with the custom domain in `CNAME`.

The old pre-launch CSV/template site was removed on 20 December 2026. Do not recreate its pre-order, money, missions, weapons, vehicles, collectibles, side-mission or Online placeholders. They contained predictions/empty data and were briefly noindexed on 19 December; all noindex holds and stale claims must stay gone.

## Commands

```powershell
python scripts/build.py
python -m unittest discover -s tests -v
```

## Architecture

- `data/cheats.json` — single source of truth: categories, 61 cheats, 61 D-pad sequences, optional notes. Every `code` is a string of arrows; do not replace one with a guess.
- `scripts/build.py` — standard-library generator. Produces `index.html`, `cheats.html`, `about.html`, `privacy.html`, `404.html`, `sitemap.xml`, `robots.txt`. Page copy is in this file; edit it there.
- `scripts/make_og.py` — optional Pillow script for `css/og-image.png`.
- `tests/test_site.py` — regenerates pages and checks data counts, internal links, duplicate IDs, canonical/noindex, source-era stale phrases, old paths removed and sitemap.
- `css/style.css`, `js/cheats.js`, `favicon.svg` — static assets.
- `CNAME`, `BingSiteAuth.xml`, `.nojekyll` — keep at root for GitHub Pages/Bing.

## Content rules

- Launch fact: GTA VI launched 19 November 2026 on PS5 and Xbox Series X|S (Rockstar newswire).
- Cheats: finish the main story first; each cheat then has its own unlock task. Using cheats disables saving and achievements/trophies for that session. Input uses D-pad only, same on PS5/Xbox; hold L1+R1 or LB+RB from the in-game phone.
- Refreshed 20 Dec 2026: all 61 sequences matched between two full updated tables, ShiftDelete (2 Dec; says it cross-checked PowerPyx, GameSpot and GamesRadar) and Game8 (16 Dec). Unlock conditions also cross-read against VGC (4 Dec), Eurogamer (28 Nov), GameLeap (22 Nov) and Vandal (19 Nov). We have not play-tested every sequence; say "matched in two sources", not "verified by us".
- Do not add GTA 5 phone numbers or unsupported sequences. The earlier 17/44 split is obsolete; all 61 codes are published and rendered. When upstream changes, update data, tests and counts together. Cycle Weather has conflicting unlock reports; keep the note in `data/cheats.json`.
- `noindex` belongs only on `404.html`. All other pages must have a self-referencing canonical and no `noindex`.
- Visible copy is English; the site is for the global GTA audience. Fan-made disclaimer must remain.
- Measurement is Microsoft Clarity (`x9iflmg36h`) plus Google Analytics 4 (`G-HM32STKNVV`, shared with yxhtl.com). `js/cheats.js` sends `copy_cheat_code`, `filter_cheat_category` events to both via its `track()` helper; events are deliberately generic (no search text is sent). GA4 is the accessible traffic dashboard for the current Google account; the logged-in account could not open the old Clarity project.

## QA expectations

After content/JS changes, rebuild and run the unit tests. In a browser at 390px and desktop width check: 61 cards, 61 copy buttons, category/search/reset states, copy feedback, no horizontal overflow. Preview locally before pushing; no deployment of stale or guessed content. GA4 and Clarity copy/filter events are already installed; do not send the search text. Privacy text must name both tools.
