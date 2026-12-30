#!/usr/bin/env python3
"""
PlayBox Mobile static site generator (zero dependencies).
Reads data/games.json and builds:
  - assets/js/posts.js   (used by homepage instant search & filters)
  - games/<slug>.html    (standalone SEO-friendly blog pages for direct TikTok/IG links)
  - sitemap.xml          (lists homepage + every game blog page)

Usage:
  python3 build_games.py
"""

import html
import json
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(ROOT, "data", "games.json")
POSTS_JS_PATH = os.path.join(ROOT, "assets", "js", "posts.js")
GAMES_DIR = os.path.join(ROOT, "games")
SITEMAP_PATH = os.path.join(ROOT, "sitemap.xml")

SITE_URL = "https://playboxmobile.github.io"
MAIN_TELEGRAM = "https://t.me/PlayBoxMobile"
BACKUP_TELEGRAM = "https://t.me/PlayBoxBackup"
INSTAGRAM_URL = "https://www.instagram.com/playbox_mobile?lqvp=MWsyaDI4d3lnN2tvdw=="
TIKTOK_URL = "https://www.tiktok.com/@centre.cb?_r=1&_t=ZS-9CdepfpjraX"


def esc(val: str) -> str:
    return html.escape(str(val or ""), quote=True)


def fmt_date(iso: str) -> str:
    try:
        return datetime.strptime(iso, "%Y-%m-%d").strftime("%b %d, %Y")
    except Exception:
        return iso


def render_paragraphs(items: list[str]) -> str:
    return "\n".join(f"        <p>{esc(p)}</p>" for p in items)


def render_ul(items: list[str]) -> str:
    lis = "\n".join(f"          <li>{esc(i)}</li>" for i in items)
    return f"        <ul>\n{lis}\n        </ul>"


def render_ol(items: list[str]) -> str:
    lis = "\n".join(f"          <li>{esc(i)}</li>" for i in items)
    return f"        <ol>\n{lis}\n        </ol>"


def render_faq(items: list[dict]) -> str:
    blocks = []
    for item in items:
        blocks.append(
            f"""          <details class="faq-item">
            <summary>{esc(item.get("q", ""))}</summary>
            <p>{esc(item.get("a", ""))}</p>
          </details>"""
        )
    return "\n".join(blocks)


def render_related(current: dict, all_games: list[dict]) -> str:
    others = [g for g in all_games if g["slug"] != current["slug"]]
    # Prefer games sharing a category, then take up to 2
    cur_cats = set(current.get("categories", []))
    others.sort(key=lambda g: len(cur_cats.intersection(g.get("categories", []))), reverse=True)
    picked = others[:2]
    cards = []
    for g in picked:
        primary_cat = (g.get("categories") or ["Game"])[0]
        size = (g.get("specs") or {}).get("size", "")
        cards.append(
            f"""          <a class="game-card" href="{esc(g["slug"])}.html">
            <div class="game-card__media">
              <img src="../{esc(g["banner"])}" alt="{esc(g["title"])} banner" loading="lazy" width="1200" height="675" />
              <span class="game-card__badge">{esc(primary_cat)}</span>
            </div>
            <div class="game-card__body">
              <div class="game-card__meta">
                <span>{esc(fmt_date(g.get("date", "")))}</span>
                <span class="game-card__size">{esc(size)}</span>
              </div>
              <h3 class="game-card__title">{esc(g["title"])}</h3>
              <p class="game-card__desc">{esc(g.get("teaser", ""))}</p>
            </div>
          </a>"""
        )
    return "\n".join(cards)


