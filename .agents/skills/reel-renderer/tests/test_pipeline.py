#!/usr/bin/env python3
"""Targeted tests for audio_fx.py and render_reel.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

_ROOT = Path(__file__).resolve().parents[4]
_AUDIO_FX_DIR = _ROOT / ".agents" / "skills" / "chatterbox-voiceover" / "scripts"
_RENDER_DIR = _ROOT / ".agents" / "skills" / "reel-renderer" / "scripts"
sys.path.insert(0, str(_AUDIO_FX_DIR))
sys.path.insert(0, str(_RENDER_DIR))

from audio_fx import generate_music_bed, generate_sfx, infer_beat_sfx  # noqa: E402
from render_reel import render_reel  # noqa: E402


class TestVideoPipeline(unittest.TestCase):
    def test_audio_fx_generation_and_inference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for preset in ("ambient_pulse", "warm_minimal", "upbeat_tech"):
                out = tmp_dir / f"{preset}.wav"
                generate_music_bed(preset, 3.0, out)
                self.assertTrue(out.exists() and out.stat().st_size > 1000)

            for cue in ("whoosh", "riser", "pop", "chime", "tension_hit"):
                out = tmp_dir / f"{cue}.wav"
                generate_sfx(cue, out)
                self.assertTrue(out.exists() and out.stat().st_size > 500)

        hook = {"on_screen_text": "78 spam calls?", "voiceover": "Stop broker spam", "screenshot_path": "a.png"}
        self.assertEqual(infer_beat_sfx(hook, 0, 3, None)["cue"], "tension_hit")
        mid = {"on_screen_text": "Next screen", "voiceover": "See it live", "screenshot_path": "b.png"}
        self.assertEqual(infer_beat_sfx(mid, 1, 3, "a.png")["cue"], "whoosh")
        cta = {"on_screen_text": "Try free", "voiceover": "Start today", "screenshot_path": "c.png"}
        self.assertEqual(infer_beat_sfx(cta, 2, 3, "b.png")["cue"], "chime")

    def test_render_reel_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            shot1 = tmp_dir / "shot1.png"
            shot2 = tmp_dir / "shot2.png"
            Image.new("RGB", (600, 1000), (30, 40, 50)).save(shot1)
            Image.new("RGB", (800, 600), (50, 30, 40)).save(shot2)

            # Create two short synthetic speech-like WAVs (1.5s each)
            wav1 = tmp_dir / "beat_01.wav"
            wav2 = tmp_dir / "beat_02.wav"
            generate_sfx("riser", wav1, duration_sec=1.5)
            generate_sfx("chime", wav2, duration_sec=1.5)

            timing = {
                "asset_id": "test_reel",
                "timing_mode": "auto_tighten",
                "beats": [
                    {"beat_index": 1, "spoken_sec": 1.5, "duration_sec": 1.75, "wav_path": str(wav1)},
                    {"beat_index": 2, "spoken_sec": 1.5, "duration_sec": 1.95, "wav_path": str(wav2)},
                ],
            }
            timing_path = tmp_dir / "timing.json"
            timing_path.write_text(json.dumps(timing), encoding="utf-8")

            storyboard = {
                "asset_id": "test_reel",
                "aspect_ratio": "9:16",
                "timing_mode": "auto_tighten",
                "brand": {"name": "TestApp", "badge": "TESTAPP", "url": "test.app", "tagline": "Demo"},
                "audio": {"music_preset": "ambient_pulse", "ducking": True},
                "beats": [
                    {
                        "beat_index": 1,
                        "screenshot_path": str(shot1),
                        "on_screen_text": "Problem headline",
                        "voiceover": "First beat line.",
                    },
                    {
                        "beat_index": 2,
                        "screenshot_path": str(shot2),
                        "on_screen_text": "Solution headline",
                        "voiceover": "Second beat line.",
                    },
                ],
            }
            sb_path = tmp_dir / "storyboard.json"
            sb_path.write_text(json.dumps(storyboard), encoding="utf-8")

            out_mp4 = tmp_dir / "out.mp4"
            res = render_reel(sb_path, out_mp4, timing_json_path=timing_path)
            self.assertTrue(out_mp4.exists())
            self.assertLess(res["total_duration_sec"], 4.5)

            probe = json.loads(
                subprocess.check_output(
                    ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", str(out_mp4)],
                    text=True,
                )
            )
            codecs = {s["codec_type"]: s for s in probe["streams"]}
            self.assertIn("video", codecs)
            self.assertIn("audio", codecs)
            self.assertEqual(codecs["video"]["width"], 1080)
            self.assertEqual(codecs["video"]["height"], 1920)


if __name__ == "__main__":
    unittest.main()
