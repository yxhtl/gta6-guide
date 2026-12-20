#!/usr/bin/env python3
"""Build the static GTA6 Guide cheat-code finder.

Only the standard library is required. The generated HTML is committed so
GitHub Pages can serve it directly.
"""

from __future__ import annotations

import html
import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "cheats.json"
BASE_URL = "https://gta6.yxhtl.com"
UPDATED_ISO = "2026-12-20"
UPDATED_HUMAN = "20 December 2026"
CLARITY_ID = "x9iflmg36h"
GA_MEASUREMENT_ID = "G-HM32STKNVV"
ARROW_WORDS = {"↑": "Up", "↓": "Down", "←": "Left", "→": "Right"}
ALLOWED_ARROWS = set(ARROW_WORDS)


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_cheats() -> dict:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    cats = data["categories"]
    cheats = data["cheats"]
    assert len(cheats) == 61, f"expected 61 cheats, got {len(cheats)}"
    ids = [c["id"] for c in cheats]
    assert len(ids) == len(set(ids)), "cheat ids must be unique"
    cat_ids = [c["id"] for c in cats]
    assert len(cat_ids) == len(set(cat_ids)), "category ids must be unique"
    counts = Counter(c["category"] for c in cheats)
    for cat in cats:
        assert counts[cat["id"]] == cat["count"], f"count mismatch for {cat['id']}"
    assert set(counts) == set(cat_ids), "unknown category in cheats"
    for cheat in cheats:
        for key in ("id", "category", "name", "effect", "unlock"):
            assert cheat.get(key), f"{cheat.get('id')}: missing {key}"
        code = cheat.get("code")
        if code is not None:
            assert code and set(code) <= ALLOWED_ARROWS, f"bad D-pad sequence: {cheat['id']}"
            assert 7 <= len(code) <= 12, f"unexpected sequence length: {cheat['id']}"
    assert all(c.get("code") for c in cheats), "every cheat should now have a D-pad sequence"
    return data


def arrow_names(code: str) -> str:
    return ", ".join(ARROW_WORDS[ch] for ch in code)


def arrow_spaced(code: str) -> str:
    return " ".join(code)


def layout(*, title: str, description: str, path: str, content: str, body_class: str = "", extra_head: str = "") -> str:
    canonical = BASE_URL + (path if path.startswith("/") else "/" + path)
    if path in ("/", ""):
        canonical = BASE_URL + "/"
    active_cheats = ' aria-current="page"' if path == "/cheats.html" else ""
    active_about = ' aria-current="page"' if path in ("/about.html", "/privacy.html") else ""
    template = """<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="{{DESCRIPTION}}">
<link rel="canonical" href="{{CANONICAL}}">
<meta name="theme-color" content="#090411">
<meta property="og:type" content="website">
<meta property="og:site_name" content="GTA6 Guide">
<meta property="og:title" content="{{TITLE}}">
<meta property="og:description" content="{{DESCRIPTION}}">
<meta property="og:url" content="{{CANONICAL}}">
<meta property="og:image" content="https://gta6.yxhtl.com/css/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{{TITLE}}">
<meta name="twitter:description" content="{{DESCRIPTION}}">
<meta name="twitter:image" content="https://gta6.yxhtl.com/css/og-image.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<script>document.documentElement.classList.remove("no-js");document.documentElement.classList.add("js");</script>
<link rel="stylesheet" href="/css/style.css">
<!-- Microsoft Clarity: existing site measurement -->
<script type="text/javascript">
    (function(c,l,a,r,i,t,y){
        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window, document, "clarity", "script", "{{CLARITY_ID}}");
</script>
<!-- Google Analytics 4: same property as yxhtl.com -->
<script async src="https://www.googletagmanager.com/gtag/js?id={{GA_ID}}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', '{{GA_ID}}');
</script>
{{EXTRA_HEAD}}
</head>
<body class="{{BODY_CLASS}}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="GTA6 Guide home"><span class="brand-gta">GTA6</span><span class="brand-guide">GUIDE</span></a>
    <nav class="site-nav" aria-label="Primary">
      <a href="/cheats.html"{{ACTIVE_CHEATS}}>Cheat codes</a>
      <a href="/about.html"{{ACTIVE_ABOUT}}>About</a>
    </nav>
  </div>
</header>
<main id="main">
{{CONTENT}}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <div class="brand footer-brand" aria-hidden="true"><span class="brand-gta">GTA6</span><span class="brand-guide">GUIDE</span></div>
        <p class="footer-note">An independent, fan-made utility for Grand Theft Auto VI. Not affiliated with or endorsed by Rockstar Games or Take-Two Interactive. Game names and trademarks belong to their respective owners.</p>
      </div>
      <nav class="footer-links" aria-label="Footer">
        <a href="/cheats.html">Cheat codes</a>
        <a href="/about.html">About &amp; sources</a>
        <a href="/privacy.html">Privacy</a>
      </nav>
    </div>
    <div class="footer-bottom">
      <span>Fan-made guide. Last checked {{UPDATED_HUMAN}}.</span>
      <span>GTA6 Guide</span>
    </div>
  </div>
</footer>
</body>
</html>
"""
    replacements = {
        "{{TITLE}}": esc(title),
        "{{DESCRIPTION}}": esc(description),
        "{{CANONICAL}}": esc(canonical),
        "{{CLARITY_ID}}": CLARITY_ID,
        "{{GA_ID}}": GA_MEASUREMENT_ID,
        "{{EXTRA_HEAD}}": extra_head,
        "{{BODY_CLASS}}": esc(body_class),
        "{{ACTIVE_CHEATS}}": active_cheats,
        "{{ACTIVE_ABOUT}}": active_about,
        "{{CONTENT}}": content,
        "{{UPDATED_HUMAN}}": UPDATED_HUMAN,
    }
    for marker, value in replacements.items():
        template = template.replace(marker, value)
    return template


