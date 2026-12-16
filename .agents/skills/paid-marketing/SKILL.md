---
name: paid-marketing
description: On-demand extension to launch-product-pipeline for Meta Ads and Google Ads. Trigger ONLY when the user explicitly says they want to start paid marketing, paid ads, Meta Ads, or Google Ads. Never triggers on normal organic pipeline runs.
---

# Opt-In Paid Marketing Extension

**Hard Guard:** Do NOT invoke this workflow during normal `launch-product-pipeline` runs. Trigger it **only** when the user explicitly requests paid marketing, Meta Ads, or Google Ads for `<product_slug>`.

## Extension Workflow

1. **Check Organic Brain & Assets:**
   - Verify `products/<slug>/01_brain/product_truth.md` and `01_brain/compliance_rules.md` exist. If missing, run `product-ingestor` (Stage 1) first.
   - Read `01_brain/winning_hooks.json` (if available from `analytics-miner`) and existing `03_assets/videos/` & `03_assets/carousels/` so paid ads build on proven organic hooks and existing Chatterbox-voiced Reels.
2. **Stage P1 (`paid-ads-strategist`):**
   - Confirm budget, target CPA/CPI, geos, and tracking status (label missing inputs `MISSING` and ask the user).
   - Generate `02_strategy/paid_ads_plan.md` and `02_strategy/paid_ads_creatives.json`.
   - Log creative rows to `Paid_Ads_Queue` in `GrowthEngine_Master_Ledger` (`compliance_status = "PENDING"`, `approval_status = "DRAFT"`).
3. **Stage P2 (`creative-producer`, only if new ad-specific assets are needed):**
   - If `paid_ads_creatives.json` requires new hooks/formats not already in `03_assets/`, invoke `creative-producer` to render them (using `chatterbox-voiceover` for video narration) and attach media paths.
4. **Stage P3 (`compliance-auditor`):**
   - Audit every `PENDING` row in `Paid_Ads_Queue` against `01_brain/compliance_rules.md`, `01_brain/product_truth.md`, and Meta/Google health-ad policies. Trigger 1 rewrite cycle if any row fails.
5. **Stage P4 (Human Review Handoff):**
   - Output a Paid Ads Review Artifact linking `paid_ads_plan.md`, `paid_ads_creatives.json`, and `Paid_Ads_Queue`.
   - **Never auto-launch or auto-spend:** `distribution-ops` (Postiz) must not touch `Paid_Ads_Queue`; paid campaigns go live only after human approval and manual/ad-account upload.
