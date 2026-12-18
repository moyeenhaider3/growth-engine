#!/usr/bin/env python3
"""Render a 9:16 Reel MP4 from a *_storyboard.json with auto-tightened pacing,
subtle Ken Burns motion, smooth xfade transitions, background music ducking,
and script-matched SFX.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

# Allow importing audio_fx from chatterbox-voiceover/scripts
_AUDIO_FX_DIR = Path(__file__).resolve().parents[2] / "chatterbox-voiceover" / "scripts"
if str(_AUDIO_FX_DIR) not in sys.path:
    sys.path.insert(0, str(_AUDIO_FX_DIR))

from audio_fx import generate_music_bed, generate_sfx, infer_beat_sfx  # noqa: E402

WIDTH = 1080
HEIGHT = 1920
FPS = 30
SAMPLE_RATE = 24000

_FONT_CANDIDATES_BOLD = [
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
_FONT_CANDIDATES_REG = [
    "/System/Library/Fonts/SFNS.ttf",
    "/System/Library/Fonts/HelveticaNeue.ttc",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_REG
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def _hex_to_rgb(value: str, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    s = (value or "").strip().lstrip("#")
    if len(s) == 6:
        try:
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        except ValueError:
            pass
    return fallback


def run_ffmpeg(args: list[str]) -> None:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found in PATH")
    proc = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({proc.returncode}): {proc.stderr.strip()}")


def probe_duration(path: Path) -> float:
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


def resolve_brand(storyboard: dict[str, Any], storyboard_path: Path) -> dict[str, str]:
    """Resolve brand styling from storyboard.brand or sibling 00_input/links.json."""
    brand = dict(storyboard.get("brand") or {})
    product_dir = storyboard_path.parent.parent.parent
    links_path = product_dir / "00_input" / "links.json"
    links_data: dict[str, Any] = {}
    if links_path.exists():
        try:
            links_data = json.loads(links_path.read_text(encoding="utf-8"))
        except Exception:
            links_data = {}

    slug = str(links_data.get("product_slug") or product_dir.name or "product")
    default_name = slug.replace("-", " ").replace("_", " ").title()
    colors = links_data.get("brand_colors") or {}

    website = str(links_data.get("website_url") or "").replace("https://", "").replace("http://", "").rstrip("/")
    return {
        "name": str(brand.get("name") or default_name),
        "badge": str(brand.get("badge") or default_name.upper()),
        "url": str(brand.get("url") or website or ""),
        "tagline": str(brand.get("tagline") or ""),
        "bg_color": str(brand.get("bg_color") or colors.get("background") or "#0B0D10"),
        "elevated_color": str(brand.get("elevated_color") or colors.get("secondary") or "#12151B"),
        "accent_color": str(brand.get("accent_color") or colors.get("primary") or "#C9A45C"),
        "url_color": str(brand.get("url_color") or colors.get("accent") or "#34D399"),
        "text_color": str(brand.get("text_color") or "#F6F2EA"),
        "muted_color": str(brand.get("muted_color") or "#9BA3AF"),
    }


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for w in words:
        trial = f"{current} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)
    return lines


def render_beat_card(beat: dict[str, Any], brand: dict[str, str], out_png: Path) -> Path:
    """Render a crisp 1080x1920 PNG card for a single storyboard beat."""
    bg = _hex_to_rgb(brand["bg_color"], (11, 13, 16))
    accent = _hex_to_rgb(brand["accent_color"], (201, 164, 92))
    url_rgb = _hex_to_rgb(brand["url_color"], (52, 211, 153))
    text_rgb = _hex_to_rgb(brand["text_color"], (246, 242, 234))
    muted_rgb = _hex_to_rgb(brand["muted_color"], (155, 163, 175))

    canvas = Image.new("RGB", (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(canvas)

    # Top pill badge
    badge_text = brand["badge"]
    badge_font = _load_font(28, bold=False)
    bb = draw.textbbox((0, 0), badge_text, font=badge_font)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    px, py = 80, 118
    pad_x, pad_y = 28, 14
    draw.rounded_rectangle(
        [px, py, px + bw + pad_x * 2, py + bh + pad_y * 2],
        radius=28,
        outline=accent,
        width=2,
    )
    draw.text((px + pad_x, py + pad_y - 2), badge_text, font=badge_font, fill=accent)

    # Headline (on_screen_text)
    headline = str(beat.get("on_screen_text") or "").strip()
    head_font = _load_font(62, bold=True)
    lines = _wrap_text(draw, headline, head_font, WIDTH - 160)
    y_cursor = 232
    line_height = 78
    for line in lines[:3]:
        draw.text((80, y_cursor), line, font=head_font, fill=text_rgb)
        y_cursor += line_height

    # Screenshot card area
    card_top = max(470, y_cursor + 42)
    card_bottom = 1690
    card_left = 72
    card_right = WIDTH - 72
    max_w = card_right - card_left
    max_h = card_bottom - card_top

    shot_path = Path(str(beat.get("screenshot_path") or ""))
    if shot_path.exists():
        shot = Image.open(shot_path).convert("RGB")
        sw, sh = shot.size
        scale = min(max_w / sw, max_h / sh)
        nw, nh = max(1, int(sw * scale)), max(1, int(sh * scale))
        resized = shot.resize((nw, nh), Image.Resampling.LANCZOS)

        # Center vertically in card zone
        ox = card_left + (max_w - nw) // 2
        oy = card_top + (max_h - nh) // 2

        # Rounded mask for screenshot
        radius = 28
        mask = Image.new("L", (nw, nh), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, nw, nh], radius=radius, fill=255)
        canvas.paste(resized, (ox, oy), mask)
        draw.rounded_rectangle([ox, oy, ox + nw, oy + nh], radius=radius, outline=accent, width=3)

    # Bottom divider & footer
    footer_y = 1750
    draw.line([(80, footer_y), (WIDTH - 80, footer_y)], fill=(45, 50, 58), width=2)
    footer_font = _load_font(30, bold=False)
    if brand["url"]:
        draw.text((80, footer_y + 34), brand["url"], font=footer_font, fill=url_rgb)
    if brand["tagline"]:
        tb = draw.textbbox((0, 0), brand["tagline"], font=footer_font)
        tw = tb[2] - tb[0]
        draw.text((WIDTH - 80 - tw, footer_y + 34), brand["tagline"], font=footer_font, fill=muted_rgb)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, format="PNG")
    return out_png


def _motion_filter(motion: str, duration_sec: float) -> str:
    """Build a smooth 2x-supersampled zoompan filter for subtle Ken Burns motion."""
    frames = max(2, int(round(duration_sec * FPS)))
    denom = max(1, frames - 1)
    m = (motion or "ken_burns_in").strip().lower()

    if m == "static":
        return f"scale={WIDTH}:{HEIGHT},fps={FPS},setsar=1"

    # Supersample 2x before zoompan to eliminate integer-coordinate jitter
    pre = f"scale={WIDTH * 2}:{HEIGHT * 2}"
    if m == "ken_burns_out":
        zp = (
            f"zoompan=z='1.05-0.05*(on/{denom})':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        )
    elif m == "pan_left":
        zp = (
            f"zoompan=z='1.04':"
            f"x='(iw-iw/zoom)*(1-on/{denom})':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        )
    elif m == "pan_right":
        zp = (
            f"zoompan=z='1.04':"
            f"x='(iw-iw/zoom)*(on/{denom})':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        )
    else:
        # ken_burns_in
        zp = (
            f"zoompan=z='1.0+0.05*(on/{denom})':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        )
    return f"{pre},{zp},setsar=1"


def render_beat_clip(png_path: Path, duration_sec: float, motion: str, out_mp4: Path) -> Path:
    """Render a single beat card PNG into a motion-enabled MP4 clip."""
    vf = _motion_filter(motion, duration_sec)
    run_ffmpeg(
        [
            "-loop",
            "1",
            "-i",
            str(png_path),
            "-vf",
            vf,
            "-t",
            f"{duration_sec:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(out_mp4),
        ]
    )
    return out_mp4


def _resolve_transition(
    beat: dict[str, Any],
    prev_beat: dict[str, Any] | None,
    default_trans: dict[str, Any],
) -> tuple[str, float]:
    if prev_beat is None:
        return ("cut", 0.0)
    explicit = beat.get("transition_in")
    if isinstance(explicit, dict):
        t_type = str(explicit.get("type") or default_trans.get("type") or "smoothleft").lower()
        t_dur = 0.0 if t_type == "cut" else float(explicit.get("duration_sec", default_trans.get("duration_sec", 0.35)))
        return (t_type, t_dur)

    # Smart default: crossfade on same screenshot, smoothleft slide on screenshot change
    same_shot = beat.get("screenshot_path") == prev_beat.get("screenshot_path")
    if same_shot:
        return ("fade", 0.28)
    t_type = str(default_trans.get("type") or "smoothleft").lower()
    t_dur = 0.0 if t_type == "cut" else float(default_trans.get("duration_sec", 0.35))
    return (t_type, t_dur)


def render_reel(
    storyboard_path: Path,
    out_mp4: Path,
    timing_json_path: Path | None = None,
    voiceover_wav_path: Path | None = None,
) -> dict[str, Any]:
    """Render the full 9:16 Reel with auto-tightened beats, transitions, music, and SFX."""
    storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
    beats = storyboard.get("beats", [])
    if not beats:
        raise ValueError(f"No beats found in {storyboard_path}")

    brand = resolve_brand(storyboard, storyboard_path)
    audio_cfg = storyboard.get("audio") or {}
    default_trans = storyboard.get("default_transition") or {"type": "smoothleft", "duration_sec": 0.35}

    # Load timing manifest if available
    timing_data: dict[str, Any] = {}
    if timing_json_path and timing_json_path.exists():
        timing_data = json.loads(timing_json_path.read_text(encoding="utf-8"))
    timing_by_idx = {b["beat_index"]: b for b in timing_data.get("beats", [])}

    # Resolve transitions and exact beat clip durations so voiceover never clips or leaves dead air
    transitions: list[tuple[str, float]] = []
    for i, beat in enumerate(beats):
        prev = beats[i - 1] if i > 0 else None
        transitions.append(_resolve_transition(beat, prev, default_trans))

    beat_specs: list[dict[str, Any]] = []
    for i, beat in enumerate(beats):
        idx = beat.get("beat_index", i + 1)
        is_last = i == len(beats) - 1
        t_in_type, t_in_dur = transitions[i]
        _, t_out_dur = transitions[i + 1] if not is_last else ("cut", 0.0)

        t_info = timing_by_idx.get(idx, {})
        beat_wav = Path(t_info["wav_path"]) if t_info.get("wav_path") and Path(t_info["wav_path"]).exists() else None
        if beat_wav is not None and "spoken_sec" in t_info:
            spoken_sec = float(t_info["spoken_sec"])
        elif beat_wav is not None:
            spoken_sec = probe_duration(beat_wav)
        else:
            spoken_sec = float(beat.get("duration_sec", 3.5))

        pad_after = float(beat.get("pad_after_sec", 0.45 if is_last else 0.25))
        # Ensure clip holds long enough for incoming transition + spoken audio + outgoing transition/breath
        tail_hold = max(pad_after, t_out_dur + 0.05) if not is_last else pad_after
        clip_dur = round(t_in_dur + spoken_sec + tail_hold, 3)

        motion = beat.get("motion") or ("ken_burns_in" if i % 2 == 0 else "ken_burns_out")
        beat_specs.append(
            {
                "beat": beat,
                "beat_index": idx,
                "spoken_sec": spoken_sec,
                "clip_dur": clip_dur,
                "t_in_type": t_in_type,
                "t_in_dur": t_in_dur,
                "motion": motion,
                "wav_path": beat_wav,
            }
        )

    # Compute exact timeline start/transition timestamps
    cursor = 0.0
    for i, spec in enumerate(beat_specs):
        if i > 0:
            cursor = max(0.0, cursor - spec["t_in_dur"])
        spec["clip_start_sec"] = round(cursor, 3)
        spec["vo_start_sec"] = round(cursor + spec["t_in_dur"], 3)
        cursor += spec["clip_dur"]
    total_duration = round(cursor, 3)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        clip_paths: list[Path] = []

        # 1. Render beat cards + motion clips
        for i, spec in enumerate(beat_specs):
            png = tmp_dir / f"card_{i:02d}.png"
            clip = tmp_dir / f"clip_{i:02d}.mp4"
            render_beat_card(spec["beat"], brand, png)
            render_beat_clip(png, spec["clip_dur"], spec["motion"], clip)
            clip_paths.append(clip)

        # 2. Stitch clips with xfade transitions
        silent_video = tmp_dir / "video_silent.mp4"
        if len(clip_paths) == 1:
            shutil.copy2(clip_paths[0], silent_video)
        else:
            inputs: list[str] = []
            for p in clip_paths:
                inputs.extend(["-i", str(p)])

            filter_parts: list[str] = []
            prev_label = "[0:v]"
            for i in range(1, len(clip_paths)):
                spec = beat_specs[i]
                t_type = spec["t_in_type"]
                t_dur = spec["t_in_dur"]
                offset = spec["clip_start_sec"]
                out_label = "[vout]" if i == len(clip_paths) - 1 else f"[v{i}]"
                if t_type == "cut" or t_dur <= 0:
                    filter_parts.append(
                        f"{prev_label}[{i}:v]xfade=transition=fade:duration=0.001:offset={offset:.3f}{out_label}"
                    )
                else:
                    filter_parts.append(
                        f"{prev_label}[{i}:v]xfade=transition={t_type}:duration={t_dur:.3f}:offset={offset:.3f}{out_label}"
                    )
                prev_label = out_label

            run_ffmpeg(
                [
                    *inputs,
                    "-filter_complex",
                    ";".join(filter_parts),
                    "-map",
                    "[vout]",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    "18",
                    "-pix_fmt",
                    "yuv420p",
                    str(silent_video),
                ]
            )

        # 3. Build multi-layer dynamic audio mix (voiceover + ducked music + script-matched SFX)
        audio_inputs: list[str] = []
        audio_filters: list[str] = []
        input_idx = 0

        # 3a. Voiceover track(s)
        vo_labels: list[str] = []
        has_per_beat_wavs = all(spec["wav_path"] is not None for spec in beat_specs)
        if has_per_beat_wavs:
            for i, spec in enumerate(beat_specs):
                audio_inputs.extend(["-i", str(spec["wav_path"])])
                delay_ms = max(0, int(round(spec["vo_start_sec"] * 1000)))
                lbl = f"[vo{i}]"
                audio_filters.append(f"[{input_idx}:a]adelay={delay_ms}|{delay_ms},apad=whole_dur={total_duration:.3f}{lbl}")
                vo_labels.append(lbl)
                input_idx += 1
            if len(vo_labels) == 1:
                vo_bus = vo_labels[0]
            else:
                audio_filters.append(
                    f"{''.join(vo_labels)}amix=inputs={len(vo_labels)}:duration=first:normalize=0[vobus]"
                )
                vo_bus = "[vobus]"
        elif voiceover_wav_path and voiceover_wav_path.exists():
            audio_inputs.extend(["-i", str(voiceover_wav_path)])
            audio_filters.append(f"[{input_idx}:a]apad=whole_dur={total_duration:.3f}[vobus]")
            vo_bus = "[vobus]"
            input_idx += 1
        else:
            vo_bus = None

        # 3b. SFX layer
        sfx_labels: list[str] = []
        for i, spec in enumerate(beat_specs):
            prev_shot = beat_specs[i - 1]["beat"].get("screenshot_path") if i > 0 else None
            sfx_spec = infer_beat_sfx(spec["beat"], i, len(beat_specs), prev_shot)
            if not sfx_spec:
                continue
            sfx_wav = tmp_dir / f"sfx_{i:02d}_{sfx_spec['cue']}.wav"
            generate_sfx(sfx_spec["cue"], sfx_wav, sample_rate=SAMPLE_RATE)
            event_sec = max(0.0, spec["clip_start_sec"] + sfx_spec["offset_sec"])
            delay_ms = int(round(event_sec * 1000))
            vol_db = float(sfx_spec.get("volume_db", -12.0))
            audio_inputs.extend(["-i", str(sfx_wav)])
            lbl = f"[sfx{i}]"
            audio_filters.append(
                f"[{input_idx}:a]volume={vol_db:.1f}dB,adelay={delay_ms}|{delay_ms},apad=whole_dur={total_duration:.3f}{lbl}"
            )
            sfx_labels.append(lbl)
            input_idx += 1

        # 3c. Background music bed with sidechain ducking
        music_preset = str(audio_cfg.get("music_preset", "ambient_pulse")).lower()
        music_path_cfg = audio_cfg.get("music_path")
        music_bus: str | None = None
        if music_preset != "none" or music_path_cfg:
            if music_path_cfg and Path(str(music_path_cfg)).exists():
                music_wav = Path(str(music_path_cfg))
                audio_inputs.extend(["-stream_loop", "-1", "-i", str(music_wav)])
            else:
                music_wav = tmp_dir / "music_bed.wav"
                generate_music_bed(music_preset, total_duration + 0.5, music_wav, sample_rate=SAMPLE_RATE)
                audio_inputs.extend(["-i", str(music_wav)])

            music_vol_db = float(audio_cfg.get("music_volume_db", -20.0))
            fade_out_start = max(0.0, total_duration - 0.8)
            audio_filters.append(
                f"[{input_idx}:a]atrim=0:{total_duration:.3f},asetpts=PTS-STARTPTS,"
                f"volume={music_vol_db:.1f}dB,afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_start:.3f}:d=0.8[mraw]"
            )
            input_idx += 1

            if vo_bus and audio_cfg.get("ducking", True):
                # Split voiceover bus: one copy for final mix, one copy for sidechain key
                audio_filters.append(f"{vo_bus}asplit=2[vomix][vokey]")
                audio_filters.append(
                    "[mraw][vokey]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=320[mducked]"
                )
                vo_bus = "[vomix]"
                music_bus = "[mducked]"
            else:
                music_bus = "[mraw]"

        # 3d. Combine all active audio buses and normalize to target LUFS
        mix_buses: list[str] = []
        if vo_bus:
            mix_buses.append(vo_bus)
        if music_bus:
            mix_buses.append(music_bus)
        mix_buses.extend(sfx_labels)

        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        if not mix_buses:
            shutil.copy2(silent_video, out_mp4)
        else:
            target_lufs = float(audio_cfg.get("target_lufs", -16.0))
            mixed_audio = tmp_dir / "mixed_audio.wav"
            if len(mix_buses) == 1:
                audio_filters.append(
                    f"{mix_buses[0]}atrim=0:{total_duration:.3f},loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=11[aout]"
                )
            else:
                audio_filters.append(
                    f"{''.join(mix_buses)}amix=inputs={len(mix_buses)}:duration=first:normalize=0,"
                    f"atrim=0:{total_duration:.3f},"
                    f"loudnorm=I={target_lufs:.1f}:TP=-1.5:LRA=11[aout]"
                )

            run_ffmpeg(
                [
                    *audio_inputs,
                    "-filter_complex",
                    ";".join(audio_filters),
                    "-map",
                    "[aout]",
                    "-ar",
                    str(SAMPLE_RATE),
                    "-ac",
                    "1",
                    str(mixed_audio),
                ]
            )

            # 4. Mux video + mixed audio into final MP4
            run_ffmpeg(
                [
                    "-i",
                    str(silent_video),
                    "-i",
                    str(mixed_audio),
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
                    "-movflags",
                    "+faststart",
                    "-shortest",
                    str(out_mp4),
                ]
            )

    return {
        "out_mp4": str(out_mp4),
        "total_duration_sec": total_duration,
        "beats": [
            {
                "beat_index": s["beat_index"],
                "clip_start_sec": s["clip_start_sec"],
                "vo_start_sec": s["vo_start_sec"],
                "clip_dur_sec": s["clip_dur"],
                "spoken_sec": s["spoken_sec"],
                "transition_in": s["t_in_type"],
                "transition_dur_sec": s["t_in_dur"],
                "motion": s["motion"],
            }
            for s in beat_specs
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 9:16 Reel MP4 from storyboard JSON")
    parser.add_argument("--storyboard", type=Path, required=True, help="Path to *_storyboard.json")
    parser.add_argument("--out", type=Path, required=True, help="Output MP4 path")
    parser.add_argument("--timing-json", type=Path, default=None, help="Path to *_timing.json from generate_voiceover.py")
    parser.add_argument("--voiceover", type=Path, default=None, help="Fallback single voiceover WAV if timing-json not provided")
    args = parser.parse_args()

    result = render_reel(
        storyboard_path=args.storyboard,
        out_mp4=args.out,
        timing_json_path=args.timing_json,
        voiceover_wav_path=args.voiceover,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
