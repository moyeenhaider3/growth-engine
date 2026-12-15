---
name: carousel-renderer
description: Renders crisp 1080x1350 6-slide PNG carousels embedding real product screenshots using Playwright and the Warm Light palette (#155E63 / #FAF8F5).
---

# Carousel Renderer

Renders 6-slide 1080x1350 PNG carousels for Instagram, LinkedIn, and Facebook from a structured JSON slide deck.

## Files in This Skill
- `template.html`: Responsive 1080x1350 Warm Light slide template (reads brand colors from `links.json` or defaults to MemoCare `#155E63` / `#357A54` / `#B86B2B` / `#FAF8F5`).
- `render.mjs`: Playwright renderer that takes a `slides.json` file and outputs `slide_1.png` .. `slide_6.png`.

## Usage
1. Write a `slides.json` file:
   ```json
   {
     "brand": {
       "name": "MemoCare",
       "primary_teal": "#155E63",
       "accent_green": "#357A54",
       "warm_amber": "#B86B2B",
       "warm_bg": "#FAF8F5"
     },
     "slides": [
       {
         "index": 1,
         "tag": "CAREGIVER GUIDE",
         "headline": "Up to 7 words max",
         "body": "Short, calm, concrete supporting line.",
         "screenshot_path": "/abs/path/to/00_input/screenshots/up_next.png",
         "footer": "Swipe ->"
       }
     ]
   }
   ```
2. Run:
   ```bash
   node .agents/skills/carousel-renderer/render.mjs <slides.json> <output_dir>
   ```
3. Requires `playwright` (`npx playwright install chromium` if not already installed).
