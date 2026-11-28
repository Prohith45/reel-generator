#!/usr/bin/env python3
"""
Build script for Pipeline 2 Style A (HyperFrames / Motion 2.5D):
"Why Lithium Batteries Explode (Thermal Runaway)"

Voice-first workflow:
1. Synthesizes each of the 4 narrative beats individually with Kokoro CUDA
   (or configured TTS engine when --lang/--tts are overridden).
2. Measures exact beat audio durations, concatenates with 0.15s inter-beat pauses
   and a 0.40s clean trailing silence pad -> voice.wav.
3. Generates exact beat-synced timeline.json + kinetic English caption chunks,
   injects true timings directly into index.html.
4. Mixes earshot transition/hero SFX + ducked background bed (-22 dB).
5. Renders 1080x1920 @ 30fps via HyperFrames CLI (Playwright fallback if needed),
   overlays centered English kinetic captions in the lower safe zone, and encodes
   h264_nvenc + aac to renders/lithium_thermal_runaway_final.mp4 and
   outputs/videos/lithium_thermal_runaway_25d_final.mp4.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import soundfile as sf
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
PROJECT_DIR = Path(__file__).resolve().parent
RENDERS_DIR = PROJECT_DIR / "renders"
BEATS_AUDIO_DIR = RENDERS_DIR / "beats_audio"
OUTPUT_VIDEOS_DIR = REPO_ROOT / "outputs" / "videos"
MUSIC_BED = REPO_ROOT / "assets" / "music" / "style_a_tech_bed.wav"
SFX_CACHE_DIR = REPO_ROOT / "assets" / "sfx_cache"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.hyperframes_engine import _render_via_playwright_fallback
from src.sfx_engine import mix_sfx_and_music
from src.style_a_studio import sync_oggy_host_assets
from src.subtitle_engine import generate_kinetic_3layer_data, render_kinetic_3layer_frame
from src.tts import synthesize_kokoro, synthesize_speech
from src.video_engine import is_nvenc_available

MASTER_SAMPLE_RATE = 24000

TOPIC = "Why Lithium Batteries Explode (Thermal Runaway)"
SLUG = "lithium_thermal_runaway"
DEFAULT_VOICE = "am_adam"
DEFAULT_SPEED = 1.05
INTER_BEAT_PAUSE = 0.15
TAIL_SILENCE_PAD = 0.40

# 4 tight voice-first narrative beats (~95 words -> ~33-38s)
# Keep subtitle text strictly English regardless of spoken voice language.
BEATS_SPEC: List[Dict[str, Any]] = [
    {
        "shot_id": "shot_01",
        "chapter": "THE HIDDEN HAZARD",
        "sfx": "whoosh",
        "en_text": (
            "That battery in your pocket packs the punch of a hand grenade. "
            "One tiny flaw can spark a violent chain reaction."
        ),
    },
    {
        "shot_id": "shot_02",
        "chapter": "LAYERED ARCHITECTURE",
        "sfx": "pop",
        "en_text": (
            "Inside a lithium cell, anode and cathode layers sit microns apart, "
            "held back by a razor-thin plastic separator soaked in flammable liquid."
        ),
    },
    {
        "shot_id": "shot_03",
        "chapter": "THERMAL RUNAWAY",
        "sfx": "click",
        "en_text": (
            "Overcharging grows sharp lithium spikes that puncture that barrier. "
            "An internal short dumps current through the core, spiking heat past "
            "two hundred degrees while metal oxides dump pure oxygen."
        ),
    },
    {
        "shot_id": "shot_04",
        "chapter": "PRESSURE & VENTING",
        "sfx": "whoosh",
        "en_text": (
            "Trapped gas swells the casing like a bomb until superheated vapor "
            "jets out and ignites. Smart battery chips exist to cut power before "
            "runaway begins."
        ),
    },
]


def _resample_linear(audio: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    """Resamples mono float32 waveform safely to target sample rate."""
    if src_sr == dst_sr or len(audio) == 0:
        return audio.astype(np.float32)
    dst_len = max(1, int(round(len(audio) * dst_sr / src_sr)))
    src_x = np.linspace(0.0, 1.0, len(audio), endpoint=False)
    dst_x = np.linspace(0.0, 1.0, dst_len, endpoint=False)
    return np.interp(dst_x, src_x, audio).astype(np.float32)


def _trim_tail_silence(audio: np.ndarray, sr: int, threshold: float = 0.002) -> np.ndarray:
    """Strips Kokoro/TTS auto-appended trailing silence so pauses remain exact."""
    if len(audio) == 0:
        return audio
    nonzero = np.where(np.abs(audio) > threshold)[0]
    if len(nonzero) == 0:
        return audio
    last_idx = min(len(audio), int(nonzero[-1]) + int(0.03 * sr))
    return audio[:last_idx]


def synthesize_voice_first(
    lang: str,
    tts_mode: str,
    voice_id: str,
    speed: float,
    regen_tts: bool = False,
) -> Dict[str, Any]:
    """
    Synthesizes each beat separately (or reuses unchanged voice.wav + per-beat WAVs),
    concatenates with 0.15s inter-beat pauses + 0.40s clean tail silence, and returns exact timings.
    """
    BEATS_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    master_sr = MASTER_SAMPLE_RATE
    pause_samples = int(round(INTER_BEAT_PAUSE * master_sr))
    tail_samples = int(round(TAIL_SILENCE_PAD * master_sr))
    voice_path = PROJECT_DIR / "voice.wav"

    all_beat_wavs_exist = (
        voice_path.exists()
        and voice_path.stat().st_size > 10000
        and all((BEATS_AUDIO_DIR / f"beat_{i + 1}.wav").exists() for i in range(len(BEATS_SPEC)))
    )

    chunks: List[np.ndarray] = []
    beats_timed: List[Dict[str, Any]] = []
    cursor_samples = 0

    if all_beat_wavs_exist and not regen_tts:
        print(f"[STEP 1/5] Reusing existing voice.wav & 4 beat WAVs ({voice_path})...")
    else:
        print(f"[STEP 1/5] Synthesizing 4 voice beats (lang={lang}, tts={tts_mode}, speed={speed})...")
    for idx, beat in enumerate(BEATS_SPEC):
        beat_wav = BEATS_AUDIO_DIR / f"beat_{idx + 1}.wav"
        spoken_text = beat["en_text"]

        if regen_tts or not all_beat_wavs_exist:
            if lang == "en" and tts_mode == "kokoro":
                synthesize_kokoro(
                    text=spoken_text,
                    output_path=str(beat_wav),
                    voice_id=voice_id,
                    speed=speed,
                    lang_code="a",
                )
            else:
                synthesize_speech(
                    text=spoken_text,
                    output_path=str(beat_wav),
                    tts_mode=tts_mode,
                    language=lang,
                    voice=voice_id,
                    speed=speed,
                )

        wav, sr = sf.read(str(beat_wav), dtype="float32")
        if wav.ndim > 1:
            wav = np.mean(wav, axis=1)
        wav = _resample_linear(wav, sr, master_sr)
        wav = _trim_tail_silence(wav, master_sr)

        spoken_start = cursor_samples / master_sr
        spoken_dur = len(wav) / master_sr
        spoken_end = spoken_start + spoken_dur

        chunks.append(wav)
        cursor_samples += len(wav)

        # Inter-beat breath pause between beats 1-3; 0.40s tail silence after beat 4
        if idx < len(BEATS_SPEC) - 1:
            chunks.append(np.zeros(pause_samples, dtype=np.float32))
            cursor_samples += pause_samples
            beat_visual_end = cursor_samples / master_sr
        else:
            chunks.append(np.zeros(tail_samples, dtype=np.float32))
            cursor_samples += tail_samples
            beat_visual_end = cursor_samples / master_sr

        beats_timed.append(
            {
                "shot_id": beat["shot_id"],
                "chapter": beat["chapter"],
                "sfx": beat["sfx"],
                "en_text": beat["en_text"],
                "spoken_start": round(spoken_start, 3),
                "spoken_end": round(spoken_end, 3),
                "visual_start": round(spoken_start, 3),
                "visual_end": round(beat_visual_end, 3),
                "spoken_dur": round(spoken_dur, 3),
            }
        )
        print(
            f"  Beat {idx + 1} ({beat['chapter']}): "
            f"{spoken_start:.2f}s -> {spoken_end:.2f}s (spoken {spoken_dur:.2f}s)"
        )

    if regen_tts or not all_beat_wavs_exist:
        master_wav = np.concatenate(chunks)
        peak = float(np.max(np.abs(master_wav))) if len(master_wav) else 0.0
        if peak > 0.0:
            master_wav = (master_wav / peak) * 0.95
        sf.write(str(voice_path), master_wav, master_sr, subtype="PCM_16")
        total_duration = round(len(master_wav) / master_sr, 3)
    else:
        existing_info = sf.info(str(voice_path))
        total_duration = round(float(existing_info.duration), 3)
    print(f"  -> Master voice.wav: {voice_path} ({total_duration:.3f}s @ {master_sr} Hz)")

    return {
        "voice_wav": str(voice_path),
        "total_duration": total_duration,
        "sample_rate": master_sr,
        "beats": beats_timed,
    }


def build_timeline_and_sync_html(voice_info: Dict[str, Any]) -> Dict[str, Any]:
    """Builds beat-synced timeline.json (English subtitles always) and injects into index.html."""
    print("[STEP 2/5] Building timeline.json and syncing index.html beat timings...")
    beats = voice_info["beats"]
    total_duration = voice_info["total_duration"]

    chapters: List[Dict[str, Any]] = []
    shots: List[Dict[str, Any]] = []
    script_sentences: List[Dict[str, Any]] = []
    beat_data_for_html: List[Dict[str, Any]] = []

    for b in beats:
        chapters.append(
            {
                "start": b["visual_start"],
                "end": b["visual_end"],
                "title": b["chapter"],
                "sfx": b["sfx"],
            }
        )
        shots.append(
            {
                "id": b["shot_id"],
                "start": b["visual_start"],
                "end": b["visual_end"],
            }
        )
        beat_data_for_html.append(
            {
                "id": b["shot_id"],
                "start": b["visual_start"],
                "end": b["visual_end"],
            }
        )

        # Split English text cleanly across spoken window [spoken_start, spoken_end]
        raw_words = b["en_text"].split()
        total_chars = sum(max(1, len(re.sub(r"\W+", "", w))) for w in raw_words)
        spoken_dur = max(0.2, b["spoken_end"] - b["spoken_start"])

        words_timed: List[Dict[str, Any]] = []
        w_cursor = b["spoken_start"]
        for w in raw_words:
            weight = max(1, len(re.sub(r"\W+", "", w)))
            w_dur = spoken_dur * (weight / max(1, total_chars))
            words_timed.append(
                {
                    "word": w,
                    "start": round(w_cursor, 3),
                    "end": round(w_cursor + w_dur, 3),
                }
            )
            w_cursor += w_dur

        script_sentences.append(
            {
                "sentence": b["en_text"],
                "text": b["en_text"],
                "start": b["spoken_start"],
                "end": b["spoken_end"],
                "words": words_timed,
            }
        )

    kinetic_preview = generate_kinetic_3layer_data(
        sentence_timings=script_sentences,
        chapter_cues=chapters,
        default_topic="THERMAL RUNAWAY",
    )

    # Guarantee crisp transition SFX at beat starts + add one mid-beat ding on Beat 3 climax
    sfx_events = list(kinetic_preview.get("sfx_events", []))
    beat3 = beats[2]
    climax_t = round(beat3["spoken_start"] + (beat3["spoken_dur"] * 0.42), 3)
    if all(abs(ev["t"] - climax_t) >= 1.1 for ev in sfx_events):
        sfx_events.append({"t": climax_t, "kind": "ding", "gain_db": -12.0})
    sfx_events.sort(key=lambda x: x["t"])

    timeline = {
        "slug": SLUG,
        "title": TOPIC,
        "duration": total_duration,
        "fps": 30,
        "resolution": [1080, 1920],
        "chapters": chapters,
        "shots": shots,
        "script_sentences": script_sentences,
        "sfx_events": sfx_events,
    }

    timeline_path = PROJECT_DIR / "timeline.json"
    timeline_path.write_text(json.dumps(timeline, indent=2), encoding="utf-8")

    # Sync exact duration and beat JSON into index.html
    index_path = PROJECT_DIR / "index.html"
    html = index_path.read_text(encoding="utf-8")
    dur_str = f"{total_duration:.2f}"
    html = re.sub(r'data-duration="[0-9.]+"', f'data-duration="{dur_str}"', html)

    beat_json_str = json.dumps(beat_data_for_html, indent=6)
    html = re.sub(
        r'(<script id="beat-data" type="application/json">)(.*?)(</script>)',
        rf"\1\n    {beat_json_str}\n  \3",
        html,
        flags=re.DOTALL,
    )
    index_path.write_text(html, encoding="utf-8")
    print(f"  -> Synced {timeline_path.name} and {index_path.name} (duration={dur_str}s)")
    return timeline


def render_hyperframes_stage(timeline: Dict[str, Any]) -> Path:
    """Renders index.html via HyperFrames CLI, falling back to Playwright if needed."""
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    raw_mp4 = RENDERS_DIR / "hyperframes_raw.mp4"
    html_path = PROJECT_DIR / "index.html"
    duration = float(timeline["duration"])

    print("[STEP 3/5] Rendering 2.5D HyperFrames stage (1080x1920 @ 30fps)...")
    hf_bin = shutil.which("hyperframes")
    used_cli = False

    if hf_bin:
        env = os.environ.copy()
        chromium_flags = "--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox"
        env["PUPPETEER_ARGS"] = chromium_flags
        env["CHROMIUM_FLAGS"] = chromium_flags
        cmd = [
            hf_bin,
            "render",
            str(PROJECT_DIR),
            "-o",
            str(raw_mp4),
            "--fps",
            "30",
            "--workers",
            "2",
            "--browser-gpu",
            "--gpu",
        ]
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(PROJECT_DIR),
                env=env,
                capture_output=True,
                text=True,
                timeout=360,
            )
            if proc.returncode == 0 and raw_mp4.exists() and raw_mp4.stat().st_size > 10000:
                used_cli = True
                print(f"  -> HyperFrames CLI render succeeded: {raw_mp4}")
            else:
                print(f"  [WARN] HyperFrames CLI failed (rc={proc.returncode}): {proc.stderr[-400:]}")
        except Exception as exc:
            print(f"  [WARN] HyperFrames CLI exception: {exc}")

    if not used_cli:
        print("  -> Falling back to Playwright deterministic window.__hf_seek(t) capture...")
        _render_via_playwright_fallback(
            html_path=str(html_path),
            output_mp4=str(raw_mp4),
            duration=duration,
            fps=30,
        )

    if not raw_mp4.exists() or raw_mp4.stat().st_size < 10000:
        raise RuntimeError(f"HyperFrames stage render failed: {raw_mp4}")
    return raw_mp4


def mix_audio_stage(voice_wav: str, timeline: Dict[str, Any]) -> Path:
    """Mixes voice.wav + beat SFX + ducked Style A music bed."""
    print("[STEP 4/5] Mixing voiceover + earshot SFX + ducked tech bed...")
    mixed_wav = RENDERS_DIR / "mixed_audio.wav"
    mix_sfx_and_music(
        voice_wav=voice_wav,
        sfx_events=timeline.get("sfx_events", []),
        output_wav=str(mixed_wav),
        music_path=str(MUSIC_BED) if MUSIC_BED.exists() else None,
        music_duck_db=-22.0,
        sfx_cache_dir=str(SFX_CACHE_DIR),
        total_duration=float(timeline["duration"]),
    )
    if not mixed_wav.exists():
        raise RuntimeError(f"Failed to produce mixed audio: {mixed_wav}")
    return mixed_wav


def composite_subtitles_and_encode(raw_mp4: Path, mixed_wav: Path, timeline: Dict[str, Any]) -> Path:
    """Overlays centered lower-zone English kinetic captions and encodes NVENC final MP4."""
    print("[STEP 5/5] Compositing English kinetic captions and encoding final MP4...")
    from moviepy import AudioFileClip, VideoClip, VideoFileClip

    final_project_mp4 = RENDERS_DIR / f"{SLUG}_final.mp4"
    OUTPUT_VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    final_output_mp4 = OUTPUT_VIDEOS_DIR / f"{SLUG}_25d_final.mp4"

    sub_cfg = {
        "video": {"width": 1080, "height": 1920},
        "subtitles": {
            "enabled": True,
            "chapter_pos_y": 0.068,
            "chapter_font_size": 34,
            "caption_pos_y": 0.82,
            "caption_font_size": 68,
            "max_caption_width": 690,
            "host_side": "left",
            "host_safe_left": True,
            "host_safe_right": False,
            "caption_min_x": 285,
            "caption_max_x": 1025,
        },
    }

    kinetic_data = generate_kinetic_3layer_data(
        sentence_timings=timeline["script_sentences"],
        chapter_cues=timeline["chapters"],
        default_topic="THERMAL RUNAWAY",
    )

    nvenc_ok = is_nvenc_available()
    codec = "h264_nvenc" if nvenc_ok else "libx264"
    ffmpeg_params = (
        ["-rc", "vbr", "-cq", "23", "-b:v", "8000k", "-pix_fmt", "yuv420p"]
        if nvenc_ok
        else ["-crf", "20", "-pix_fmt", "yuv420p"]
    )
    preset = "p4" if nvenc_ok else "medium"
    print(f"  -> Encoder: {codec} (preset={preset})")

    bg_clip = VideoFileClip(str(raw_mp4))
    audio_clip = AudioFileClip(str(mixed_wav))
    target_dur = min(float(timeline["duration"]), float(audio_clip.duration))
    dummy_bg = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))

    def make_composite_frame(t: float) -> np.ndarray:
        frame_np = bg_clip.get_frame(min(t, max(0.0, bg_clip.duration - 1.0 / 30.0)))
        base_img = Image.fromarray(frame_np).convert("RGBA")
        overlay = render_kinetic_3layer_frame(
            dummy_bg, t, kinetic_data, sub_cfg, return_rgba=True
        )
        merged = Image.alpha_composite(base_img, overlay).convert("RGB")
        return np.array(merged)

    comp_clip = VideoClip(make_composite_frame, duration=target_dur).with_fps(30)
    comp_clip = comp_clip.with_audio(audio_clip.subclipped(0, target_dur))

    try:
        comp_clip.write_videofile(
            str(final_project_mp4),
            fps=30,
            codec=codec,
            preset=preset,
            audio_codec="aac",
            audio_bitrate="192k",
            ffmpeg_params=ffmpeg_params,
            threads=4,
            logger="bar",
        )
    finally:
        comp_clip.close()
        audio_clip.close()
        bg_clip.close()

    shutil.copy2(str(final_project_mp4), str(final_output_mp4))
    print(f"  -> Project output: {final_project_mp4}")
    print(f"  -> Deliverable:    {final_output_mp4}")
    print(f"OUTPUT_VIDEO_PATH={final_output_mp4}")
    return final_output_mp4


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Style A 2.5D reel: Lithium Thermal Runaway")
    parser.add_argument("--lang", default="en", help="Spoken voice language (en default)")
    parser.add_argument("--tts", default="kokoro", help="TTS backend (kokoro/api/local)")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help="Kokoro voice ID (default: am_adam)")
    parser.add_argument("--speed", type=float, default=DEFAULT_SPEED, help="Kokoro speed multiplier")
    parser.add_argument("--force", action="store_true", help="Force full HTML/video re-render")
    parser.add_argument("--regen-tts", action="store_true", help="Regenerate voice.wav even if unchanged")
    args = parser.parse_args()

    sync_oggy_host_assets(PROJECT_DIR / "assets")
    voice_info = synthesize_voice_first(
        lang=args.lang,
        tts_mode=args.tts,
        voice_id=args.voice,
        speed=args.speed,
        regen_tts=args.regen_tts,
    )
    timeline = build_timeline_and_sync_html(voice_info)
    raw_mp4 = render_hyperframes_stage(timeline)
    mixed_wav = mix_audio_stage(voice_info["voice_wav"], timeline)
    composite_subtitles_and_encode(raw_mp4, mixed_wav, timeline)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
