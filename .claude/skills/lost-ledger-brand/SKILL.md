---
name: lost-ledger-brand
description: Lost Ledger brand rules (logo, colours, fonts, art style). Use before making a logo, banner, profile picture, thumbnail style or any channel graphic.
---

# Lost Ledger brand (channel renamed Wonky Yore, 20 Dec 2026)

- **Current logo and banners (owner's choice, 24 Dec 2026):** the explorer of the videos, brown cloak, red scarf, gold eyes, raised lantern:
  `branding/wonky-yore/toon-perfil.png` (both channels), `toon-banner-wonky-yore.jpg`, `toon-banner-torto-no-tempo.jpg`; source `make_toon.py`. Font Abril
  Fatface. He saw the note that a brown hood with yellow eyes recalls Star Wars' Jawas and kept the brown. Always show the lantern and red scarf.
- Before that (20 Dec 2026, option A): `branding/wonky-yore/` (source `make.js`: logo-A-explorador.png, perfil.jpg, banner-youtube.jpg). Banner title "WONKY YORE" in Anton with slightly tilted letters, tagline "WEIRD TRUE HISTORY" in Cinzel gold.

- Logo (owner's choice, Dec 2026): hooded explorer with a **brown cloak** holding a glowing lantern, flat silhouette,
  navy background with warm lantern glow. Source: `branding/v2/concepts.js` (SVG, render with `branding/v2/render.js`
  via Node Playwright). Final PNG: `branding/escolhido/logo-explorador.png (perfil.jpg 800x800, banner-youtube.jpg 2560x1440; banner source branding/v2/banner.js)`.
- Colours: navy `#0E1A2B` / `#16324F`, gold `#F2B632`, cream `#F5ECD7`, cloak browns `#4A2C17` → `#A8692F`.
- Fonts: Anton (titles, captions), Cinzel (classic accents). Both OFL in `assets/fonts/`.
- Channel icon rules (from research on big faceless channels): ONE bold symbol, high contrast, no small text,
  must read at 36 px in a circle. Always check at feed size (see the comparison sheet in render.js).
- Video art style: `config.yaml` → `images.style_prefix/suffix` (one graphic-novel 2D style for every scene).
- For new artwork use the `canvas-design` skill (Anthropic, Apache-2.0) for composition, then these brand rules.
- Send previews to the owner with the "Send images to Telegram" workflow (folder input); he picks by replying.
