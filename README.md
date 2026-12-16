# Growth Engine

End-to-end automated growth pipeline for turning a product's `README.md` and screenshots into structured product memory, ASO/GEO strategy, social carousels, short-form Reels, compliance-audited content queues, and scheduled multi-channel distribution.

## 1. Clone & Setup

Clone the repository **with submodules** (`tools/OpenMontage` and `tools/agency-agents`):

```bash
git clone --recursive git@github.com-moyeen3:moyeenhaider3/growth-engine.git
cd growth-engine
```

If you already cloned without `--recursive`, initialize submodules with:

```bash
git submodule update --init --recursive
```

### Configure MCP Credentials

`.agents/mcp_config.json` is gitignored so API tokens and OAuth secrets are never committed. Copy the example template and fill in your credentials:

```bash
cp .agents/mcp_config.example.json .agents/mcp_config.json
```

Update `.agents/mcp_config.json` with:
- Google Workspace OAuth `clientId` and `clientSecret` for `gws-drive`, `gws-sheets`, and `gws-docs`
- `APIFY_TOKEN` for `@apify/actors-mcp-server`

### Optional: Local Human-Toned Reel Voiceovers (Chatterbox TTS)

To generate natural, expressive 9:16 Reel voiceovers locally (English, MIT license, Apple Silicon MPS):

```bash
brew install ffmpeg   # required for -16 LUFS normalization and MP4 muxing
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python chatterbox-tts
```

Then run `.agents/skills/chatterbox-voiceover/scripts/generate_voiceover.py` against any `*_storyboard.json` (see [.agents/skills/chatterbox-voiceover/SKILL.md](.agents/skills/chatterbox-voiceover/SKILL.md)):

```bash
.venv/bin/python .agents/skills/chatterbox-voiceover/scripts/generate_voiceover.py \
  --storyboard products/<slug>/03_assets/videos/<asset_id>_storyboard.json \
  --out products/<slug>/03_assets/videos/<asset_id>_voiceover.wav \
  --exaggeration 0.55 \
  --cfg-weight 0.45 \
  --mux-video products/<slug>/03_assets/videos/<asset_id>.mp4 \
  --mux-out products/<slug>/03_assets/videos/<asset_id>_chatterbox_test.mp4
```

- **First run:** Downloads ~3.2 GB of English `ChatterboxTTS` weights (`ResembleAI/chatterbox`) into `~/.cache/huggingface/hub/`, which are reused on all subsequent runs.
- **Compatibility:** `generate_voiceover.py` automatically falls back to `perth.DummyWatermarker` if `pkg_resources` is absent in the Python 3.11 `.venv`.

## 2. Repository Structure

```text
growth-engine/
├── .agents/
│   ├── agents/
│   │   ├── growth-orchestrator.md     # L0 coordinator (organic default + opt-in extensions)
│   │   ├── product-ingestor.md        # Stage 1: README, links, screenshots -> 01_brain/
│   │   ├── aso-geo-strategist.md      # Stage 2: Play Store ASO, GEO brief, 14-day sprint
│   │   ├── creative-producer.md       # Stage 3: Copy, 6-slide PNG carousels, Chatterbox Reels
│   │   ├── compliance-auditor.md      # Stage 4: Audits Content_Queue, LongForm_SEO_ASO, Paid_Ads_Queue
│   │   ├── distribution-ops.md        # Stage 5: Uploads & schedules approved organic rows via Postiz
│   │   ├── analytics-miner.md         # Community radar + Postiz winning hooks feedback loop
│   │   ├── paid-ads-strategist.md     # Opt-in: Meta Ads & Google Ads plans + creative assets
│   │   └── marketing-growth-hacker.md # On-demand: AARRR funnel modeling, ICE backlog, Experiment Cards
│   ├── rules/                         # Non-negotiable pipeline rules (01-growth-engine-law.md)
│   ├── skills/
│   │   ├── launch-product-pipeline/   # Core organic pipeline (Stages 1–5)
│   │   ├── paid-marketing/            # Opt-in Meta & Google Ads extension workflow
│   │   ├── agency-growth-hacker/      # Workspace Growth Hacker skill (overrides global skill)
│   │   ├── chatterbox-voiceover/      # Local MIT-licensed human-toned Reel TTS
│   │   └── ...                        # Marketing, ASO, carousel rendering, Postiz, ads skills
│   └── mcp_config.example.json        # Sanitized MCP configuration template
├── products/
│   └── <product_slug>/
│       ├── 00_input/                  # Source README.md, links.json, screenshots/
│       ├── 01_brain/                  # Generated product_truth.md and persistent product memory
│       ├── 02_strategy/               # Play Store ASO, GEO brief, sprint_14d.json, paid_ads_plan.md
│       ├── 03_assets/                 # Scripts, 6-slide PNG carousels, and OpenMontage + Chatterbox MP4s
│       └── 04_reports/                # Audit and analytics reports
├── tools/
│   ├── OpenMontage/                   # Submodule for programmatic video/Reel rendering
│   └── agency-agents/                 # Submodule for specialist marketing agent templates
└── skills-lock.json                   # Installed skills lockfile
```

