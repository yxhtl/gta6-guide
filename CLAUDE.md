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

- `data/cheats.json` — single source of truth: categories, 61 cheats, 17 published D-pad sequences, optional notes. `code: null` means the input is not widely published; do not fill it with a guess.
- `scripts/build.py` — standard-library generator. Produces `index.html`, `cheats.html`, `about.html`, `privacy.html`, `404.html`, `sitemap.xml`, `robots.txt`. Page copy is in this file; edit it there.
- `scripts/make_og.py` — optional Pillow script for `css/og-image.png`.
- `tests/test_site.py` — regenerates pages and checks data counts, internal links, duplicate IDs, canonical/noindex, source-era stale phrases, old paths removed and sitemap.
- `css/style.css`, `js/cheats.js`, `favicon.svg` — static assets.
- `CNAME`, `BingSiteAuth.xml`, `.nojekyll` — keep at root for GitHub Pages/Bing.

## Content rules

- Launch fact: GTA VI launched 19 November 2026 on PS5 and Xbox Series X|S (Rockstar newswire).
- Cheats: finish the main story first; each cheat then has its own unlock task. Using cheats disables saving and achievements/trophies for that session. Input uses D-pad only, same on PS5/Xbox; hold L1+R1 or LB+RB from the in-game phone.
- The data was compiled 20 Dec 2026 from public guides (Eurogamer, GameLeap, Vandal) listed on `cheats.html`. We have not play-tested every sequence; say "published" not "verified by us".
- Do not add GTA 5 phone numbers or unsupported sequences. Keep the 17/44 split until sources support a change, and update tests/counts with data.
- `noindex` belongs only on `404.html`. All other pages must have a self-referencing canonical and no `noindex`.
- Visible copy is English; the site is for the global GTA audience. Fan-made disclaimer must remain.
- Microsoft Clarity uses the existing site project `x9iflmg36h`; copy/filter events are deliberately generic (no search text is sent).

## QA expectations

After content/JS changes, rebuild and run the unit tests. In a browser at 390px and desktop width check: 61 cards, 17 copy buttons, category/ready/search/reset states, copy feedback, no horizontal overflow. Preview locally before pushing; no deployment of stale or guessed content.
