"""
src/style_b_studio.py
=====================
Phase 3 & Phase 5 Orchestrator for Dynamic 4-Act Style B (Blender 5.0.1 3D):
  1. Directs a 4-Act Macro-to-Micro blueprint (`blueprint.json`) via LLM.
  2. Synthesizes voiceover per act first (`kokoro`, Gnani `api`, or Indic `local`),
     concatenates with 0.15s pauses + 0.40s tail silence -> `voice.wav`.
  3. Locks exact frame boundaries, English subtitles, and `earshot` SFX cues
     + ducked music bed into `timeline.json` and `mixed_audio.wav`.
  4. Generates topic-specific `generate_scene.py`, validates via 3-attempt
     self-healing `--validate-only` loop, and renders 1080x1920 @ 30fps on GPU.
  5. Composites English karaoke subtitles (`LiberationSans-Bold.ttf`) + mixed
     audio via NVENC -> `projects/<slug>/renders/<slug>_final.mp4` & `outputs/videos/`.
"""

import re
import os
import json
import math
import time
import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

import numpy as np
import soundfile as sf

logger = logging.getLogger("style_b_studio")
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _slugify(text: str, max_len: int = 42) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", (text or "reel_3d").lower()).strip("_")
    return (s[:max_len].strip("_") or "reel_3d")


def _trim_silence_tail(audio: np.ndarray, sr: int, threshold: float = 2e-4, keep_release_s: float = 0.04) -> np.ndarray:
    """Strip pre-existing trailing digital silence from per-act WAV while keeping tiny tail release."""
    if len(audio) == 0:
        return audio
    nz = np.where(np.abs(audio) > threshold)[0]
    if len(nz) == 0:
        return audio
    end_idx = min(len(audio), int(nz[-1]) + 1 + int(keep_release_s * sr))
    return audio[:end_idx]


def _translate_4_acts_to_target(
    en_acts: List[str],
    topic: str,
    target_lang: str,
    config: Dict[str, Any],
) -> List[str]:
    """Translate 4 English acts 1-to-1 into target language while preserving English text separately."""
    if target_lang == "en":
        return list(en_acts)

    if target_lang == "te":
        from src.script_engine import translate_to_telugu_conversational
        joined = "\n".join(en_acts)
        # Ensure each act stays as 1 cohesive unit or align via numbered split
        _, en_out, te_out = translate_to_telugu_conversational(
            " ".join(en_acts), topic=topic, config=config, return_sentences=True
        )
        # If Gemini split sentences into >4 units, re-translate per act cleanly for exact 4-act mapping
        if len(te_out) == 4:
            return te_out
        per_act_te = []
        for idx, act_en in enumerate(en_acts, 1):
            res_te = translate_to_telugu_conversational(act_en, topic=f"{topic} (Act {idx})", config=config, return_sentences=False)
            per_act_te.append(str(res_te).strip() or act_en)
        return per_act_te

    from src.translation import translate_text
    translated = []
    for act_en in en_acts:
        t = translate_text(act_en, target_lang=target_lang, config=config)
        translated.append((t or act_en).strip())
    return translated


def _build_english_subtitles_for_act(
    narration_en: str,
    act_start_s: float,
    act_speech_end_s: float,
) -> List[Dict[str, Any]]:
    """Split an act's English text cleanly across [act_start_s, act_speech_end_s]."""
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", narration_en.strip()) if s.strip()]
    if not sents:
        sents = [narration_en.strip()]
    dur = max(0.2, act_speech_end_s - act_start_s)
    weights = [max(1, len(s.split())) for s in sents]
    total_w = sum(weights)

    segments: List[Dict[str, Any]] = []
    cur_t = act_start_s
    for idx, s in enumerate(sents):
        frac = weights[idx] / total_w
        seg_dur = dur * frac if idx < len(sents) - 1 else (act_speech_end_s - cur_t)
        s_end = min(act_speech_end_s, cur_t + max(0.15, seg_dur))
        segments.append({
            "text": s,
            "start": round(cur_t, 3),
            "end": round(s_end, 3),
            "words": s.split(),
        })
        cur_t = s_end
    return segments


