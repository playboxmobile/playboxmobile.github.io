# PlayBox Mobile (`playboxmobile.github.io`)

Fast, mobile-first static game blog and Telegram distribution hub using the **PlayBox Neon** dark theme (`#0A0E17` + cyan/purple accents).

## How to Add a New Game

1. Upload your banner image (`1200×675` `.jpg` or `.webp`) into `assets/img/`.
2. Open `data/games.json` and copy-paste one of the existing game objects at the top of the list:
   - Change `slug` (this becomes the direct URL: `https://playboxmobile.github.io/games/<slug>.html`)
   - Update `title`, `subtitle`, `teaser`, `date`, `banner`, `categories`, `tags`, `keywords`
   - Paste the exact Telegram message link into `gameLink` (for example: `"https://t.me/PlayBoxMobile/123"`)
   - Fill in `specs`, `overview`, `storyGameplay`, `keyFeatures`, `tipsControls`, `requirements`, `installation`, and `faq`
3. Run the generator to rebuild `assets/js/posts.js`, every `/games/<slug>.html` page, and `sitemap.xml`:

```bash
python3 build_games.py
```

4. Commit and push the updated files (including the generated `games/*.html`) to the `main` branch.

*(GitHub Pages serves pure static HTML/CSS/JS—zero backend or runtime build step needed.)*

## Where to Paste Ad Codes (Adsterra / Monetag)

Every game page has 4 collapsed ad slots that stay invisible while empty so the site never looks broken:

- `<div class="ad-slot ad-top"></div>` — right under the hero banner
- `<div class="ad-slot ad-in-article-1"></div>` — between Story/Gameplay and Key Features
- `<div class="ad-slot ad-in-article-2"></div>` — between Requirements and Setup Guide
- `<div class="ad-slot ad-bottom"></div>` — right above the **Game Link** button

The homepage also has `.ad-home-top` and `.ad-home-bottom`.

To place ads across **all** game pages at once, paste your ad script inside those divs in `build_games.py` and re-run `python3 build_games.py`.

## Direct Links for TikTok / Instagram

Link straight to any game's dedicated page:
- `https://playboxmobile.github.io/games/red-dead-redemption.html`
- `https://playboxmobile.github.io/games/need-for-speed-most-wanted.html`
- `https://playboxmobile.github.io/games/fifa-19-android.html`
