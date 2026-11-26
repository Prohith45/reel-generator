#!/usr/bin/env python3
"""
Standalone build pipeline for cpu_ram_fetch.
Runs audio-first with exact word alignment, renders HyperFrames visual stage,
mixes earshot procedural SFX, composites 3-layer kinetic captions, and encodes via RTX 5050 h264_nvenc.
"""

import os
import sys
import json
import shutil
import logging
import subprocess
from pathlib import Path

# Setup project root import path
PROJECT_DIR = Path(__file__).resolve().parent
REPO_ROOT = PROJECT_DIR.parent.parent
sys.path.insert(0, str(REPO_ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("cpu_ram_fetch.builder")


def build():
    logger.info("=== Starting Style A Reel Build: cpu_ram_fetch ===")
    force_render = "--force" in sys.argv
    
    # 1. Load timeline.json
    timeline_path = PROJECT_DIR / "timeline.json"
    index_html_path = PROJECT_DIR / "index.html"
    if not timeline_path.exists():
        raise FileNotFoundError(f"timeline.json not found in {PROJECT_DIR}")
        
    with open(timeline_path, "r", encoding="utf-8") as f:
        timeline = json.load(f)
        
    title = timeline.get("title", "cpu_ram_fetch")
    fps = int(timeline.get("fps", 30))
    script_sentences = timeline.get("script_sentences", [])
    chapters = timeline.get("chapters", [])
    
    renders_dir = PROJECT_DIR / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)
    
    # 2. AUDIO-FIRST: Synthesize or verify voiceover
    voice_wav = PROJECT_DIR / "voice.wav"
    if not voice_wav.exists() or voice_wav.stat().st_size == 0:
        logger.info("[1/5] Synthesizing voiceover with Kokoro TTS...")
        from src.tts import synthesize_kokoro
        full_text = " ".join(s["text"] for s in script_sentences)
        synthesize_kokoro(full_text, str(voice_wav), speed=1.0)
    else:
        logger.info(f"[1/5] Using existing voiceover: {voice_wav}")
        
    # 3. ALIGN TIMELINE TO AUDIO DURATION
    from src.style_a_studio import align_timeline_to_audio
    aligned_timeline = align_timeline_to_audio(timeline_path, voice_wav, index_html_path)
    total_duration = float(aligned_timeline.get("duration", 14.25))
    sfx_events = aligned_timeline.get("sfx_events", [])
    chapters = aligned_timeline.get("chapters", [])
    shots = aligned_timeline.get("shots", [])
    script_sentences = aligned_timeline.get("script_sentences", [])
    
    # 4. Mix trimmed procedural SFX & ducked music bed
    logger.info("[2/5] Mixing earshot procedural SFX and ducked tech ambient bed...")
    from src.sfx_engine import mix_sfx_and_music
    mixed_audio_wav = renders_dir / "mixed_audio.wav"
    music_bed = REPO_ROOT / "assets" / "music" / "style_a_tech_bed.wav"
    music_path = str(music_bed) if music_bed.exists() else None
    mix_sfx_and_music(
        voice_wav=str(voice_wav),
        sfx_events=sfx_events,
        output_wav=str(mixed_audio_wav),
        music_path=music_path,
        music_duck_db=-22.0,
    )
    
    # 5. Render HyperFrames HTML stage (re-render if forced or stale)
    logger.info(f"[3/5] Rendering HyperFrames canvas (1080x1920 @ {fps}fps, duration={total_duration:.2f}s)...")
    raw_video_mp4 = renders_dir / "hyperframes_raw.mp4"
    
    needs_render = force_render or not raw_video_mp4.exists() or raw_video_mp4.stat().st_size == 0
    if not needs_render:
        # Check staleness against index.html and timeline.json
        raw_mtime = raw_video_mp4.stat().st_mtime
        if index_html_path.exists() and index_html_path.stat().st_mtime > raw_mtime:
            needs_render = True
            logger.info("index.html is newer than raw video. Triggering re-render.")
        elif timeline_path.exists() and timeline_path.stat().st_mtime > raw_mtime:
            needs_render = True
            logger.info("timeline.json is newer than raw video. Triggering re-render.")
            
    if needs_render:
        hf_bin = shutil.which("hyperframes") or "hyperframes"
        render_env = os.environ.copy()
        render_env["HF_WORKERS"] = "2"
        render_env["PUPPETEER_ARGS"] = "--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox"
        render_env["CHROMIUM_FLAGS"] = "--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox"

        cmd_render = [
            hf_bin, "render", ".",
            "-o", str(raw_video_mp4),
            "--fps", str(fps),
            "--workers", "2",
            "--browser-gpu", "--gpu",
        ]
        logger.info(f"Running: {' '.join(cmd_render)}")
        res = subprocess.run(cmd_render, cwd=str(PROJECT_DIR), capture_output=True, text=True, shell=False, env=render_env)
        
        if not raw_video_mp4.exists() or raw_video_mp4.stat().st_size == 0:
            logger.warning(f"HyperFrames CLI note: {res.stderr[-500:] if res.stderr else res.stdout[-500:]}")
            logger.info("Engaging Playwright headless Chromium renderer fallback...")
            from src.hyperframes_engine import _render_via_playwright_fallback
            fallback_ok = _render_via_playwright_fallback(index_html_path, str(raw_video_mp4), total_duration, fps)
            if not fallback_ok or not raw_video_mp4.exists() or raw_video_mp4.stat().st_size == 0:
                raise RuntimeError(f"Both HyperFrames and fallback renderer failed to create {raw_video_mp4}")
    else:
        logger.info(f"[3/5] Reusing existing HyperFrames raw render: {raw_video_mp4}")
            
    logger.info(f"[3/5] HyperFrames raw video ready: {raw_video_mp4} ({raw_video_mp4.stat().st_size} bytes)")
    
    # 6. Composite 3-Layer Kinetic Captions & Export via RTX 5050 NVENC
    logger.info("[4/5] Compositing 3-Layer kinetic captions + chapter headers...")
    from src.subtitle_engine import generate_kinetic_3layer_data, render_kinetic_3layer_frame
    from moviepy import VideoFileClip, VideoClip, CompositeVideoClip
    from PIL import Image
    import numpy as np
    
    k_data = generate_kinetic_3layer_data(script_sentences, chapters, default_topic=title)
    base_clip = VideoFileClip(str(raw_video_mp4)).without_audio()
    
    # Match durations exactly to total_duration
    total_dur = min(base_clip.duration, total_duration)
    if base_clip.duration > total_dur:
        base_clip = base_clip.subclipped(0, total_dur)
        
    sub_render_cfg = {
        "video": {"width": 1080, "height": 1920},
        "subtitles": {"caption_pos_y": 0.68, "max_caption_width": 680, "chapter_pos_y": 0.068}
    }
    dummy_sub = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    def make_sub_frame(t):
        sub_img = render_kinetic_3layer_frame(dummy_sub, t, k_data, sub_render_cfg, return_rgba=True)
        return np.array(sub_img)
        
    sub_clip = VideoClip(make_sub_frame, duration=total_dur)
    comp = CompositeVideoClip([base_clip, sub_clip], size=(1080, 1920))
    final_clip = comp.with_duration(total_dur)
    
    # Attach mixed audio (covering the full tail)
    from moviepy import AudioFileClip
    audio_clip = AudioFileClip(str(mixed_audio_wav))
    if audio_clip.duration > total_dur:
        audio_clip = audio_clip.subclipped(0, total_dur)
    final_clip = final_clip.with_audio(audio_clip)
    
    # Write final video with RTX 5050 NVENC
    logger.info("[5/5] Encoding final deliverable with RTX 5050 NVENC (p4 preset)...")
    final_output_mp4 = renders_dir / f"cpu_ram_fetch_final.mp4"
    
    from src.video_engine import is_nvenc_available
    use_nvenc = is_nvenc_available()
    codec = "h264_nvenc" if use_nvenc else "libx264"
    preset = "p4" if use_nvenc else "medium"
    ff_params = ["-rc", "vbr", "-cq", "23", "-b:v", "8000k"] if use_nvenc else ["-crf", "18"]
    
    final_clip.write_videofile(
        str(final_output_mp4),
        fps=fps,
        codec=codec,
        audio_codec="aac",
        preset=preset,
        ffmpeg_params=ff_params,
        threads=2,
        logger="bar"
    )
    
    base_clip.close()
    sub_clip.close()
    comp.close()
    final_clip.close()
    audio_clip.close()
    
    logger.info(f"=== BUILD COMPLETE: {final_output_mp4} ({final_output_mp4.stat().st_size} bytes) ===")
    return str(final_output_mp4)


if __name__ == "__main__":
    build()
