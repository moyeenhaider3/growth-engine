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

To generate natural, expressive 9:16 Reel voiceovers locally (MIT license, Apple Silicon MPS):

```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python chatterbox-tts
```

Then run `.agents/skills/chatterbox-voiceover/scripts/generate_voiceover.py` against any `*_storyboard.json` (see [.agents/skills/chatterbox-voiceover/SKILL.md](.agents/skills/chatterbox-voiceover/SKILL.md)).

## 2. Repository Structure

```text
growth-engine/
├── .agents/
│   ├── agents/                 # Specialist agent definitions (orchestrator, ingestor, strategist, creative, compliance, distribution, analytics)
│   ├── rules/                  # Non-negotiable pipeline rules (01-growth-engine-law.md)
│   ├── skills/                 # Marketing, ASO, carousel rendering, Postiz, and pipeline skills
│   └── mcp_config.example.json # Sanitized MCP configuration template
├── products/
│   └── <product_slug>/
│       ├── 00_input/           # Source README.md, links.json, screenshots/
│       ├── 01_brain/           # Generated product_truth.md and persistent product memory
│       ├── 02_strategy/        # Play Store ASO, GEO brief, and 14-day sprint plan
│       ├── 03_assets/          # Scripts, 6-slide PNG carousels, and OpenMontage MP4 videos
│       └── 04_reports/         # Audit and analytics reports
├── tools/
│   ├── OpenMontage/            # Submodule for programmatic video/Reel rendering
│   └── agency-agents/          # Submodule for specialist marketing agent templates
└── skills-lock.json            # Installed skills lockfile
```

## 3. How to Run the Pipeline

### Step 1: Add Product Inputs
Create `products/<product_slug>/00_input/` containing:
- `README.md` — Product truth (features, pricing, positioning, constraints)
- `links.json` — Relevant store, landing, and social links
- `screenshots/` — Real product screenshots used for ingestion, carousels, and Reels

### Step 2: Run `launch-product-pipeline`
Open the workspace in Antigravity and invoke the `launch-product-pipeline` skill (or ask `growth-orchestrator` to run the pipeline for `<product_slug>`).

The pipeline executes in stages:
1. **Preflight** — Verifies `00_input/README.md`, `00_input/screenshots/*`, Google Sheet `GrowthEngine_Master_Ledger`, and Postiz channels (or manual-upload mode).
2. **Stage 1 (`product-ingestor`)** — Reads inputs and screenshots to build `01_brain/`.
3. **Stage 2 (`aso-geo-strategist`)** — Generates `02_strategy/play_store_aso.json`, `geo_landing_brief.md`, and `sprint_14d.json`.
4. **Stage 3 (`creative-producer`)** — Produces scripts, 6-slide PNG carousels, and OpenMontage Reels, backs up media to Google Drive, and logs rows to `Content_Queue`.
5. **Stage 4 (`compliance-auditor`)** — Audits every `PENDING` row against compliance rules and product truth (triggers 1 rewrite cycle if any row fails).
6. **Stage 5 (Human Review & `distribution-ops`)** — Review the generated Review Artifact and mark approved rows `APPROVED` in `GrowthEngine_Master_Ledger` before `distribution-ops` schedules them via Postiz.