## 3. How to Run the Pipeline

### Step 1: Add Product Inputs
Create `products/<product_slug>/00_input/` containing:
- `README.md` — Product truth (features, pricing, positioning, constraints)
- `links.json` — Relevant store, landing, and social links
- `screenshots/` — Real product screenshots used for ingestion, carousels, and Reels

### Step 2: Run the Core Organic Pipeline (`launch-product-pipeline`)
Open the workspace in Antigravity and invoke `launch-product-pipeline` (or ask `growth-orchestrator` to run the pipeline for `<product_slug>`):

1. **Preflight** — Verifies `00_input/README.md`, `00_input/screenshots/*`, Google Sheet `GrowthEngine_Master_Ledger`, and Postiz channels (or manual-upload mode).
2. **Stage 1 (`product-ingestor`)** — Reads inputs and screenshots to build `01_brain/`.
3. **Stage 2 (`aso-geo-strategist`)** — Generates `02_strategy/play_store_aso.json`, `geo_landing_brief.md`, and `sprint_14d.json`.
4. **Stage 3 (`creative-producer`)** — Produces scripts, 6-slide PNG carousels, and OpenMontage Reels with natural local **Chatterbox TTS** narration (`.agents/skills/chatterbox-voiceover/`), backs up media to Google Drive, and logs rows to `Content_Queue`.
5. **Stage 4 (`compliance-auditor`)** — Audits every `PENDING` row against compliance rules and product truth (triggers 1 rewrite cycle if any row fails).
6. **Stage 5 (Human Review & `distribution-ops`)** — Review the generated Review Artifact and mark approved rows `APPROVED` in `GrowthEngine_Master_Ledger` before `distribution-ops` schedules them via Postiz.

> **Note:** Paid ads are **never** triggered during normal organic runs.

### Step 3 (Optional, On-Demand): Start Paid Marketing (Meta & Google Ads)
When you are ready to run paid ads, explicitly ask:
> *"Let's do some paid marketing for `<product_slug>`"* (or *"Start Meta and Google Ads for `<product_slug>`"*).

This activates the opt-in `paid-marketing` extension (`paid-ads-strategist` -> optional `creative-producer` -> `compliance-auditor`):
1. Reads `01_brain/` and any proven organic hooks in `01_brain/winning_hooks.json`, plus existing `03_assets/` Reels/carousels.
2. Asks only for missing paid inputs (budget, target CPA/CPI, geos, Pixel/CAPI/GA4 tracking status).
3. Generates `02_strategy/paid_ads_plan.md` (Meta + Google App/Search campaign structure, tracking checklist, kill/scale rules) and `02_strategy/paid_ads_creatives.json` (Meta copy + Google RSA/App assets).
4. Logs creative sets to `Paid_Ads_Queue` in `GrowthEngine_Master_Ledger` for `compliance-auditor` and human approval (`distribution-ops` never touches `Paid_Ads_Queue`).

### Step 4 (Optional, On-Demand): Growth Experimentation (`marketing-growth-hacker`)
Ask `marketing-growth-hacker` to model your AARRR funnel, find the constraint stage, build an ICE-scored experiment backlog, or generate pre-registered Experiment Cards (`02_strategy/growth_experiments.md`). The `agency-growth-hacker` skill is tracked directly in `.agents/skills/agency-growth-hacker/` inside this repository (independent of the `tools/agency-agents` submodule).
