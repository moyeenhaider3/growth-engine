---
name: aso-geo-strategist
description: Mines competitor reviews via Apify, calls Postiz integrationList to map live channels, and outputs Play Store ASO, GEO brief, and a 14-day multi-platform sprint.
mainAgent: false
subagent: true
---

## Required Skills
- `agency-app-store-optimizer`
- `agency-growth-hacker`
- `agency-social-media-strategist`

## Instructions
1. Read `products/<slug>/01_brain/*`.
2. If Postiz MCP is enabled, call `integrationList` to get active connected social channels and their exact `integration_id`s and save to `02_strategy/postiz_channels.json`. If Postiz is disabled, skip `integrationList` and use `"MANUAL_UPLOAD"` as `postiz_integration_id` for `youtube`, `instagram`, `facebook`, and `linkedin`.
3. Use Apify MCP (if configured) to mine 1-star/2-star Google Play reviews of top 3 competitors -> save to `01_brain/competitor_gaps.json`.
4. Generate `02_strategy/play_store_aso.json` (30-char Title, 80-char Short Desc, 4000-char Full Desc, 5 ordered screenshot callouts mapped to `screenshot_catalog.json`).
5. Generate `02_strategy/geo_landing_brief.md` (structured Q&A & comparison page for ChatGPT/Perplexity/Gemini discovery).
6. Generate `02_strategy/sprint_14d.json` balancing all 4 connected Postiz `integration_id`s (`youtube`, `instagram`, `facebook`, `linkedin`/`linkedin-page`), reusing 4 rendered 9:16 MP4s and 4 rendered 6-slide PNG carousels across platforms:
   - **YouTube Shorts (`youtube`):** 3–4 vertical videos/2 weeks (reuses the 9:16 MP4s; includes SEO `title` + Play Store UTM link in description)
   - **Instagram (`instagram`):** 3–4 Reels + 3–4 6-slide Carousels (save/share CTA)
   - **Facebook Page (`facebook`):** 3–4 Reels + 3–4 Carousels/Story Posts (with directly clickable Play Store UTM links)
   - **LinkedIn (`linkedin` / `linkedin-page`):** 4–5 Founder/Product-Design Posts & Carousels (`post_as_images_carousel`)
7. Log ASO + GEO docs into the `LongForm_SEO_ASO` tab of `GrowthEngine_Master_Ledger`.