def write_page(name: str, text: str) -> None:
    target = ROOT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text.rstrip() + "\n", encoding="utf-8")


def page_home(data: dict) -> str:
    cheats = data["cheats"]
    total = len(cheats)
    codes = sum(c.get("code") is not None for c in cheats)
    category_count = len(data["categories"])
    content = f"""
<section class="home-hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">Fan-made lookup · Checked {UPDATED_HUMAN}</p>
      <h1 class="display">GTA 6 cheat codes,<br><span class="gradient-text">without the scavenger hunt.</span></h1>
      <p class="hero-lede">Grand Theft Auto VI is out now on PS5 and Xbox Series X|S. Search all 61 cheats, copy the D-pad sequence, and see exactly what unlocks it.</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="/cheats.html">Open the cheat finder <span aria-hidden="true">→</span></a>
        <a class="btn btn-secondary" href="#how-cheats-work">How cheats work <span aria-hidden="true">↓</span></a>
      </div>
      <p class="hero-note">No account. No download. And no recycled GTA 5 phone numbers.</p>
    </div>
    <aside class="status-card" aria-label="Cheat index status">
      <p class="status-kicker">Cheat index · Grand Theft Auto VI</p>
      <div class="status-total"><strong>{total}</strong><span>cheats indexed</span></div>
      <div class="status-split">
        <div class="status-cell ready"><span class="number">{codes}</span><span class="label">D-pad codes ready to copy</span></div>
        <div class="status-cell accent"><span class="number">{category_count}</span><span class="label">cheat categories</span></div>
      </div>
      <div class="status-foot" aria-hidden="true">
        <span class="dp-mini">↑</span><span class="dp-mini">→</span><span class="dp-mini">↓</span><span class="dp-mini">←</span><span class="dp-mini">↑</span><span class="dp-mini">←</span><span class="dp-mini">↓</span><span class="dp-mini">→</span>
      </div>
      <p class="status-foot-caption">All {codes} inputs matched in two updated guide tables. The $250,000 money cheat is one tap away.</p>
    </aside>
  </div>
</section>

<section class="section" aria-labelledby="finder-heading">
  <div class="wrap">
    <div class="section-heading">
      <h2 id="finder-heading">One list. Every code.</h2>
      <p>No walls of old cheat tables. No recycled phone numbers. Search all 61 cheats, copy the D-pad input, and check what unlocks it.</p>
    </div>
    <div class="feature-grid">
      <article class="panel feature-card main">
        <span class="micro-tag">Start here</span>
        <h3>Find the cheat. Copy the input.</h3>
        <p>Search by effect or filter by category. Every entry has a copyable D-pad sequence, ready to read on your phone while you play.</p>
        <a class="btn btn-primary" href="/cheats.html">Browse all {total} cheats <span aria-hidden="true">→</span></a>
      </article>
      <article class="panel feature-card">
        <span class="micro-tag">Before you try one</span>
        <h3>Save your game first.</h3>
        <p>Cheats stay locked until you finish the story, and each one has its own extra requirement. Once a cheat is active, saving and achievements/trophies are disabled for that session.</p>
        <ul class="tick-list">
          <li><strong>PS5:</strong> hold L1 + R1</li>
          <li><strong>Xbox:</strong> hold LB + RB</li>
          <li>Then tap the arrows on the D-pad</li>
        </ul>
      </article>
    </div>
  </div>
</section>

<section class="section section-tight" id="how-cheats-work" aria-labelledby="how-heading">
  <div class="wrap">
    <div class="section-heading">
      <h2 id="how-heading">How cheats work in GTA 6</h2>
      <p>Rockstar changed the rules this time. The input is a D-pad sequence instead of a phone number, and finishing the story is only the first gate.</p>
    </div>
    <div class="steps-3">
      <article class="step">
        <h3>Finish the story</h3>
        <p>The Cheats menu appears under <strong>Progress</strong> after the credits roll.</p>
      </article>
      <article class="step">
        <h3>Unlock that cheat</h3>
        <p>Each one has its own challenge, such as 25 shooting-range medals or 100 workouts. Its card lists the requirement.</p>
      </article>
      <article class="step">
        <h3>Enter the D-pad sequence</h3>
        <p>Open the in-game phone with D-pad Up, hold both shoulder buttons, then tap the arrows shown on the card.</p>
      </article>
    </div>
    <div class="callout info" style="margin-top: 16px;">
      <span class="callout-icon" aria-hidden="true">i</span>
      <div><strong>All {codes} inputs are here.</strong> We matched the full D-pad list from ShiftDelete (updated 2 Dec 2026) against Game8 (updated 16 Dec 2026): all {codes} agreed. Where guides still disagree on an unlock condition, the card says so.</div>
    </div>
  </div>
</section>
"""
    return layout(
        title="GTA6 Guide — Search 61 GTA 6 Cheat Codes & Unlock Requirements",
        description="Search all 61 GTA 6 cheats, copy any D-pad code, and check every unlock requirement. No old GTA 5 phone numbers. Updated 20 Dec 2026.",
        path="/",
        content=content,
        body_class="page-home",
    )


