"""
SFX Engine - Procedural sound design and audio mixing powered by earshot.
Renders and caches procedural UI sounds (clicks, pops, dings, whooshes)
and mixes them sample-accurately with voiceover and ducked music beds.
"""

import os
import sys
import json
import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any
import soundfile as sf
import numpy as np

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if os.name == "nt":
    EARSHOT_VENV_PYTHON = PROJECT_ROOT / "tools" / "earshot" / ".venv" / "Scripts" / "python.exe"
else:
    EARSHOT_VENV_PYTHON = PROJECT_ROOT / "tools" / "earshot" / ".venv" / "bin" / "python"
DEFAULT_CACHE_DIR = PROJECT_ROOT / "assets" / "sfx_cache"

# Calibrated procedural sounds from earshot's 252-sound bank
SFX_PRESET_MAP = {
    "click": "click/thock",
    "pop": "pop/1",
    "ding": "pro_notify/ding_2045",
    "whoosh": "swish/bright",
}


def get_earshot_python() -> Path:
    """Return path to isolated earshot venv python."""
    if EARSHOT_VENV_PYTHON.exists():
        return EARSHOT_VENV_PYTHON
    # Fallback to system search
    alt = PROJECT_ROOT / "tools" / "earshot" / ".venv" / "bin" / "python"
    if alt.exists():
        return alt
    raise FileNotFoundError(
        f"Isolated earshot venv python not found at {EARSHOT_VENV_PYTHON}. "
        "Run setup to create tools/earshot/.venv."
    )


def ensure_sfx_cache(cache_dir: Optional[str] = None) -> Dict[str, str]:
    """
    Ensure procedural sound effects are rendered and cached.
    Renders missing sounds via earshot sfx render into cache_dir.
    
    Returns:
        Dict mapping kind ('click', 'pop', 'ding', 'whoosh') to absolute wav path.
    """
    target_dir = Path(cache_dir) if cache_dir else DEFAULT_CACHE_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    
    cached_paths = {}
    py_exe = str(get_earshot_python())
    
    for kind, sound_id in SFX_PRESET_MAP.items():
        out_wav = target_dir / f"{kind}.wav"
        if not out_wav.exists() or out_wav.stat().st_size == 0:
            logger.info(f"[SFX] Rendering {kind} ({sound_id}) via earshot...")
            cmd = [
                py_exe, "-m", "earshot", "sfx", "render",
                sound_id, "-o", str(out_wav)
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, cwd=str(PROJECT_ROOT))
            if res.returncode != 0 or not out_wav.exists():
                logger.error(f"[SFX] Failed to render {sound_id}: {res.stderr}")
                raise RuntimeError(f"earshot failed to render {sound_id}: {res.stderr}")
            logger.info(f"[SFX] Cached {kind} -> {out_wav} ({out_wav.stat().st_size} bytes)")
        else:
            logger.debug(f"[SFX] Found cached {kind} at {out_wav}")
        cached_paths[kind] = str(out_wav)
        
    return cached_paths


def get_audio_duration(file_path: str) -> float:
    """Get audio duration in seconds via soundfile."""
    try:
        info = sf.info(file_path)
        return float(info.duration)
    except Exception:
        pass
    # Fallback via ffprobe
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "default=noprint_wrappers=1:nokey=1",
        file_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return float(res.stdout.strip()) if res.stdout.strip() else 0.0


