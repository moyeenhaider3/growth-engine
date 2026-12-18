#!/usr/bin/env python3
"""Procedural, zero-dependency (numpy + wave) background music and SFX generator.

Generates broadcast-safe ambient music beds and script-matched SFX cues
(whoosh, riser, pop, chime, tension_hit) locally for 9:16 Reels without
requiring external audio APIs.
"""

from __future__ import annotations

import math
import wave
from pathlib import Path
from typing import Any

import numpy as np

SAMPLE_RATE_DEFAULT = 24000


def _write_wav_mono(path: Path, samples: np.ndarray, sample_rate: int) -> Path:
    """Write float32 [-1, 1] mono samples to a 16-bit PCM WAV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return path


def _lowpass_one_pole(signal: np.ndarray, cutoff_hz: float, sample_rate: int) -> np.ndarray:
    """Simple one-pole IIR low-pass filter implemented in numpy."""
    rc = 1.0 / (2.0 * math.pi * max(cutoff_hz, 20.0))
    dt = 1.0 / sample_rate
    alpha = dt / (rc + dt)
    out = np.empty_like(signal, dtype=np.float64)
    prev = 0.0
    for i in range(len(signal)):
        prev = prev + alpha * (float(signal[i]) - prev)
        out[i] = prev
    return out


def _bandpass_noise(
    n_samples: int,
    f_start: float,
    f_end: float,
    sample_rate: int,
    seed: int = 7,
) -> np.ndarray:
    """Generate swept-filter noise for whooshes and risers."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 1.0, n_samples)
    # Time-varying resonant-like sweep via cumulative phase of modulated carrier * lowpassed noise
    t = np.linspace(0.0, 1.0, n_samples, endpoint=False)
    freqs = f_start + (f_end - f_start) * (t**1.3)
    phase = 2.0 * math.pi * np.cumsum(freqs) / sample_rate
    mod = np.sin(phase)
    smooth_noise = _lowpass_one_pole(noise, 1200.0, sample_rate)
    return 0.65 * smooth_noise + 0.35 * (noise * mod * 0.5)


def generate_sfx(
    cue: str,
    out_wav: Path,
    sample_rate: int = SAMPLE_RATE_DEFAULT,
    duration_sec: float | None = None,
) -> Path:
    """Synthesize a clean, subtle SFX cue and save as mono WAV."""
    cue_norm = (cue or "whoosh").strip().lower()

    if cue_norm == "whoosh":
        dur = duration_sec or 0.36
        n = int(dur * sample_rate)
        t = np.linspace(0.0, dur, n, endpoint=False)
        env = np.sin(math.pi * (t / dur)) ** 1.6
        raw = _bandpass_noise(n, 220.0, 1600.0, sample_rate, seed=11)
        sig = _lowpass_one_pole(raw, 2200.0, sample_rate) * env * 0.55

    elif cue_norm == "riser":
        dur = duration_sec or 0.75
        n = int(dur * sample_rate)
        t = np.linspace(0.0, dur, n, endpoint=False)
        norm_t = t / dur
        env = (norm_t**1.8) * np.exp(-3.0 * np.maximum(0.0, norm_t - 0.92) / 0.08)
        freqs = 140.0 + 380.0 * (norm_t**2.0)
        phase = 2.0 * math.pi * np.cumsum(freqs) / sample_rate
        tone = 0.5 * np.sin(phase) + 0.25 * np.sin(2.0 * phase)
        air = _bandpass_noise(n, 300.0, 2400.0, sample_rate, seed=19) * 0.4
        sig = _lowpass_one_pole(tone + air, 2600.0, sample_rate) * env * 0.45

    elif cue_norm == "pop":
        dur = duration_sec or 0.09
        n = int(dur * sample_rate)
        t = np.linspace(0.0, dur, n, endpoint=False)
        env = np.exp(-t / 0.022)
        freqs = 620.0 * np.exp(-t / 0.025) + 190.0
        phase = 2.0 * math.pi * np.cumsum(freqs) / sample_rate
        sig = np.sin(phase) * env * 0.55

    elif cue_norm == "chime":
        dur = duration_sec or 0.70
        n = int(dur * sample_rate)
        t = np.linspace(0.0, dur, n, endpoint=False)
        # Warm major fifth (D5 + A5) with soft attack and exponential decay
        attack = np.minimum(1.0, t / 0.015)
        decay1 = np.exp(-t / 0.26)
        decay2 = np.exp(-np.maximum(0.0, t - 0.07) / 0.30) * (t >= 0.07)
        note1 = np.sin(2.0 * math.pi * 587.33 * t) + 0.25 * np.sin(2.0 * math.pi * 1174.66 * t)
        note2 = np.sin(2.0 * math.pi * 880.00 * t) + 0.20 * np.sin(2.0 * math.pi * 1760.00 * t)
        sig = (note1 * decay1 + 0.85 * note2 * decay2) * attack * 0.35

    elif cue_norm == "tension_hit":
        dur = duration_sec or 0.45
        n = int(dur * sample_rate)
        t = np.linspace(0.0, dur, n, endpoint=False)
        attack = np.minimum(1.0, t / 0.008)
        env = np.exp(-t / 0.14) * attack
        freqs = 42.0 + 95.0 * np.exp(-t / 0.055)
        phase = 2.0 * math.pi * np.cumsum(freqs) / sample_rate
        sub = np.sin(phase)
        click = _lowpass_one_pole(np.random.default_rng(29).normal(0.0, 1.0, n), 900.0, sample_rate) * np.exp(-t / 0.018) * 0.35
        sig = (sub + click) * env * 0.65

    else:
        # Fallback to gentle pop
        return generate_sfx("pop", out_wav, sample_rate=sample_rate, duration_sec=duration_sec)

    peak = float(np.max(np.abs(sig))) if len(sig) else 1.0
    if peak > 0:
        sig = sig / peak * 0.85
    return _write_wav_mono(out_wav, sig, sample_rate)


