---
name: chatterbox-voiceover
description: Generate natural, human-toned 9:16 Reel voiceovers locally using Resemble AI Chatterbox TTS (MIT, Apple Silicon MPS) with spoken-cadence chunking, optional voice cloning, and -16 LUFS loudness normalization.
---

# Chatterbox Voiceover Skill

Use this skill whenever generating or refreshing Reel/Shorts narration so audio sounds warm, conversational, and human rather than robotic.

## 1. Spoken-Cadence Script Rules (Write for the Ear)
Before generating audio, rewrite long `voiceover` lines in `*_storyboard.json` using these rules:
- **6–10 words per sentence/clause:** Split long 15–20 word sentences into short phrases with `.` or `...` so the model naturally breathes and resets pitch.
- **Always use contractions:** Prefer `"it's"`, `"they'll"`, `"what's"`, `"don't"` over `"it is"`, `"what is"`, `"do not"`.
- **Use punctuation as breath marks:** Use `,`, `—`, and `...` for natural micro-pauses.
- **Fit within beat `duration_sec` (or use `auto_tighten`):** Use `--timing-mode auto_tighten` (default) so each beat automatically tightens to its spoken duration + a brief `0.25s–0.45s` breath, eliminating dead air.

## 2. Generate Voiceover Locally (Free, MIT, Apple Silicon MPS)

Run via the workspace `.venv` (Python 3.11 + `chatterbox-tts`):

```bash
.venv/bin/python .agents/skills/chatterbox-voiceover/scripts/generate_voiceover.py \
  --storyboard products/<slug>/03_assets/videos/<asset_id>_storyboard.json \
  --out products/<slug>/03_assets/videos/<asset_id>_voiceover.wav \
  --timing-mode auto_tighten \
  --update-storyboard \
  --exaggeration 0.55 \
  --cfg-weight 0.45
```

Then render the final Reel with smooth transitions, Ken Burns motion, ducked music, and SFX using `reel-renderer`:

```bash
.venv/bin/python .agents/skills/reel-renderer/scripts/render_reel.py \
  --storyboard products/<slug>/03_assets/videos/<asset_id>_storyboard.json \
  --timing-json products/<slug>/03_assets/videos/<asset_id>_voiceover_timing.json \
  --out products/<slug>/03_assets/videos/<asset_id>.mp4
```

### Tuning Knobs
- `--timing-mode`: `auto_tighten` (default, eliminates dead air and writes `*_timing.json`) or `fixed` (pads to `duration_sec`).
- `--update-storyboard`: Writes tightened `duration_sec`, `actual_voiceover_sec`, and `total_duration_sec` back into `*_storyboard.json`.
- `--exaggeration` (`0.25`–`0.8`): `0.5`–`0.6` gives warm, empathetic caregiver narration; lower (`0.35`) is calmer/neutral; higher (`0.75+`) is more dramatic.
- `--cfg-weight` (`0.3`–`0.7`): Lower (`0.35`–`0.45`) produces a slightly slower, more natural, less rushed cadence.
- `--audio-prompt path/to/sample.wav`: Optional 5–10s clean reference clip for zero-shot voice cloning.
- `--mux-video`: Optional — replaces the audio track in an existing MP4 with the `-16 LUFS` normalized Chatterbox voiceover without re-encoding video (`-c:v copy`).