def _configure_voice_config(
    config: Dict[str, Any],
    language: str,
    tts_engine: str,
    speaker: Optional[str] = None,
) -> None:
    config.setdefault("voice", {})["language"] = language
    if tts_engine == "kokoro":
        k_map = {
            "en": ("a", "am_adam"), "en-us": ("a", "am_adam"), "en-gb": ("b", "bm_george"),
            "es": ("e", "ef_dora"), "fr": ("f", "ff_siwis"), "it": ("i", "if_sara"),
            "ja": ("j", "jf_alpha"), "zh": ("z", "zf_xiaobei"), "pt": ("p", "pf_dora"),
            "hi": ("h", "hf_alpha"),
        }
        k_lang, k_voice = k_map.get(language.lower(), ("a", "am_adam"))
        config["voice"].setdefault("english", {})["engine"] = "kokoro"
        config["voice"].setdefault("kokoro", {})["lang_code"] = k_lang
        config["voice"]["kokoro"]["voice_id"] = speaker or k_voice
    elif tts_engine == "api":
        config["voice"].setdefault("telugu", {})["engine"] = "api"
        config["voice"].setdefault("gnani", {})["engine"] = "api"
        config["voice"]["gnani"]["speaker"] = speaker or "Prakash"
        config["voice"]["gnani"]["lang_code"] = f"{language}-IN"
    elif tts_engine == "local":
        config["voice"].setdefault("telugu", {})["engine"] = "local"
        config["voice"].setdefault("indic", {})["engine"] = "local"
        config["voice"]["indic"]["language"] = "Telugu" if language == "te" else language
        config["voice"]["indic"]["speaker"] = speaker or "Prakash"
        config["voice"]["indic"]["vibe"] = "1"