def mix_sfx_and_music(
    voice_wav: str,
    sfx_events: List[Dict[str, Any]],
    output_wav: str,
    music_path: Optional[str] = None,
    music_duck_db: float = -22.0,
    sfx_cache_dir: Optional[str] = None,
    total_duration: Optional[float] = None,
) -> str:
    """
    Mixes voiceover, timed earshot SFX hits, and ducked background music.
    
    Args:
        voice_wav: Path to voiceover WAV (source timing and primary level).
        sfx_events: List of dicts, e.g. [{"t": 1.5, "kind": "pop", "gain_db": -14.0}].
        output_wav: Destination WAV path.
        music_path: Optional path to background music track.
        music_duck_db: Volume adjustment for background music in dB (default -22 dB).
        sfx_cache_dir: Optional custom sfx cache dir.
        total_duration: Optional target total duration (e.g. voice_duration + tail buffer).
                        Pads the voice stem with silence so music outro covers the tail.
        
    Returns:
        output_wav path.
    """
    voice_path = Path(voice_wav)
    if not voice_path.exists():
        raise FileNotFoundError(f"Voice file not found: {voice_wav}")
        
    out_path = Path(output_wav)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Auto-resolve default background music if not explicitly provided
    if music_path is None:
        default_bed = Path(__file__).resolve().parent.parent / "assets" / "music" / "style_a_tech_bed.wav"
        if default_bed.exists():
            music_path = str(default_bed)
            logger.info(f"[SFX Engine] Auto-selected default tech ambient bed: {music_path}")

    # 1. Load voice audio to determine sample rate, length, and channels
    voice_data, sample_rate = sf.read(str(voice_path))
    if voice_data.ndim > 1:
        voice_data = np.mean(voice_data, axis=1)
    voice_data = voice_data.flatten()
    
    temp_voice_path = None
    if total_duration and total_duration > (len(voice_data) / sample_rate):
        target_samples = int(round(total_duration * sample_rate))
        pad_len = target_samples - len(voice_data)
        if pad_len > 0:
            voice_data = np.pad(voice_data, (0, pad_len), mode="constant")
            temp_voice_path = out_path.parent / f"_temp_voice_{out_path.stem}.wav"
            sf.write(str(temp_voice_path), voice_data, sample_rate)
            
    num_samples = len(voice_data)
    mix_duration = num_samples / sample_rate
    voice_input_path = str(temp_voice_path) if temp_voice_path else str(voice_path)
    
    logger.info(f"[SFX Engine] Mixing audio: duration={mix_duration:.2f}s, sr={sample_rate}, {len(sfx_events)} sfx events")
    
    # 2. Ensure SFX cache and pre-load sound templates
    sfx_files = ensure_sfx_cache(sfx_cache_dir)
    loaded_sfx = {}
    for kind, path in sfx_files.items():
        data, sr = sf.read(path)
        if data.ndim > 1:
            data = np.mean(data, axis=1)
        data = data.flatten()
        # Resample if sample rate differs
        if sr != sample_rate:
            try:
                import soxr
                data = soxr.resample(data, sr, sample_rate)
            except Exception:
                # Fallback simple linear resample via scipy
                from scipy import signal
                num_target = int(len(data) * sample_rate / sr)
                data = signal.resample(data, num_target)
        loaded_sfx[kind] = data
        
    # 3. Build composite SFX stem buffer
    sfx_stem = np.zeros_like(voice_data)
    applied_events = []
    
    # Sort events chronologically and enforce a 1.1s minimum spacing throttle (target: 5-7 hits total)
    sorted_events = sorted(sfx_events, key=lambda x: x.get("t", 0.0))
    last_t = -999.0
    throttle_window = 1.1
    
    for ev in sorted_events:
        t = float(ev.get("t", 0.0))
        kind = str(ev.get("kind", "click")).lower()
        gain_db = float(ev.get("gain_db", -14.0))
        
        # Check throttle window
        if last_t >= 0 and (t - last_t) < throttle_window:
            logger.debug(f"[SFX Engine] Throttled event at {t:.2f}s ({kind}) - too close to previous at {last_t:.2f}s")
            continue
            
        if kind not in loaded_sfx:
            logger.warning(f"[SFX Engine] Unknown sfx kind '{kind}'. Using 'click'.")
            kind = "click"
            
        sample = loaded_sfx[kind]
        # Calculate linear gain from dB
        linear_gain = 10.0 ** (gain_db / 20.0)
        scaled_sample = sample * linear_gain
        
        start_idx = int(round(t * sample_rate))
        if start_idx >= num_samples:
            continue
            
        end_idx = min(start_idx + len(scaled_sample), num_samples)
        sample_slice_len = end_idx - start_idx
        
        sfx_stem[start_idx:end_idx] += scaled_sample[:sample_slice_len]
        last_t = t
        applied_events.append({"t": round(t, 3), "kind": kind, "gain_db": gain_db})
        
    logger.info(f"[SFX Engine] Placed {len(applied_events)}/{len(sfx_events)} SFX events after throttle.")
    
    # Write intermediate SFX stem to a temporary WAV next to output
    temp_sfx_path = out_path.parent / f"_temp_sfx_{out_path.stem}.wav"
    sf.write(str(temp_sfx_path), sfx_stem, sample_rate)
    
    # 4. Mix voice + sfx + ducked music via FFmpeg
    from imageio_ffmpeg import get_ffmpeg_exe
    ffmpeg_exe = get_ffmpeg_exe()
    
    # Filter graph construction
    # [0:a] is voice, [1:a] is sfx stem
    if music_path and Path(music_path).exists():
        logger.info(f"[SFX Engine] Mixing ducked background music from {music_path} at {music_duck_db:.1f} dB (fade out 1.5s)")
        # Music ducked at music_duck_db and faded out in the last 1.5 seconds
        fade_start = max(0.0, mix_duration - 1.5)
        filter_complex = (
            f"[2:a]volume={music_duck_db:.1f}dB,afade=t=out:st={fade_start:.2f}:d=1.5,"
            f"apad=whole_dur={mix_duration:.2f}[music];"
            f"[0:a][1:a][music]amix=inputs=3:duration=first:dropout_transition=2:normalize=0,"
            f"alimiter=limit=-1.5dB:level=false:asc=true[out]"
        )
        cmd = [
            ffmpeg_exe, "-y",
            "-i", voice_input_path,
            "-i", str(temp_sfx_path),
            "-stream_loop", "-1", "-i", str(music_path),
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-c:a", "pcm_s16le",
            "-ar", str(sample_rate),
            str(out_path)
        ]
    else:
        # Voice + SFX only, peak limited at -1.5 dBFS
        filter_complex = (
            "[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
            "alimiter=limit=-1.5dB:level=false:asc=true[out]"
        )
        cmd = [
            ffmpeg_exe, "-y",
            "-i", voice_input_path,
            "-i", str(temp_sfx_path),
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-c:a", "pcm_s16le",
            "-ar", str(sample_rate),
            str(out_path)
        ]
        
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        logger.error(f"[SFX Engine] FFmpeg mix failed: {res.stderr}")
        for p in [temp_sfx_path, temp_voice_path]:
            if p and Path(p).exists():
                try:
                    Path(p).unlink()
                except Exception:
                    pass
        raise RuntimeError(f"FFmpeg audio mixing failed: {res.stderr}")
        
    # Clean up temp files
    for p in [temp_sfx_path, temp_voice_path]:
        if p and Path(p).exists():
            try:
                Path(p).unlink()
            except Exception:
                pass
            
    logger.info(f"[SFX Engine] Successfully mixed audio to {out_path} ({out_path.stat().st_size} bytes)")
    return str(out_path)
