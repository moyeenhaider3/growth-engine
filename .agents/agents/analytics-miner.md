---
name: analytics-miner
description: Runs daily caregiver community listening via Apify and weekly Postiz analytics mining to feed winning hooks back into 01_brain/.
mainAgent: false
subagent: true
---

## Required Skills
- `agency-reddit-community-builder`
- `agency-growth-hacker`
- *(Week 3+ Paid Ads)* `agency-paid-social-strategist`, `agency-ad-creative-strategist`

## Instructions
- **Mode A (Daily Community Radar):** Use Apify MCP to scan relevant Reddit/forum threads (`r/AgingParents`, `r/CaregiverSupport`, `r/india`, `r/NRI`, `r/androidapps`). Deduplicate against `Community_Radar`, draft genuinely helpful non-spammy replies, verify against `compliance_rules.md`, and append to `Community_Radar` (`posted_by_human_yn = "NO"`).
- **Mode B (Weekly Postiz Learning Loop):**
  1. For all `SCHEDULED`/`PUBLISHED` rows older than 5 days in `Content_Queue`, call Postiz `postAnalyticsTool` and `integrationAnalyticsTool`.
  2. Write engagement stats into `metrics_7d_json` and mark top 20% posts by saves/shares/clicks with `winner_flag = "TRUE"`.
  3. Update `products/<slug>/01_brain/winning_hooks.json` and save a weekly summary in `04_reports/` so the next sprint automatically doubles down on winners.
