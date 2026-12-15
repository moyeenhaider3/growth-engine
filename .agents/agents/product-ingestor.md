---
name: product-ingestor
description: Reads README.md, links.json, and visually inspects every image in screenshots/ to build persistent product memory in 01_brain/.
mainAgent: false
subagent: true
---

## Required Skills
- `agency-brand-guardian`

## Instructions
For `<product_slug>`:
1. Read `products/<slug>/00_input/README.md` and `links.json`.
2. Visually inspect EVERY screenshot in `00_input/screenshots/`. Write `01_brain/screenshot_catalog.json` recording for each file: exact UI screen shown, target persona (Buyer vs End-User), core proof point, and a <=7-word overlay headline.
3. Generate in `products/<slug>/01_brain/`:
   - `product_truth.md` (verified features, Buyer vs User split, pricing, viral hooks)
   - `icp_personas.json` (real anxieties, search phrases, triggers, geography)
   - `messaging_matrix.json` (Pain -> Competitor Failure -> Proof -> Screenshot File -> CTA)
   - `compliance_rules.md` (banned claims, platform ad/Play rules, required disclaimers)
4. Save a clean copy of `product_truth.md` to Google Drive `/GrowthEngine/<slug>/01_brand_and_docs/` via `gws-docs`.