def render_cheat_card(cheat: dict, category_label: str) -> str:
    code = cheat["code"]
    search_parts = [cheat["name"], cheat["effect"], cheat["unlock"], category_label, cheat.get("note", "")]
    search_value = re.sub(r"\s+", " ", " ".join(search_parts)).strip().lower()
    search_value = esc(search_value)
    note = cheat.get("note")
    note_html = f'<p class="cheat-note"><strong>Note:</strong> {esc(note)}</p>' if note else ""
    dirs = "".join(f'<span class="dir" aria-hidden="true">{esc(ch)}</span>' for ch in code)
    action = f"""
      <div class="cheat-action">
        <div class="code-seq" role="img" aria-label="D-pad sequence: {esc(arrow_names(code))}">{dirs}</div>
        <button class="copy-btn" type="button" data-code="{esc(code)}" data-code-name="{esc(cheat['name'])}" aria-label="Copy D-pad sequence for {esc(cheat['name'])}">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
          <span class="copy-label">Copy code</span>
        </button>
      </div>"""
    return f"""
    <article class="cheat-card has-code" id="cheat-{esc(cheat['id'])}" data-category="{esc(cheat['category'])}" data-has-code="true" data-search="{search_value}">
      <div class="cheat-body">
        <div class="cheat-meta"><span class="tag">{esc(category_label)}</span><span class="badge ready">Code checked</span></div>
        <h3 class="cheat-name">{esc(cheat['name'])}</h3>
        <p class="cheat-effect">{esc(cheat['effect'])}</p>
        <p class="cheat-unlock"><span class="unlock-label">Unlock</span><span>{esc(cheat['unlock'])}</span></p>
        {note_html}
      </div>
      {action}
    </article>"""


