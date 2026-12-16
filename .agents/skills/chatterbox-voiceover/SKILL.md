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
- **Fit within beat `duration_sec`:** Keep each beat's spoken duration slightly under `duration_sec` (roughly 2.2–2.5 words/sec).

## 2. Generate Voiceover Locally (Free, MIT, Apple Silicon MPS)

Run via the workspace `.venv` (Python 3.11 + `chatterbox-tts`):

```bash
.venv/bin/python .agents/skills/chatterbox-voiceover/scripts/generate_voiceover.py \
  --storyboard products/<slug>/03_assets/videos/<asset_id>_storyboard.json \
  --out products/<slug>/03_assets/videos/<asset_id>_voiceover.wav \
  --exaggeration 0.55 \
  --cfg-weight 0.45 \
  --mux-video products/<slug>/03_assets/videos/<asset_id>.mp4
```

### Tuning Knobs
- `--exaggeration` (`0.25`–`0.8`): `0.5`–`0.6` gives warm, empathetic caregiver narration; lower (`0.35`) is calmer/neutral; higher (`0.75+`) is more dramatic.
- `--cfg-weight` (`0.3`–`0.7`): Lower (`0.35`–`0.45`) produces a slightly slower, more natural, less rushed cadence.
- `--audio-prompt path/to/sample.wav`: Optional 5–10s clean reference clip for zero-shot voice cloning.
- `--mux-video`: Replaces the audio track in the MP4 with the `-16 LUFS` normalized Chatterbox voiceover without re-encoding video (`-c:v copy`).
