# Growth Engine Non-Negotiable Laws

1. **Zero Hallucination:** Every product feature, price, and promise MUST trace strictly to `products/<slug>/00_input/README.md` or `01_brain/product_truth.md`.
2. **Store Before Publish:** Every generated asset MUST be saved in `products/<slug>/03_assets/`, backed up to Google Drive `/GrowthEngine/<slug>/`, and logged in `GrowthEngine_Master_Ledger`.
3. **Strict Postiz Gate:** NEVER call Postiz `integrationSchedulePostTool` unless the Google Sheet row has `compliance_status == "PASS"`, `approval_status == "APPROVED"` (human-set), and `postiz_post_id == ""`.
4. **Always Check Channel Schema:** Before scheduling any Postiz post, ALWAYS call `integrationSchema` for that channel so platform-specific fields (Reels, Shorts, Carousel, LinkedIn Page) never fail validation.
5. **No Spam / Anti-Ban Rule:** NEVER auto-post replies to Reddit, Facebook Groups, or WhatsApp. Put drafted helpful replies into `Community_Radar` for 1-click human posting.
6. **Health & Medical Safety (MemoCare):** NEVER make clinical, diagnostic, or dosage-management claims. Respect zero-PHI analytics and always state clearly that patients never pay and MemoCare is 100% ad-free.
7. **Human Voice:** Ban generic AI clichés ("revolutionize", "game-changer", "seamless", "unlock"). Write calm, empathetic, concrete copy.