def page_cheats(data: dict) -> str:
    cats = data["categories"]
    cat_labels = {c["id"]: c["label"] for c in cats}
    cat_order = {c["id"]: i for i, c in enumerate(cats)}
    # Python's sort is stable, so the source order is kept within each category.
    cheats = sorted(data["cheats"], key=lambda c: cat_order[c["category"]])
    total = len(cheats)
    codes = sum(c.get("code") is not None for c in cheats)

    cards = "".join(render_cheat_card(c, cat_labels[c["category"]]) for c in cheats)
    category_buttons = [f'<button class="chip" type="button" data-filter="all" aria-pressed="true">All <span class="count">{total}</span></button>']
    for cat in cats:
        category_buttons.append(
            f'<button class="chip" type="button" data-filter="{esc(cat["id"])}" aria-pressed="false">{esc(cat["label"])} <span class="count">{cat["count"]}</span></button>'
        )
    chips_html = "\n          ".join(category_buttons)

    faqs = [
        (
            "Are GTA 6 cheat codes the same on PS5 and Xbox?",
            "Yes. Every GTA 6 cheat uses a D-pad sequence, so the arrows are the same on both consoles. Only the shoulder buttons to open the cheat input differ: hold L1 + R1 on PS5, or LB + RB on Xbox.",
        ),
        (
            "Why isn't the cheat working?",
            "Finish the main story first. The Cheats menu only appears under Progress after the credits roll, and then each individual cheat still needs its listed task. Entering a sequence for a cheat you have not unlocked does nothing.",
        ),
        (
            "Do GTA 6 cheats disable saving or achievements?",
            "Yes. Using a cheat turns off saving and achievements/trophies for that session. Save your game before you try one, then reload to get back to normal progress. Anything you do while a cheat is active will not stick to your save.",
        ),
        (
            f"Is there a GTA 6 money cheat?",
            "Yes. The $250,000 money cheat is in the list. Finish the story, then enter ↑ → ↓ ← ↑ ← ↓ →. There is no invincibility or health cheat; Body Armor and No Fall Damage are the closest options.",
        ),
        (
            "Can I use GTA 5 phone cheats in GTA 6?",
            "No. GTA 5 uses phone numbers for its cheats. GTA 6 uses D-pad sequences entered through the in-game phone while you hold the shoulder buttons, so the old numbers do not apply.",
        ),
        (
            f"Are all {codes} GTA 6 cheat codes on this page?",
            f"Yes. Every D-pad sequence matched in two full updated lists: ShiftDelete (updated 2 Dec 2026) and Game8 (updated 16 Dec 2026). ShiftDelete says it cross-checked PowerPyx, GameSpot and GamesRadar. We have not personally pressed every sequence on a console; if a patch changes one, the card and source notes will be updated.",
        ),
    ]
    faq_html = "\n".join(
        f'<details class="faq-item"><summary>{esc(q)}</summary><div class="faq-answer"><p>{esc(a)}</p></div></details>'
        for q, a in faqs
    )
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faqs
        ],
    }
    web_schema = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": "GTA 6 Cheat Codes — All 61 D-Pad Sequences and Unlock Requirements",
        "url": BASE_URL + "/cheats.html",
        "dateModified": UPDATED_ISO,
        "isPartOf": {"@type": "WebSite", "name": "GTA6 Guide", "url": BASE_URL + "/"},
        "about": {"@type": "VideoGame", "name": "Grand Theft Auto VI"},
    }
    extra_head = (
        '<script type="application/ld+json">'
        + json.dumps(web_schema, ensure_ascii=False).replace("</", "<\\/")
        + "</script>\n<script type=\"application/ld+json\">"
        + json.dumps(faq_schema, ensure_ascii=False).replace("</", "<\\/")
        + "</script>"
    )
    content = f"""
<section class="page-hero">
  <div class="wrap">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep" aria-hidden="true">/</span><span>Cheat codes</span></nav>
    <p class="eyebrow">Checked {UPDATED_HUMAN} · {total} cheats · {codes} D-pad codes</p>
    <h1 class="display page-title">GTA 6 <span class="gradient-text">cheat codes</span></h1>
    <p class="page-lede">Every GTA 6 cheat in one searchable list. All {codes} D-pad sequences are ready to copy, with the unlock condition beside each one.</p>
    <div class="cheat-intro">
      <section class="quickstart" id="how-to-enter" aria-labelledby="enter-heading">
        <div class="quickstart-head">
          <h2 id="enter-heading">How to enter a cheat</h2>
          <div class="console-row" aria-label="Shoulder buttons by console">
            <span class="console-pill"><strong>PS5</strong> hold <kbd>L1</kbd> + <kbd>R1</kbd></span>
            <span class="console-pill"><strong>Xbox</strong> hold <kbd>LB</kbd> + <kbd>RB</kbd></span>
          </div>
        </div>
        <ol class="quickstart-steps">
          <li><span class="step-label">Step 01</span><p><strong>Finish the story.</strong> The Cheats menu appears under Progress after the credits.</p></li>
          <li><span class="step-label">Step 02</span><p><strong>Unlock that cheat.</strong> Each one has its own challenge. The requirement is printed on every card below.</p></li>
          <li><span class="step-label">Step 03</span><p><strong>Open the phone and enter the sequence.</strong> Press D-pad Up for the phone, keep both shoulder buttons held, then tap the arrows.</p></li>
        </ol>
      </section>
      <div class="callout"><span class="callout-icon" aria-hidden="true">!</span><div><strong>Save first.</strong> Any active cheat disables saving and achievements/trophies for that session. The money cheat is for messing around, not for building a save.</div></div>
      <div class="callout info"><span class="callout-icon" aria-hidden="true">i</span><div><strong>How this list is checked:</strong> all {codes} sequences matched in the full tables from ShiftDelete (updated 2 Dec) and Game8 (updated 16 Dec). Conflicting unlock conditions are flagged on the card rather than hidden.</div></div>
    </div>
  </div>
</section>

<section class="finder" id="cheat-finder" aria-label="GTA 6 cheat finder">
  <div class="wrap">
    <div class="finder-toolbar">
      <div class="search-row">
        <div class="search-wrap">
          <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
          <label class="sr-only" for="cheat-search">Search cheat codes</label>
          <input class="search-input" id="cheat-search" name="cheat-search" type="search" placeholder="Search cheats: ammo, tank, weather…" autocomplete="off" spellcheck="false">
          <button class="search-clear" id="search-clear" type="button" aria-label="Clear search" hidden>×</button>
        </div>
      </div>
      <div class="filter-row">
        <div class="chip-set" role="group" aria-label="Filter cheats by category">
          {chips_html}
        </div>
      </div>
    </div>
    <div class="result-line">
      <p id="result-count" role="status" aria-live="polite">Showing all {total} cheats</p>
      <span class="legend"><span class="legend-dot" aria-hidden="true"></span> All {codes} sequences matched in two updated guides</span>
    </div>
    <div class="cheat-grid" id="cheat-grid">
{cards}
    </div>
    <div class="empty-state" id="empty-state" hidden>
      <h2>No cheat matches that search.</h2>
      <p>Try a shorter word like “ammo”, “vehicle” or “weather”, or clear the filters to see all {total} cheats.</p>
      <button class="btn btn-secondary" id="reset-filters" type="button">Reset filters</button>
    </div>
    <noscript><div class="callout info" style="margin-top: 18px;"><span class="callout-icon" aria-hidden="true">i</span><div>Search and copy buttons need JavaScript. Every cheat is still listed above.</div></div></noscript>
  </div>
</section>

<section class="section" id="faq" aria-labelledby="faq-heading">
  <div class="wrap">
    <div class="prose">
      <div class="section-heading">
        <h2 id="faq-heading">GTA 6 cheats: quick answers</h2>
      </div>
      <div class="faq-list">
        {faq_html}
      </div>
      <div class="sources">
        <h2>Sources &amp; update notes</h2>
        <p>This page compares public guide tables; it is not a record of our own controller tests. Last checked {UPDATED_HUMAN}.</p>
        <ul>
          <li><a href="https://shiftdelete.net/en/gta-6-cheats" target="_blank" rel="noopener noreferrer">ShiftDelete — GTA 6 Cheats: All 61 Codes and How to Unlock Them</a> <span class="source-date">(updated 2 Dec 2026)</span>. Full table of {codes} sequences; the article says it compared PowerPyx, GameSpot and GamesRadar and corrected three typos in circulating lists.</li>
          <li><a href="https://game8.co/games/GTA-6/archives/638611" target="_blank" rel="noopener noreferrer">Game8 — List of All 61 Cheats and How to Unlock Them</a> <span class="source-date">(updated 16 Dec 2026)</span>. Full table of {codes} sequences; every input matched ShiftDelete when checked on {UPDATED_HUMAN}.</li>
          <li><a href="https://www.videogameschronicle.com/guide/gta-6-cheats-how-to-unlock/" target="_blank" rel="noopener noreferrer">VGC — GTA 6 cheats: All the codes and how to unlock them</a> <span class="source-date">(updated 4 Dec 2026)</span>. Used for unlock requirements and the save/trophy warning.</li>
          <li><a href="https://www.eurogamer.net/all-gta-6-cheats" target="_blank" rel="noopener noreferrer">Eurogamer — All GTA 6 cheat codes on PS5 and Xbox Series X</a> <span class="source-date">(updated 28 Nov 2026)</span>. Used for the category counts, entry steps and save warning.</li>
          <li>Earlier checks: <a href="https://www.gameleap.com/articles/gta-6-cheats-codes" target="_blank" rel="noopener noreferrer">GameLeap</a> (22 Nov 2026) and <a href="https://vandal.elespanol.com/en/grand-theft-auto-6/gta-6-cheats.html" target="_blank" rel="noopener noreferrer">Vandal</a> (19 Nov 2026), used as a third read on unlock requirements.</li>
          <li><a href="https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available" target="_blank" rel="noopener noreferrer">Rockstar Games — Grand Theft Auto VI Now Available</a> <span class="source-date">(19 Nov 2026)</span>. Used for the launch status on the home page.</li>
        </ul>
        <p style="margin-top: 12px;">Found a wrong code or a requirement that changed? Email <a href="mailto:yxhtl@proton.me">yxhtl@proton.me</a> with a public source. We will re-check before changing the table.</p>
      </div>
      <p class="updated-line"><span><strong>Last checked:</strong> {UPDATED_HUMAN}</span><span><strong>Total:</strong> {total} cheats</span><span><strong>Sequences matched:</strong> {codes}</span></p>
    </div>
  </div>
</section>
<script src="/js/cheats.js" defer></script>
"""
    return layout(
        title="GTA 6 Cheat Codes: All 61 D-Pad Codes & Unlock Requirements",
        description="Search all 61 GTA 6 cheats by type. Copy every D-pad code, see what unlocks it, and learn how cheats work on PS5 and Xbox.",
        path="/cheats.html",
        content=content,
        body_class="page-cheats",
        extra_head=extra_head,
    )


