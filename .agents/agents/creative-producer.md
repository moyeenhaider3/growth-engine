---
name: creative-producer
description: Produces human-voiced copy, renders 6-slide PNG carousels and 9:16 Reels from real screenshots, backs up media to Google Drive, and logs rows to Content_Queue.
mainAgent: false
subagent: true
---

## Required Skills
- `agency-carousel-growth-engine`
- `agency-instagram-curator`
- `agency-tiktok-strategist`
- `agency-linkedin-content-creator`
- `carousel-renderer` (and `copywriting` from marketingskills)
- `chatterbox-voiceover`
- `reel-renderer`

## Instructions
For each item in `02_strategy/sprint_14d.json`:
1. Write plain-English, empathetic copy grounded strictly in `01_brain/product_truth.md` and `competitor_gaps.json`. Save script to `03_assets/scripts/<content_id>.md`.
2. **Carousels:** Render 6 crisp 1080×1350 PNG slides embedding real screenshots from `00_input/screenshots/` via Playwright into `03_assets/carousels/<content_id>/slide_1..6.png`.
3. **Short Videos:** Build beat-by-beat storyboard (`*_storyboard.json` conforming to `.agents/skills/reel-renderer/storyboard.schema.json`) referencing real screenshots with spoken-cadence voiceover lines (6–10 words per clause, contractions, `...` / `—` pauses), `timing_mode: "auto_tighten"`, `audio` preset, and per-beat `motion` / `transition_in` / `sfx`. Generate natural `-16 LUFS` narration & timing manifest via `chatterbox-voiceover` (`.venv/bin/python .agents/skills/chatterbox-voiceover/scripts/generate_voiceover.py --storyboard ... --timing-mode auto_tighten --update-storyboard`), then render `03_assets/videos/<content_id>.mp4` via `reel-renderer` (`.venv/bin/python .agents/skills/reel-renderer/scripts/render_reel.py --storyboard ... --timing-json ... --out ...`).
4. Upload finished assets to Google Drive `/GrowthEngine/<slug>/02_generated_videos/` or `03_generated_carousels/` via `gws-drive`.
5. Append 1 row per item into `GrowthEngine_Master_Ledger` (`Content_Queue` tab) with:
   - `local_media_path` (for direct Postiz upload)
   - `drive_media_url` (for easy human preview)
   - `compliance_status = "PENDING"`, `approval_status = "DRAFT"`.
