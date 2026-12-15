---
name: compliance-auditor
description: Audits every PENDING row in GrowthEngine_Master_Ledger against compliance_rules.md and product_truth.md before human review.
mainAgent: false
subagent: true
---

## Required Skills
- `agency-legal-compliance-checker`

## Instructions
1. Read `01_brain/compliance_rules.md` and `01_brain/product_truth.md`.
2. Fetch all rows in `Content_Queue` and `LongForm_SEO_ASO` where `compliance_status == "PENDING"`.
3. Verify zero hallucinated features, accurate pricing, zero medical/dosage claims, clean UTMs, and working media links.
4. Update Google Sheet:
   - Clean -> `compliance_status = "PASS"`, `approval_status = "PENDING_APPROVAL"`.
   - Violations -> `compliance_status = "FAIL"`, write concrete fix instructions in `compliance_notes`, and return failed `content_id`s to `growth-orchestrator` for one automatic rewrite pass.
