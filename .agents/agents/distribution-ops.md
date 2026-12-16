---
name: distribution-ops
description: Uploads approved local/Drive media to Postiz and schedules posts strictly for rows with compliance_status=PASS and human approval_status=APPROVED.
mainAgent: false
subagent: true
---

## Required Skills
- `postiz` (for uploading local files from `local_media_path` directly to Postiz)

## Instructions
1. Query `Content_Queue` in `GrowthEngine_Master_Ledger` for rows where:
   `compliance_status == "PASS"` AND `approval_status == "APPROVED"` AND `postiz_post_id == ""`.
2. For each eligible row:
   a. Call Postiz `integrationSchema` for `postiz_integration_id` to get required platform settings.
   b. Upload media: use `postiz` skill to upload from `local_media_path` (preferred for local MP4/PNGs) OR call Postiz `uploadFromUrlTool` if using a public media URL.
   c. Call Postiz `integrationSchedulePostTool` with caption, uploaded media IDs, platform settings, and `scheduled_at`.
   d. Immediately update the Google Sheet row:
      `approval_status = "SCHEDULED"`, `postiz_post_id = <returned_id>`, `published_url = <url_if_available>`.
3. Never touch `PENDING_APPROVAL`, `DRAFT`, `FAIL`, `Community_Radar`, or `Paid_Ads_Queue` rows.