def generate_music_bed(
    preset: str,
    duration_sec: float,
    out_wav: Path,
    sample_rate: int = SAMPLE_RATE_DEFAULT,
    seed: int = 42,
) -> Path:
    """Synthesize a subtle, warm background music bed filtered to sit under voiceover."""
    preset_norm = (preset or "ambient_pulse").strip().lower()
    n = max(1, int(math.ceil(duration_sec * sample_rate)))
    t = np.linspace(0.0, duration_sec, n, endpoint=False)

    # Chord progressions in Hz (mid-low warm register so they don't mask speech formants)
    if preset_norm == "warm_minimal":
        chords = [
            (174.61, 220.00, 261.63, 329.63),  # Fmaj7
            (146.83, 174.61, 220.00, 261.63),  # Dm7
            (196.00, 246.94, 293.66, 349.23),  # G6
            (130.81, 164.81, 196.00, 246.94),  # Cmaj7
        ]
        bpm = 84.0
        cutoff = 1400.0
    elif preset_norm == "upbeat_tech":
        chords = [
            (146.83, 220.00, 261.63, 329.63),  # Dm9
            (116.54, 174.61, 220.00, 293.66),  # Bbmaj7
            (130.81, 196.00, 246.94, 293.66),  # C6
            (146.83, 220.00, 261.63, 349.23),  # Dm7
        ]
        bpm = 110.0
        cutoff = 2000.0
    else:
        # ambient_pulse (default)
        chords = [
            (146.83, 220.00, 261.63, 329.63),  # Dm9
            (116.54, 174.61, 220.00, 293.66),  # Bbmaj7
            (196.00, 233.08, 293.66, 349.23),  # Gm7
            (110.00, 164.81, 220.00, 277.18),  # A7
        ]
        bpm = 96.0
        cutoff = 1650.0

    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0

    pad = np.zeros(n, dtype=np.float64)
    for bar_idx in range(int(math.ceil(duration_sec / bar_sec))):
        chord = chords[bar_idx % len(chords)]
        start_s = bar_idx * bar_sec
        end_s = min(duration_sec, (bar_idx + 1) * bar_sec)
        i0 = int(start_s * sample_rate)
        i1 = int(end_s * sample_rate)
        if i1 <= i0:
            continue
        seg_t = t[i0:i1] - start_s
        seg_dur = end_s - start_s
        # Smooth crossfade envelope per bar
        env = np.minimum(1.0, seg_t / 0.25) * np.minimum(1.0, np.maximum(0.0, (seg_dur - seg_t) / 0.25))
        chord_sig = np.zeros(i1 - i0, dtype=np.float64)
        for freq in chord:
            # Soft sine + subtle detuned harmonic for warmth
            chord_sig += 0.22 * np.sin(2.0 * math.pi * freq * t[i0:i1])
            chord_sig += 0.08 * np.sin(2.0 * math.pi * (freq * 1.002) * t[i0:i1])
        pad[i0:i1] += chord_sig * env

    # Add subtle rhythmic pulse (soft low kick/pulse on quarter notes for ambient_pulse / upbeat_tech)
    pulse = np.zeros(n, dtype=np.float64)
    if preset_norm != "warm_minimal":
        step = beat_sec if preset_norm == "ambient_pulse" else beat_sec * 0.5
        n_pulses = int(duration_sec / step)
        for p_idx in range(n_pulses):
            p_start = p_idx * step
            i0 = int(p_start * sample_rate)
            pulse_len = min(n - i0, int(0.14 * sample_rate))
            if pulse_len <= 0:
                continue
            pt = np.linspace(0.0, pulse_len / sample_rate, pulse_len, endpoint=False)
            p_env = np.exp(-pt / 0.045)
            accent = 1.0 if (p_idx % 2 == 0) else 0.55
            p_freq = 65.0 if (p_idx % 4 == 0) else 95.0
            pulse[i0 : i0 + pulse_len] += np.sin(2.0 * math.pi * p_freq * pt) * p_env * 0.22 * accent

    # Gentle air texture (very low-level filtered noise)
    rng = np.random.default_rng(seed)
    air = _lowpass_one_pole(rng.normal(0.0, 0.015, n), 900.0, sample_rate)

    mix = _lowpass_one_pole(pad + pulse, cutoff, sample_rate) + air

    # Global fade in / fade out
    fade_in_n = min(n, int(0.4 * sample_rate))
    fade_out_n = min(n, int(0.8 * sample_rate))
    if fade_in_n > 0:
        mix[:fade_in_n] *= np.linspace(0.0, 1.0, fade_in_n)
    if fade_out_n > 0:
        mix[-fade_out_n:] *= np.linspace(1.0, 0.0, fade_out_n)

    peak = float(np.max(np.abs(mix))) if len(mix) else 1.0
    if peak > 0:
        mix = mix / peak * 0.75
    return _write_wav_mono(out_wav, mix, sample_rate)