def page_about() -> str:
    content = f"""
<section class="page-hero compact">
  <div class="wrap">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep" aria-hidden="true">/</span><span>About</span></nav>
    <h1 class="display page-title">About GTA6 Guide</h1>
    <p class="page-lede">A small, independent fan project. Right now it does one job: help you find a GTA 6 cheat and understand how to unlock it.</p>
  </div>
</section>
<section class="section section-tight info-page">
  <div class="wrap">
    <div class="prose">
      <h2>What this site is</h2>
      <p>GTA6 Guide is a fan-made resource for Grand Theft Auto VI. It was rebuilt after launch around a single searchable list of the game's 61 cheats. For each one we show the effect, the unlock requirement and the D-pad sequence.</p>
      <p>Grand Theft Auto VI launched on 19 November 2026 for PlayStation 5 and Xbox Series X|S. The old pre-launch pages on this domain were removed so they could not send visitors to stale information.</p>
      <h2>How codes are checked</h2>
      <p>All 61 D-pad sequences matched in two full public guide tables updated after launch: ShiftDelete (2 December 2026) and Game8 (16 December 2026). ShiftDelete says it compared PowerPyx, GameSpot and GamesRadar and corrected three typos in other circulating lists. We also cross-read VGC, Eurogamer, GameLeap and Vandal for the unlock conditions.</p>
      <p>We have not personally play-tested every sequence. Codes and requirements can change with a game update, and guides still disagree on a few unlock conditions; those cases are flagged on the relevant card. The full source list and check date are on the <a href="/cheats.html">cheat codes page</a>.</p>
      <h2>Corrections</h2>
      <p>If a code is wrong or a requirement has changed, email <a href="mailto:yxhtl@proton.me">yxhtl@proton.me</a>. Include the cheat name, the input you saw and where it was published.</p>
      <h2>Independence</h2>
      <p>GTA6 Guide is not affiliated with, endorsed by or connected to Rockstar Games or Take-Two Interactive. “Grand Theft Auto”, “GTA”, “GTA 6” and related names, logos and characters belong to their respective owners. Game facts are reported for informational purposes.</p>
      <p class="updated-line"><span><strong>Last updated:</strong> {UPDATED_HUMAN}</span></p>
    </div>
  </div>
</section>
"""
    return layout(
        title="About GTA6 Guide — Fan-made GTA 6 Cheat Code Finder",
        description="About GTA6 Guide: an independent fan project with a searchable GTA 6 cheat list, source notes and a clear publishing standard.",
        path="/about.html",
        content=content,
        body_class="page-about",
    )


