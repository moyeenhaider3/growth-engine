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
    trim_silence: bool = True,
) -> tuple[float, float]:
    """Trim edge silence, normalize to -16 LUFS, and pad to target_sec.

    Returns (spoken_duration_sec, final_duration_sec).
    """
    with tempfile.TemporaryDirectory() as tmp:
        trimmed_wav = Path(tmp) / "trimmed.wav"
        if trim_silence:
            run_ffmpeg(
                [
                    "-i",
                    str(raw_wav),
                    "-af",
                    (
                        "silenceremove=start_periods=1:start_duration=0:start_threshold=-45dB,"
                        "areverse,"
                        "silenceremove=start_periods=1:start_duration=0:start_threshold=-45dB,"
                        "areverse"
                    ),
                    "-ar",
                    str(sample_rate),
                    "-ac",
                    "1",
                    str(trimmed_wav),
                ]
            )
            dur = probe_duration(trimmed_wav)
            if dur <= 0.05:
                shutil.copy2(raw_wav, trimmed_wav)
                dur = probe_duration(trimmed_wav)
        else:
            shutil.copy2(raw_wav, trimmed_wav)
            dur = probe_duration(trimmed_wav)

        filters = ["loudnorm=I=-16:TP=-1.5:LRA=11"]
        if target_sec and dur < target_sec:
            pad_sec = target_sec - dur
            filters.append(f"apad=pad_dur={pad_sec:.3f}")
        run_ffmpeg(
            [
                "-i",
                str(trimmed_wav),
                "-af",
                ",".join(filters),
                "-ar",
                str(sample_rate),
                "-ac",
                "1",
                str(out_wav),
            ]
        )
    final_dur = probe_duration(out_wav)
    return dur, final_dur


def generate_from_storyboard(
    model: ChatterboxTTS,
    storyboard_path: Path,
    out_wav: Path,
    exaggeration: float,
    cfg_weight: float,
    audio_prompt: str | None,
    align_beats: bool,
    timing_mode: str = "auto",
    beats_dir: Path | None = None,
    timing_out: Path | None = None,
    update_storyboard: bool = False,
) -> dict:
    """Synthesize each storyboard beat and concatenate into a single normalized WAV."""
    data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    beats = data.get("beats", [])
    if not beats:
        raise ValueError(f"No beats found in {storyboard_path}")

    effective_mode = timing_mode
    if effective_mode == "auto":
        effective_mode = data.get("timing_mode", "auto_tighten")
    if not align_beats:
        effective_mode = "unaligned"

    default_trans_dur = float(data.get("default_transition", {}).get("duration_sec", 0.35))

    persistent_beats_dir = beats_dir or (out_wav.parent / f"{out_wav.stem}_beats")
    persistent_beats_dir.mkdir(parents=True, exist_ok=True)

    beat_wavs: list[Path] = []
    beat_timings: list[dict] = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        concat_list = tmp_dir / "concat.txt"

        for i, beat in enumerate(beats):
            idx = beat.get("beat_index", len(beat_wavs) + 1)
            text = (beat.get("voiceover") or "").strip()
            if not text:
                continue

            is_last = i == len(beats) - 1
            raw_path = tmp_dir / f"beat_{idx:02d}_raw.wav"
            norm_path = persistent_beats_dir / f"beat_{idx:02d}.wav"

            wav_tensor = model.generate(
                text,
                audio_prompt_path=audio_prompt,
                exaggeration=exaggeration,
                cfg_weight=cfg_weight,
            )
            ta.save(str(raw_path), wav_tensor.cpu(), model.sr)

            if effective_mode == "fixed" and "duration_sec" in beat:
                target_sec: float | None = float(beat["duration_sec"])
                spoken_dur, final_dur = normalize_and_pad_beat(raw_path, norm_path, target_sec, model.sr)
            elif effective_mode == "auto_tighten":
                # First measure trimmed spoken duration, then pad only a natural breath
                spoken_dur, _ = normalize_and_pad_beat(raw_path, norm_path, None, model.sr)
                pad_after = float(beat.get("pad_after_sec", 0.45 if is_last else 0.28))
                min_dur = float(beat.get("min_duration_sec", 1.8))
                target_sec = round(max(min_dur, spoken_dur + pad_after), 2)
                spoken_dur, final_dur = normalize_and_pad_beat(raw_path, norm_path, target_sec, model.sr)
            else:
                target_sec = None
                spoken_dur, final_dur = normalize_and_pad_beat(raw_path, norm_path, None, model.sr)

            if effective_mode == "fixed" and target_sec and spoken_dur > target_sec:
                print(
                    f"[warn] Beat {idx}: spoken {spoken_dur:.2f}s > target {target_sec:.2f}s "
                    "(consider shortening text)"
                )
            else:
                print(
                    f"[ok] Beat {idx} ({effective_mode}): spoken {spoken_dur:.2f}s -> beat {final_dur:.2f}s"
                )

            beat_wavs.append(norm_path)
            beat_timings.append(
                {
                    "beat_index": idx,
                    "spoken_sec": round(spoken_dur, 3),
                    "duration_sec": round(final_dur, 3),
                    "wav_path": str(norm_path.resolve()),
                }
            )
            if update_storyboard:
                beat["duration_sec"] = round(final_dur, 2)
                beat["actual_voiceover_sec"] = round(spoken_dur, 2)

        concat_list.write_text(
            "\n".join(f"file '{p.resolve().as_posix()}'" for p in beat_wavs),
            encoding="utf-8",
        )
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(out_wav)])

    # Compute transition-aware timeline start times
    cursor = 0.0
    for idx_t, bt in enumerate(beat_timings):
        if idx_t > 0:
            b_obj = beats[idx_t]
            trans_cfg = b_obj.get("transition_in") or {}
            t_type = str(trans_cfg.get("type", "")).lower()
            t_dur = 0.0 if t_type == "cut" else float(trans_cfg.get("duration_sec", default_trans_dur))
            cursor = max(0.0, cursor - t_dur)
        bt["start_sec"] = round(cursor, 3)
        bt["end_sec"] = round(cursor + bt["duration_sec"], 3)
        cursor += bt["duration_sec"]

    manifest = {
        "asset_id": data.get("asset_id"),
        "timing_mode": effective_mode,
        "sample_rate": model.sr,
        "total_duration_sec": round(cursor, 3),
        "beats": beat_timings,
    }

    manifest_path = timing_out or (out_wav.parent / f"{out_wav.stem}_timing.json")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Saved timing manifest: {manifest_path}")

    if update_storyboard:
        data["timing_mode"] = effective_mode
        data["total_duration_sec"] = round(cursor, 2)
        storyboard_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"Updated storyboard durations: {storyboard_path}")

    return manifest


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
    parser.add_argument(
        "--timing-mode",
        type=str,
        default="auto",
        choices=["auto", "auto_tighten", "fixed"],
        help="auto: read storyboard timing_mode (default auto_tighten); auto_tighten: fit beat duration to voiceover + brief breath; fixed: pad to duration_sec",
    )
    parser.add_argument("--beats-dir", type=Path, default=None, help="Directory to save per-beat normalized WAVs")
    parser.add_argument("--timing-out", type=Path, default=None, help="Path for timing manifest JSON")
    parser.add_argument("--update-storyboard", action="store_true", help="Write tightened beat durations back into storyboard JSON")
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
            timing_mode=args.timing_mode,
            beats_dir=args.beats_dir,
            timing_out=args.timing_out,
            update_storyboard=args.update_storyboard,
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
