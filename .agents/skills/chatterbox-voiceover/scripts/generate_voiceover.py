#!/usr/bin/env python3
"""Generate natural, expressive Reel voiceovers locally using Resemble AI's Chatterbox TTS.

Supports Apple Silicon MPS acceleration, optional zero-shot voice cloning via
--audio-prompt, expressiveness control via --exaggeration / --cfg-weight,
per-beat timing alignment for *_storyboard.json files, ffmpeg loudness
normalization (-16 LUFS), and optional muxing into an existing MP4 Reel.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import perth
import torch
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS


def select_device(requested: str) -> str:
    """Pick the fastest available torch device unless explicitly overridden."""
    if requested != "auto":
        return requested
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def run_ffmpeg(args: list[str]) -> None:
    """Run ffmpeg and raise a clear error if it fails."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found in PATH")
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def probe_duration(path: Path) -> float:
    """Return media duration in seconds using ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def normalize_and_pad_beat(
    raw_wav: Path,
    out_wav: Path,
    target_sec: float | None,
    sample_rate: int,
) -> float:
    """Normalize beat audio to -16 LUFS and pad trailing silence to match target_sec."""
    dur = probe_duration(raw_wav)
    filters = ["loudnorm=I=-16:TP=-1.5:LRA=11"]
    if target_sec and dur < target_sec:
        pad_sec = target_sec - dur
        filters.append(f"apad=pad_dur={pad_sec:.3f}")
    run_ffmpeg(
        [
            "-i",
            str(raw_wav),
            "-af",
            ",".join(filters),
            "-ar",
            str(sample_rate),
            "-ac",
            "1",
            str(out_wav),
        ]
    )
    return dur


def generate_from_storyboard(
    model: ChatterboxTTS,
    storyboard_path: Path,
    out_wav: Path,
    exaggeration: float,
    cfg_weight: float,
    audio_prompt: str | None,
    align_beats: bool,
) -> None:
    """Synthesize each storyboard beat and concatenate into a single normalized WAV."""
    data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    beats = data.get("beats", [])
    if not beats:
        raise ValueError(f"No beats found in {storyboard_path}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        beat_wavs: list[Path] = []
        concat_list = tmp_dir / "concat.txt"

        for beat in beats:
            idx = beat.get("beat_index", len(beat_wavs) + 1)
            text = (beat.get("voiceover") or "").strip()
            if not text:
                continue
            target_sec = float(beat["duration_sec"]) if align_beats and "duration_sec" in beat else None

            wav_tensor = model.generate(
                text,
                audio_prompt_path=audio_prompt,
                exaggeration=exaggeration,
                cfg_weight=cfg_weight,
            )
            raw_path = tmp_dir / f"beat_{idx:02d}_raw.wav"
            norm_path = tmp_dir / f"beat_{idx:02d}.wav"
            ta.save(str(raw_path), wav_tensor.cpu(), model.sr)

            spoken_dur = normalize_and_pad_beat(raw_path, norm_path, target_sec, model.sr)
            if target_sec and spoken_dur > target_sec:
                print(
                    f"[warn] Beat {idx}: spoken {spoken_dur:.2f}s > target {target_sec:.2f}s "
                    "(consider shortening text)"
                )
            else:
                print(f"[ok] Beat {idx}: spoken {spoken_dur:.2f}s" + (f" / target {target_sec:.2f}s" if target_sec else ""))
            beat_wavs.append(norm_path)

        concat_list.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in beat_wavs),
            encoding="utf-8",
        )
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(out_wav)])


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate natural Reel voiceover with Chatterbox TTS")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--storyboard", type=Path, help="Path to *_storyboard.json")
    group.add_argument("--text", type=str, help="Raw text to synthesize")
    parser.add_argument("--out", type=Path, required=True, help="Output WAV path")
    parser.add_argument("--mux-video", type=Path, help="Optional MP4 path to replace audio track in-place or to --mux-out")
    parser.add_argument("--mux-out", type=Path, help="Output MP4 path when --mux-video is set (defaults to overwriting --mux-video)")
    parser.add_argument("--audio-prompt", type=str, default=None, help="Optional 5-10s reference WAV for voice cloning")
    parser.add_argument("--exaggeration", type=float, default=0.55, help="Emotion/expressiveness (0.25=calm, 0.55=warm, 0.8+=dramatic)")
    parser.add_argument("--cfg-weight", type=float, default=0.5, help="Pacing/adherence weight (lower=slower/more natural, e.g. 0.35-0.5)")
    parser.add_argument("--device", type=str, default="auto", choices=["auto", "mps", "cuda", "cpu"])
    parser.add_argument("--no-align-beats", action="store_true", help="Do not pad beats to storyboard duration_sec")
    args = parser.parse_args()

    device = select_device(args.device)
    if getattr(perth, "PerthImplicitWatermarker", None) is None:
        perth.PerthImplicitWatermarker = perth.DummyWatermarker
    print(f"Loading ChatterboxTTS on device={device}...")
    model = ChatterboxTTS.from_pretrained(device=device)

    if args.storyboard:
        generate_from_storyboard(
            model=model,
            storyboard_path=args.storyboard,
            out_wav=args.out,
            exaggeration=args.exaggeration,
            cfg_weight=args.cfg_weight,
            audio_prompt=args.audio_prompt,
            align_beats=not args.no_align_beats,
        )
    else:
        wav_tensor = model.generate(
            args.text,
            audio_prompt_path=args.audio_prompt,
            exaggeration=args.exaggeration,
            cfg_weight=args.cfg_weight,
        )
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            raw_path = Path(tmp) / "raw.wav"
            ta.save(str(raw_path), wav_tensor.cpu(), model.sr)
            normalize_and_pad_beat(raw_path, args.out, None, model.sr)

    print(f"Saved voiceover: {args.out}")

    if args.mux_video:
        target_mp4 = args.mux_out or args.mux_video
        with tempfile.TemporaryDirectory() as tmp:
            muxed = Path(tmp) / "muxed.mp4"
            run_ffmpeg(
                [
                    "-i",
                    str(args.mux_video),
                    "-i",
                    str(args.out),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-shortest",
                    str(muxed),
                ]
            )
            shutil.move(str(muxed), str(target_mp4))
        print(f"Muxed voiceover into: {target_mp4}")


if __name__ == "__main__":
    main()