def build_style_b_reel(
    topic: str,
    slug: Optional[str] = None,
    language: str = "en",
    tts_engine: Optional[str] = None,
    speaker: Optional[str] = None,
    samples: int = 24,
    script_file: Optional[str] = None,
    force: bool = False,
    config: Optional[Dict[str, Any]] = None,
) -> Optional[str]:
    """
    Execute the complete dynamic 4-Act Style B pipeline and return the final MP4 path
    under `outputs/videos/`.
    """
    from main import load_config
    from src.tts import synthesize_speech, resolve_tts_engine
    from src.director_4act import direct_4act_blueprint
    from src.sfx_engine import mix_sfx_and_music
    from src.blender_codegen import generate_and_render_blender_scene
    from src.subtitle_engine import render_subtitle_frame
    from src.video_engine import get_video_encoder_settings, is_nvenc_available
    from moviepy import VideoFileClip, VideoClip, AudioFileClip, CompositeVideoClip
    from PIL import Image

    cfg = config or load_config()
    eff_tts = resolve_tts_engine(language, tts_engine)
    _configure_voice_config(cfg, language, eff_tts, speaker=speaker)
    cfg.setdefault("subtitles", {}).setdefault("enabled", True)
    cfg["subtitles"]["language"] = "en"

    eff_slug = _slugify(slug or topic)
    project_dir = PROJECT_ROOT / "projects" / eff_slug
    audio_dir = project_dir / "audio"
    renders_dir = project_dir / "renders"
    audio_dir.mkdir(parents=True, exist_ok=True)
    renders_dir.mkdir(parents=True, exist_ok=True)

    blueprint_path = project_dir / "blueprint.json"
    timeline_path = project_dir / "timeline.json"
    voice_wav_path = project_dir / "voice.wav"
    mixed_wav_path = project_dir / "mixed_audio.wav"

    script_override = None
    if script_file and os.path.exists(script_file):
        script_override = Path(script_file).read_text(encoding="utf-8").strip()

    # ── Phase 2: 4-Act Director Blueprint ──
    print(f"\n[Style B 1/5] Directing 4-Act Macro-to-Micro blueprint for: '{topic}'...")
    if blueprint_path.exists() and not force and not script_override:
        blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
        blueprint["slug"] = eff_slug
    else:
        blueprint = direct_4act_blueprint(
            topic=topic,
            slug=eff_slug,
            output_json_path=blueprint_path,
            config=cfg,
            script_override=script_override,
        )

    acts = blueprint["acts"]
    en_acts = [a["narration_en"] for a in acts]
    spoken_acts = _translate_4_acts_to_target(en_acts, topic=topic, target_lang=language, config=cfg)

    # ── Phase 3: Audio-First Per-Act TTS Synthesis ──
    print(f"[Style B 2/5] Synthesizing 4-Act voiceover (lang={language}, tts={eff_tts})...")
    act_wav_arrays: List[np.ndarray] = []
    target_sr = 24000
    act_speech_durations: List[float] = []

    for idx, act_text in enumerate(spoken_acts, 1):
        act_wav = audio_dir / f"act_{idx}.wav"
        res = synthesize_speech(
            text=act_text,
            output_path=str(act_wav),
            language=language,
            config=cfg,
        )
        if not res or not act_wav.exists():
            raise RuntimeError(f"TTS failed on Act {idx} ({language}/{eff_tts})")

        data, sr = sf.read(str(act_wav), dtype="float32")
        if data.ndim > 1:
            data = np.mean(data, axis=1)
        if sr != target_sr:
            from scipy import signal
            num_target = int(round(len(data) * (target_sr / sr)))
            data = signal.resample(data, num_target).astype(np.float32)

        trimmed = _trim_silence_tail(data, target_sr, keep_release_s=0.04)
        act_wav_arrays.append(trimmed)
        act_speech_durations.append(len(trimmed) / target_sr)
        logger.info(f"[StyleB] Act {idx} audio: {act_speech_durations[-1]:.2f}s ({len(trimmed)} samples)")

    # Concatenate with 0.15s breath pauses + 0.40s trailing silence pad
    pause_samples = int(0.15 * target_sr)
    tail_samples = int(0.40 * target_sr)
    pause_arr = np.zeros(pause_samples, dtype=np.float32)
    tail_arr = np.zeros(tail_samples, dtype=np.float32)

    pieces: List[np.ndarray] = []
    cur_t = 0.0
    fps = int(cfg.get("blender", {}).get("fps", 30))
    act_timings: List[Dict[str, Any]] = []
    subtitle_segments: List[Dict[str, Any]] = []
    sfx_events: List[Dict[str, Any]] = []

    for idx, arr in enumerate(act_wav_arrays):
        speech_dur = len(arr) / target_sr
        act_start = cur_t
        act_speech_end = cur_t + speech_dur
        pieces.append(arr)

        gap_dur = 0.15 if idx < len(act_wav_arrays) - 1 else 0.40
        pieces.append(pause_arr if idx < len(act_wav_arrays) - 1 else tail_arr)
        act_end = act_speech_end + gap_dur

        s_frame = 1 if idx == 0 else (act_timings[-1]["end_frame"] + 1)
        e_frame = max(s_frame + 5, int(round(act_end * fps)))

        act_timings.append({
            "act_number": idx + 1,
            "role": acts[idx]["role"],
            "label": acts[idx]["label"],
            "start_s": round(act_start, 3),
            "speech_end_s": round(act_speech_end, 3),
            "end_s": round(act_end, 3),
            "start_frame": s_frame,
            "end_frame": e_frame,
            "narration_en": en_acts[idx],
            "narration_spoken": spoken_acts[idx],
        })

        # English subtitles strictly aligned inside spoken act interval
        subtitle_segments.extend(_build_english_subtitles_for_act(en_acts[idx], act_start, act_speech_end))

        # Place earshot SFX cues for this act
        for cue in acts[idx].get("sfx_cues", []):
            off = cue.get("offset", "start")
            cue_t = (act_start + 0.06) if off == "start" else ((act_start + act_speech_end) * 0.5)
            sfx_events.append({
                "t": round(cue_t, 3),
                "kind": cue.get("kind", "click"),
                "gain_db": -13.5 if cue.get("kind") == "whoosh" else -15.0,
            })

        cur_t = act_end

    combined_voice = np.concatenate(pieces).astype(np.float32)
    peak = float(np.abs(combined_voice).max())
    if peak > 0:
        combined_voice = combined_voice * (0.95 / peak)
    sf.write(str(voice_wav_path), combined_voice, target_sr)

    # Read exact WAV duration from soundfile/ffprobe
    total_duration_s = float(sf.info(str(voice_wav_path)).duration)
    total_frames = max(60, int(math.ceil(total_duration_s * fps)))
    act_timings[-1]["end_frame"] = total_frames
    act_timings[-1]["end_s"] = round(total_duration_s, 3)

    # Mix earshot SFX + ducked tech music bed cleanly
    default_bed = PROJECT_ROOT / "assets" / "music" / "style_a_tech_bed.wav"
    music_bed = cfg.get("music", {}).get("path") or (str(default_bed) if default_bed.exists() else None)
    duck_db = float(cfg.get("music", {}).get("duck_db", -24.0))
    mix_sfx_and_music(
        voice_wav=str(voice_wav_path),
        sfx_events=sfx_events,
        output_wav=str(mixed_wav_path),
        music_path=music_bed,
        music_duck_db=duck_db,
        total_duration=total_duration_s,
    )

    timeline = {
        "topic": topic,
        "slug": eff_slug,
        "language": language,
        "tts": eff_tts,
        "fps": fps,
        "total_duration_s": round(total_duration_s, 3),
        "total_frames": total_frames,
        "acts": act_timings,
        "english_subtitles": subtitle_segments,
        "sfx_events": sfx_events,
    }
    timeline_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[Style B 2/5] Audio & timeline locked: {total_duration_s:.2f}s ({total_frames} frames) across 4 Acts.")

    # ── Phase 4: Dynamic Blender Codegen + Self-Healing Validation + Full Render ──
    print(f"[Style B 3/5] Generating & validating Blender 5.0.1 4-Act scene (samples={samples})...")
    raw_3d_mp4 = renders_dir / f"{eff_slug}_raw_3d.mp4"
    raw_3d_mp4 = generate_and_render_blender_scene(
        blueprint=blueprint,
        timeline=timeline,
        project_dir=project_dir,
        samples=samples,
        config=cfg,
        force_regen=(force or not raw_3d_mp4.exists()),
    )

    # ── Phase 5: Composite English Subtitles + Audio -> Final Deliverable ──
    print(f"[Style B 4/5] Compositing English subtitles + audio via NVENC...")
    width = int(cfg.get("video", {}).get("width", 1080))
    height = int(cfg.get("video", {}).get("height", 1920))

    raw_clip = VideoFileClip(str(raw_3d_mp4)).without_audio()
    if raw_clip.duration > total_duration_s:
        raw_clip = raw_clip.subclipped(0, total_duration_s) if hasattr(raw_clip, "subclipped") else raw_clip.subclip(0, total_duration_s)
    elif raw_clip.duration < total_duration_s:
        raw_clip = raw_clip.with_duration(total_duration_s) if hasattr(raw_clip, "with_duration") else raw_clip.set_duration(total_duration_s)

    if raw_clip.w != width or raw_clip.h != height:
        raw_clip = raw_clip.resized((width, height)) if hasattr(raw_clip, "resized") else raw_clip.resize((width, height))

    dummy_sub_frame = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    def _make_sub_frame(t: float):
        for seg in subtitle_segments:
            if seg["start"] <= t < seg["end"]:
                img = render_subtitle_frame(dummy_sub_frame, seg, t, cfg, return_rgba=True)
                return np.array(img)
        return np.zeros((height, width, 4), dtype=np.uint8)

    sub_clip = VideoClip(_make_sub_frame, duration=total_duration_s)
    comp = CompositeVideoClip([raw_clip, sub_clip], size=(width, height))
    comp = comp.with_duration(total_duration_s) if hasattr(comp, "with_duration") else comp.set_duration(total_duration_s)

    audio_clip = AudioFileClip(str(mixed_wav_path))
    if audio_clip.duration > total_duration_s:
        audio_clip = audio_clip.subclipped(0, total_duration_s) if hasattr(audio_clip, "subclipped") else audio_clip.subclip(0, total_duration_s)
    comp = comp.with_audio(audio_clip) if hasattr(comp, "with_audio") else comp.set_audio(audio_clip)

    project_final_mp4 = renders_dir / f"{eff_slug}_final.mp4"
    outputs_dir = PROJECT_ROOT / "outputs" / "videos"
    outputs_dir.mkdir(parents=True, exist_ok=True)
    ts_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    deliverable_mp4 = outputs_dir / f"{eff_slug}_{language}_{eff_tts}_{ts_str}.mp4"

    video_cfg = cfg.get("video", {})
    codec, ff_params, preset, threads = get_video_encoder_settings(video_cfg)
    comp.write_videofile(
        str(project_final_mp4),
        fps=fps,
        codec=codec,
        audio_codec=video_cfg.get("audio_codec", "aac"),
        bitrate=video_cfg.get("bitrate", "8000k"),
        preset=preset,
        ffmpeg_params=ff_params,
        threads=threads,
        logger="bar",
    )

    for c in (raw_clip, sub_clip, audio_clip, comp):
        try:
            c.close()
        except Exception:
            pass

    shutil.copy2(project_final_mp4, deliverable_mp4)
    print(f"[Style B 5/5] Final 4-Act 3D deliverable saved -> {deliverable_mp4}")
    return str(deliverable_mp4)
