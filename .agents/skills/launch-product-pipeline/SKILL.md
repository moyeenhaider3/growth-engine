---
name: launch-product-pipeline
description: Master end-to-end growth pipeline for any product given README.md and screenshots/.
---

When invoked for `<product_slug>`:
1. **Preflight:** Verify `products/<slug>/00_input/README.md`, `00_input/screenshots/*`, Google Sheet `GrowthEngine_Master_Ledger`, and Postiz `integrationList` (if Postiz is enabled; otherwise run in manual-upload mode).
2. **Stage 1:** Invoke `product-ingestor` -> confirm `01_brain/` files exist.
3. **Stage 2:** Invoke `aso-geo-strategist` -> confirm `02_strategy/play_store_aso.json`, `geo_landing_brief.md`, and `sprint_14d.json` exist.
4. **Stage 3:** Invoke `creative-producer` -> generate scripts, PNG carousels, and OpenMontage Reels -> upload to Drive -> append rows to `Content_Queue`.
5. **Stage 4:** Invoke `compliance-auditor` -> if any row is `FAIL`, trigger 1 rewrite cycle in `creative-producer` and re-audit.
6. **Stage 5 (Review Handoff):** Output an Antigravity Review Artifact with links to `GrowthEngine_Master_Ledger`, Drive assets folder, and Play Store ASO copy, instructing the user to mark approved rows `APPROVED`.