def page_privacy() -> str:
    content = f"""
<section class="page-hero compact">
  <div class="wrap">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep" aria-hidden="true">/</span><span>Privacy</span></nav>
    <h1 class="display page-title">Privacy</h1>
    <p class="page-lede">Short version: no accounts, no forms, no ads. The site uses one existing analytics script.</p>
  </div>
</section>
<section class="section section-tight info-page">
  <div class="wrap">
    <div class="prose">
      <h2>What we collect</h2>
      <p>GTA6 Guide has no account system, comment box, contact form, newsletter or file upload. Nothing you type into the cheat search is sent to us or stored on a server; filtering happens in your browser.</p>
      <h2>Measurement</h2>
      <p>This site uses Microsoft Clarity (project ID <code>{CLARITY_ID}</code>) and Google Analytics 4 (measurement ID <code>{GA_MEASUREMENT_ID}</code>, the same property used on yxhtl.com) to understand page views and interactions, such as clicking a copy button or a category filter. These tools may collect device and browser information, approximate location and cookie identifiers. See <a href="https://privacy.microsoft.com/privacystatement" target="_blank" rel="noopener noreferrer">Microsoft's privacy statement</a> and <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">Google's privacy policy</a> for how they handle that data.</p>
      <h2>Hosting</h2>
      <p>The site is hosted on GitHub Pages. GitHub may process standard technical logs, such as your IP address, browser type and requested URL, to operate and secure the service. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener noreferrer">GitHub privacy statement</a>.</p>
      <h2>Ads and affiliates</h2>
      <p>There are no display ads and no affiliate links on this version of the site. If that changes, this page will be updated before those tools go live.</p>
      <h2>Questions</h2>
      <p>Email <a href="mailto:yxhtl@proton.me">yxhtl@proton.me</a> with any privacy question about this fan project.</p>
      <p class="updated-line"><span><strong>Last updated:</strong> {UPDATED_HUMAN}</span></p>
    </div>
  </div>
</section>
"""
    return layout(
        title="Privacy Policy — GTA6 Guide",
        description="Privacy policy for GTA6 Guide: no accounts or forms, local-only search, GitHub Pages hosting and Microsoft Clarity measurement.",
        path="/privacy.html",
        content=content,
        body_class="page-privacy",
    )


