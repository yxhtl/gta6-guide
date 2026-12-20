"""Checks for the static GTA6 Guide site. Run: python -m unittest discover -s tests -v"""

from __future__ import annotations

import json
import html as html_lib
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build  # noqa: E402


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.hrefs: list[str] = []
        self.srcs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if data.get("id"):
            self.ids.append(data["id"])
        if data.get("href"):
            self.hrefs.append(data["href"])
        if data.get("src") and tag == "script":
            self.srcs.append(data["src"])


def parse(path: Path) -> PageParser:
    parser = PageParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


class SiteBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")], check=True, cwd=ROOT)
        cls.data = json.loads((ROOT / "data" / "cheats.json").read_text(encoding="utf-8"))
        cls.cheats_html = (ROOT / "cheats.html").read_text(encoding="utf-8")
        cls.home_html = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_dataset_has_all_61_dpad_sequences(self) -> None:
        cheats = self.data["cheats"]
        self.assertEqual(len(cheats), 61)
        self.assertEqual(sum(c.get("code") is not None for c in cheats), 61)
        self.assertEqual(len({c["id"] for c in cheats}), 61)
        counts = Counter(c["category"] for c in cheats)
        for category in self.data["categories"]:
            self.assertEqual(counts[category["id"]], category["count"])
        self.assertEqual(set(counts), {c["id"] for c in self.data["categories"]})
        for cheat in cheats:
            self.assertTrue(cheat["name"] and cheat["effect"] and cheat["unlock"])
            self.assertTrue(cheat["code"])
            self.assertTrue(set(cheat["code"]) <= {"↑", "↓", "←", "→"})

    def test_cheats_page_renders_every_entry_and_input(self) -> None:
        self.assertEqual(len(re.findall(r'class="cheat-card ', self.cheats_html)), 61)
        self.assertEqual(self.cheats_html.count('class="copy-btn"'), 61)
        self.assertEqual(self.cheats_html.count('class="badge ready"'), 61)
        self.assertNotIn("Code not published", self.cheats_html)
        self.assertNotIn("ready-only", self.cheats_html)
        for cheat in self.data["cheats"]:
            self.assertIn(f'id="cheat-{cheat["id"]}"', self.cheats_html)
            self.assertIn(html_lib.escape(cheat["unlock"], quote=True), self.cheats_html)
            self.assertIn(f'data-code="{cheat["code"]}"', self.cheats_html)
        for code in ("↑←→↑↑←→↑←→", "→↓↓→↓→→↓", "↓↓↑→→↑←←←←"):
            self.assertIn(f'data-code="{code}"', self.cheats_html)

    def test_pages_are_indexable_and_canonical_except_404(self) -> None:
        expected = {
            "index.html": "https://gta6.yxhtl.com/",
            "cheats.html": "https://gta6.yxhtl.com/cheats.html",
            "about.html": "https://gta6.yxhtl.com/about.html",
            "privacy.html": "https://gta6.yxhtl.com/privacy.html",
        }
        for name, canonical in expected.items():
            html = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn(f'<link rel="canonical" href="{canonical}">', html)
            self.assertNotIn("noindex", html)
            self.assertIn('<meta name="description"', html)
        not_found = (ROOT / "404.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex, follow">', not_found)

    def test_no_stale_prelaunch_claims_remain(self) -> None:
        generated = "\n".join(p.read_text(encoding="utf-8").lower() for p in ROOT.glob("*.html"))
        for phrase in ("not yet released", "pre-orders open", "gta5 cheat codes", "coming soon", "pre-order guide"):
            self.assertNotIn(phrase, generated)
        self.assertIn("launched on 19 november 2026", (ROOT / "about.html").read_text(encoding="utf-8").lower())
        self.assertIn("is out now", self.home_html.lower())
        abandoned = [
            "pre-order.html", "money-guide.html", "story-missions", "weapons", "vehicles",
            "collectibles", "side-missions", "online", "templates", "scripts/build.pyc",
        ]
        for relative in abandoned:
            self.assertFalse((ROOT / relative).exists(), f"old page still exists: {relative}")
        self.assertTrue((ROOT / "scripts" / "build.py").exists())

    def test_internal_links_and_duplicate_ids(self) -> None:
        pages = ["index.html", "cheats.html", "about.html", "privacy.html", "404.html"]
        for name in pages:
            parser = parse(ROOT / name)
            self.assertEqual(len(parser.ids), len(set(parser.ids)), f"duplicate id in {name}")
            for ref in parser.hrefs + parser.srcs:
                if not ref.startswith("/") or ref.startswith("//"):
                    continue
                clean = ref.split("#", 1)[0].split("?", 1)[0]
                if not clean:
                    continue
                target = ROOT / "index.html" if clean == "/" else ROOT / clean.lstrip("/")
                self.assertTrue(target.exists(), f"{name}: broken internal reference {ref}")

    def test_toolbar_and_filter_markup_is_unique(self) -> None:
        for element_id in ("cheat-search", "search-clear", "result-count", "cheat-grid", "empty-state", "reset-filters"):
            self.assertEqual(self.cheats_html.count(f'id="{element_id}"'), 1)
        for cat in self.data["categories"]:
            self.assertEqual(self.cheats_html.count(f'data-filter="{cat["id"]}"'), 1)
        self.assertIn('<script src="/js/cheats.js" defer></script>', self.cheats_html)
        self.assertIn('aria-live="polite"', self.cheats_html)
        self.assertIn('<noscript>', self.cheats_html)
        self.assertIn("googletagmanager.com/gtag/js?id=G-HM32STKNVV", self.cheats_html)
        self.assertIn("gtag('config', 'G-HM32STKNVV')", self.cheats_html)
        self.assertIn('window.gtag("event", eventName)', (ROOT / "js" / "cheats.js").read_text(encoding="utf-8"))
        privacy = (ROOT / "privacy.html").read_text(encoding="utf-8")
        self.assertIn("Google Analytics 4", privacy)
        self.assertIn("G-HM32STKNVV", privacy)
        self.assertIn("policies.google.com/privacy", privacy)
        for source in ("shiftdelete.net/en/gta-6-cheats", "game8.co/games/GTA-6/archives/638611", "videogameschronicle.com"):
            self.assertIn(source, self.cheats_html)
        about = (ROOT / "about.html").read_text(encoding="utf-8")
        for source in ("ShiftDelete", "Game8", "VGC", "Eurogamer", "GameLeap", "Vandal"):
            self.assertIn(source, about)

    def test_sitemap_lists_only_live_pages(self) -> None:
        tree = ET.parse(ROOT / "sitemap.xml")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [node.text for node in tree.findall("s:url/s:loc", ns)]
        self.assertEqual(
            urls,
            [
                "https://gta6.yxhtl.com/",
                "https://gta6.yxhtl.com/cheats.html",
                "https://gta6.yxhtl.com/about.html",
                "https://gta6.yxhtl.com/privacy.html",
            ],
        )
        lastmods = {node.text for node in tree.findall("s:url/s:lastmod", ns)}
        self.assertEqual(lastmods, {"2026-12-20"})
        self.assertNotIn("404", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("Sitemap: https://gta6.yxhtl.com/sitemap.xml", (ROOT / "robots.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