def build_game_page(game: dict, all_games: list[dict]) -> str:
    slug = game["slug"]
    title = game["title"]
    page_title = f"{title} on Android — Guide, Specs & Game Link | PlayBox Mobile"
    meta_desc = game.get("teaser") or game.get("subtitle") or ""
    page_url = f"{SITE_URL}/games/{slug}.html"
    og_image = f"{SITE_URL}/{game['banner']}"
    specs = game.get("specs", {})

    cat_badges = "\n".join(
        f'          <span class="article-cat">{esc(c)}</span>' for c in game.get("categories", [])
    )
    tag_badges = "\n".join(
        f'          <span class="tag-pill">{esc(t)}</span>' for t in game.get("tags", [])
    )

    spec_rows = [
        ("Genre", specs.get("genre", "")),
        ("Download Size", specs.get("size", "")),
        ("Platform / Android", specs.get("platform", "")),
        ("Mode", specs.get("mode", "")),
        ("Developer / Year", specs.get("developer", "")),
    ]
    specs_html = "\n".join(
        f"            <tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in spec_rows if v
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(meta_desc)}" />
  <link rel="canonical" href="{esc(page_url)}" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="{esc(page_title)}" />
  <meta property="og:description" content="{esc(meta_desc)}" />
  <meta property="og:url" content="{esc(page_url)}" />
  <meta property="og:image" content="{esc(og_image)}" />
  <meta name="theme-color" content="#0A0E17" />
  <link rel="stylesheet" href="../assets/css/style.css" />
</head>
<body>
  <div class="reading-progress" aria-hidden="true">
    <div id="reading-progress-fill" class="reading-progress__fill"></div>
  </div>

  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="../" aria-label="PlayBox Mobile Home">
        <span class="brand-mark">PB</span>
        <span class="brand-text">PlayBox <span>Mobile</span></span>
      </a>
      <a class="header-cta" href="../">&larr; All Games</a>
    </div>
  </header>

  <main class="container container--article article-wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="../">Home</a>
      <span>/</span>
      <span>{esc((game.get("categories") or ["Games"])[0])}</span>
      <span>/</span>
      <span>{esc(title)}</span>
    </nav>

    <article>
      <header class="article-hero">
        <div class="article-tags">
{cat_badges}
{tag_badges}
        </div>
        <h1>{esc(title)}</h1>
        <p class="article-subtitle">{esc(game.get("subtitle", ""))}</p>
        <div class="article-byline">
          <span>Published {esc(fmt_date(game.get("date", "")))} &middot; {esc(game.get("readTime", "4 min read"))}</span>
          <a class="scroll-hint" href="#game-link-section">&darr; Scroll to Game Link</a>
        </div>
        <div class="article-banner">
          <img src="../{esc(game["banner"])}" alt="{esc(title)} Android banner" width="1200" height="675" />
        </div>
      </header>

      <!-- AD SLOT: Top of Article (hidden automatically when empty) -->
      <!-- Paste your Adsterra / Monetag banner or native script inside the div below -->
      <div class="ad-slot ad-top"></div>

      <section class="specs-card" aria-label="Quick specifications">
        <h2>Quick Specs</h2>
        <table class="specs-table">
          <tbody>
{specs_html}
          </tbody>
        </table>
      </section>

      <section class="article-section">
        <h2>Overview</h2>
{render_paragraphs(game.get("overview", []))}
      </section>

      <section class="article-section">
        <h2>Story &amp; Gameplay</h2>
{render_paragraphs(game.get("storyGameplay", []))}
      </section>

      <!-- AD SLOT: In-Article 1 (hidden automatically when empty) -->
      <!-- Paste your Adsterra / Monetag banner or native script inside the div below -->
      <div class="ad-slot ad-in-article-1"></div>

      <section class="article-section">
        <h2>Key Features</h2>
{render_ul(game.get("keyFeatures", []))}
      </section>

      <section class="article-section">
        <h2>Tips &amp; Controls</h2>
{render_ul(game.get("tipsControls", []))}
      </section>

      <section class="article-section">
        <h2>Device Requirements &amp; Performance Notes</h2>
{render_ul(game.get("requirements", []))}
        <div class="callout">
          <strong>Tip:</strong> Performance varies across chipsets and Android versions. Closing heavy background apps and keeping at least 2 GB of free storage helps prevent stutters.
        </div>
      </section>

      <!-- AD SLOT: In-Article 2 (hidden automatically when empty) -->
      <!-- Paste your Adsterra / Monetag banner or native script inside the div below -->
      <div class="ad-slot ad-in-article-2"></div>

      <section class="article-section">
        <h2>Installation &amp; Setup Guide</h2>
{render_ol(game.get("installation", []))}
      </section>

      <section class="article-section">
        <h2>Frequently Asked Questions</h2>
        <div class="faq-list">
{render_faq(game.get("faq", []))}
        </div>
      </section>

      <!-- AD SLOT: Bottom Before Game Link (hidden automatically when empty) -->
      <!-- Paste your Adsterra / Monetag banner or native script inside the div below -->
      <div class="ad-slot ad-bottom"></div>

      <section id="game-link-section" class="cta-box">
        <h2>Ready for {esc(title)}?</h2>
        <p>Tap the button below to go straight to the official PlayBox Mobile Telegram post for this game.</p>
        <a class="btn-neon btn-neon--lg" href="{esc(game.get("gameLink", MAIN_TELEGRAM))}" target="_blank" rel="noopener">Game Link</a>
      </section>

      <div class="article-nav-bottom">
        <a class="btn-outline" href="../">&larr; Back to All Games</a>
      </div>
    </article>

    <section class="related-section" aria-label="Related games">
      <h2>Related Games</h2>
      <div class="related-grid">
{render_related(game, all_games)}
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div>
        <div class="footer-brand">PlayBox <span>Mobile</span></div>
        <p class="footer-desc">Mobile gaming guides, ports &amp; community releases.</p>
      </div>

      <!-- Main Telegram Channel (preserved from repository) -->
      <a class="footer-main-link" href="{esc(MAIN_TELEGRAM)}" target="_blank" rel="noopener">
        Main Telegram Channel
      </a>

      <!-- Backup Channel sits right next to Instagram and TikTok -->
      <nav class="footer-socials" aria-label="Social and backup links">
        <a href="{esc(BACKUP_TELEGRAM)}" target="_blank" rel="noopener">Backup Channel</a>
        <a href="{esc(INSTAGRAM_URL)}" target="_blank" rel="noopener">Instagram</a>
        <a href="{esc(TIKTOK_URL)}" target="_blank" rel="noopener">TikTok</a>
      </nav>

      <p class="footer-copy">&copy; 2026 PlayBox Mobile. All game trademarks belong to their respective owners.</p>
    </div>
  </footer>

  <script src="../assets/js/app.js"></script>