def page_404() -> str:
    content = """
<section class="wrap not-found">
  <div>
    <p class="big-code" aria-hidden="true">404</p>
    <h1>This route is a dead end.</h1>
    <p>The old guide pages were removed after launch. The live tool is the GTA 6 cheat code finder.</p>
    <div class="hero-actions" style="justify-content: center;">
      <a class="btn btn-primary" href="/cheats.html">Open the cheat finder <span aria-hidden="true">→</span></a>
      <a class="btn btn-secondary" href="/">Go to home</a>
    </div>
  </div>
</section>
"""
    page = layout(
        title="Page not found — GTA6 Guide",
        description="This page does not exist. Open the GTA 6 cheat code finder.",
        path="/404.html",
        content=content,
        body_class="page-404",
    )
    return page.replace(
        '<meta name="theme-color" content="#090411">',
        '<meta name="robots" content="noindex, follow">\n<meta name="theme-color" content="#090411">',
        1,
    )


def sitemap() -> str:
    entries = [
        ("/", "1.0"),
        ("/cheats.html", "0.9"),
        ("/about.html", "0.3"),
        ("/privacy.html", "0.2"),
    ]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, priority in entries:
        loc = BASE_URL + path
        lines += [
            "  <url>",
            f"    <loc>{loc}</loc>",
            f"    <lastmod>{UPDATED_ISO}</lastmod>",
            f"    <priority>{priority}</priority>",
            "  </url>",
        ]
    lines.append("</urlset>")
    return "\n".join(lines)


def main() -> None:
    data = load_cheats()
    pages = {
        "index.html": page_home(data),
        "cheats.html": page_cheats(data),
        "about.html": page_about(),
        "privacy.html": page_privacy(),
        "404.html": page_404(),
        "sitemap.xml": sitemap(),
        "robots.txt": f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml",
    }
    for name, text in pages.items():
        write_page(name, text)
    print(f"Built {len(pages)} files. Cheats: {len(data['cheats'])}; D-pad codes: {sum(c.get('code') is not None for c in data['cheats'])}.")


if __name__ == "__main__":
    main()