_TENSION_KEYWORDS = (
    "rumour",
    "rumor",
    "spam",
    "problem",
    "burn",
    "risk",
    "alarm",
    "missed",
    "stop",
    "don't",
    "never",
    "78",
    "seventy-eight",
    "broker",
    "offline",
    "fake",
)


def infer_beat_sfx(
    beat: dict[str, Any],
    beat_index: int,
    total_beats: int,
    prev_screenshot_path: str | None,
) -> dict[str, Any] | None:
    """Resolve explicit or script-matched SFX cue for a storyboard beat."""
    raw_sfx = beat.get("sfx")
    if raw_sfx is not None:
        if isinstance(raw_sfx, str):
            cue = raw_sfx.strip().lower()
            if cue in ("", "none", "off", "false"):
                return None
            return {"cue": cue, "offset_sec": 0.0, "volume_db": -12.0}
        if isinstance(raw_sfx, dict):
            cue = str(raw_sfx.get("cue", "none")).strip().lower()
            if cue in ("", "none", "off", "false"):
                return None
            return {
                "cue": cue,
                "offset_sec": float(raw_sfx.get("offset_sec", 0.0)),
                "volume_db": float(raw_sfx.get("volume_db", -12.0)),
            }

    text = f"{beat.get('on_screen_text', '')} {beat.get('voiceover', '')}".lower()
    curr_shot = beat.get("screenshot_path")

    if beat_index == 0:
        cue = "tension_hit" if any(kw in text for kw in _TENSION_KEYWORDS) else "riser"
        return {"cue": cue, "offset_sec": 0.0, "volume_db": -11.0}

    if beat_index == total_beats - 1:
        return {"cue": "chime", "offset_sec": 0.0, "volume_db": -12.0}

    if prev_screenshot_path and curr_shot and prev_screenshot_path != curr_shot:
        return {"cue": "whoosh", "offset_sec": -0.12, "volume_db": -13.0}

    return {"cue": "pop", "offset_sec": 0.0, "volume_db": -15.0}