</body>
</html>
"""


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        games = json.load(f)

    # Sort newest first
    games.sort(key=lambda g: g.get("date", ""), reverse=True)

    # Write lightweight assets/js/posts.js for instant homepage search
    posts_summary = [
        {
            "slug": g["slug"],
            "title": g["title"],
            "teaser": g["teaser"],
            "date": g["date"],
            "banner": g["banner"],
            "categories": g.get("categories", []),
            "tags": g.get("tags", []),
            "keywords": g.get("keywords", []),
            "specs": g.get("specs", {}),
            "gameLink": g.get("gameLink", MAIN_TELEGRAM),
        }
        for g in games
    ]
    posts_js = (
        "/* AUTO-GENERATED by build_games.py from data/games.json */\n"
        "/* Edit data/games.json and run `python3 build_games.py` to update everything. */\n"
        "window.POSTS = " + json.dumps(posts_summary, indent=2, ensure_ascii=False) + ";\n"
    )
    with open(POSTS_JS_PATH, "w", encoding="utf-8") as f:
        f.write(posts_js)

    # Generate standalone /games/<slug>.html pages
    os.makedirs(GAMES_DIR, exist_ok=True)
    for g in games:
        out_path = os.path.join(GAMES_DIR, f"{g['slug']}.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(build_game_page(g, games))
        print(f"Generated games/{g['slug']}.html")

    # Generate sitemap.xml
    urls = [f"""  <url>
    <loc>{SITE_URL}/</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>"""]
    for g in games:
        urls.append(
            f"""  <url>
    <loc>{SITE_URL}/games/{esc(g["slug"])}.html</loc>
    <lastmod>{esc(g.get("date", ""))}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>"""
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    with open(SITEMAP_PATH, "w", encoding="utf-8") as f:
        f.write(sitemap)
    print(f"Updated assets/js/posts.js and sitemap.xml ({len(games)} games)")


if __name__ == "__main__":
    main()
