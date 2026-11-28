"""
Voice Engine - Wraps voice synthesis backends:
- English/International: Kokoro TTS (CUDA, in ./venv)
- Telugu / Indian Regional:
  - api: Gnani.ai Cloud TTS API
  - local: Isolated Indic-Parler-TTS worker (tools/indic_tts/.venv)
"""

import os
import sys
import logging
import subprocess
import time
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any, Tuple, List

_kokoro_pipeline = None
_kokoro_model = None

INDIC_REGIONAL_LANGS = {"te", "ta", "kn", "ml", "bn", "mr", "gu", "pa", "or", "as"}
TELUGU_ALLOWED_MSG = "Allowed for Telugu: --tts api (Gnani) or --tts local (Indic TTS)"

VIBE_PROFILES = {
    "1": {
        "name": "Professional Lecturer",
        "template": "{speaker}'s voice is clear, with a normal pace and a balanced pitch, delivered in a very clear audio recording, close-sounding, with absolutely no background noise."
    },
    "2": {
        "name": "Energetic/Expressive",
        "template": "{speaker}'s voice is highly expressive, with a slightly higher pitch and a fast-paced delivery, captured in a very clear audio recording close up with no background noise."
    },
    "3": {
        "name": "Calm Narrator",
        "template": "{speaker}'s voice is slightly slower in delivery and carries a neutral, monotone yet reassuring tone. The recording is clear, close up, with minimal background ambient noise."
    }
}

SPEAKER_PROFILES = {
    "Prakash": "{speaker}'s voice is clear, expressive, and natural with a normal pace and balanced pitch, recorded in high studio quality with no background noise.",
    "Lalitha": "{speaker}'s voice is clear, warm, friendly, and expressive with a clear pace and pleasant pitch, recorded in high studio quality with no background noise.",
    "Kiran": "{speaker}'s voice is energetic, confident, crisp, and clear with a slightly fast pace, recorded in high quality with no background noise.",
}

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
VOICE_DIR = PROJECT_ROOT / "src" / "voice"
MODELS_DIR = VOICE_DIR / "models"
INDIC_TTS_PYTHON = PROJECT_ROOT / "tools" / "indic_tts" / ".venv" / "bin" / "python"
INDIC_TTS_SCRIPT = PROJECT_ROOT / "tools" / "indic_tts" / "synth.py"


def resolve_tts_engine(language: str, tts: Optional[str] = None) -> str:
    """
    Validate and normalize the TTS backend for a target language.
    - Telugu / Indian regional languages default to 'api' (Gnani) and allow ONLY 'api' or 'local' (Indic TTS).
    - Non-regional languages default to 'kokoro' and use ONLY 'kokoro'.
    """
    lang = (language or "en").strip().lower()
    raw = (tts or "").strip().lower()

    if lang in INDIC_REGIONAL_LANGS:
        if not raw:
            return "api"
        if raw in ("api", "gnani"):
            return "api"
        if raw in ("local", "indic"):
            return "local"
        raise ValueError(TELUGU_ALLOWED_MSG)

    if not raw:
        return "kokoro"
    if raw == "kokoro":
        return "kokoro"
    raise ValueError(
        f"TTS engine '{tts}' is not supported for language '{language}'. Use --tts kokoro."
    )


def _ensure_model_dirs():
    """Ensure model directories exist."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)


def synthesize_indic_tts(
    text: str,
    output_path: str,
    language: str = "Telugu",
    speaker: str = "Prakash",
    vibe_profile: str = "1",
) -> Optional[str]:
    """
    Synthesize text using the isolated Indic-Parler-TTS worker (tools/indic_tts/.venv).
    Keeps parler-tts and its transformers version isolated from ./venv PyTorch cu128.
    """
    if not text or not text.strip():
        logger.error("[Voice] Indic TTS: Empty text provided")
        return None

    if not INDIC_TTS_PYTHON.exists() or not INDIC_TTS_SCRIPT.exists():
        logger.error(
            f"[Voice] Isolated Indic TTS worker missing ({INDIC_TTS_PYTHON} / {INDIC_TTS_SCRIPT})."
        )
        return None

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(INDIC_TTS_PYTHON),
        str(INDIC_TTS_SCRIPT),
        "--text",
        text,
        "--lang",
        str(language),
        "--speaker",
        str(speaker),
        "--vibe",
        str(vibe_profile),
        "--output",
        str(output_path),
    ]
    logger.info(f"[Voice] Invoking isolated Indic TTS worker: {INDIC_TTS_SCRIPT.name} (lang={language}, speaker={speaker})")
    try:
        res = subprocess.run(cmd, cwd=str(PROJECT_ROOT), shell=False, capture_output=True, text=True, timeout=900)
        if res.stdout:
            for line in res.stdout.strip().splitlines():
                logger.info(line)
        if res.returncode != 0:
            err_msg = (res.stderr or "").strip()
            logger.error(f"[Voice] Indic TTS worker exited {res.returncode}: {err_msg}")
            return None
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            return output_path
        logger.error(f"[Voice] Indic TTS worker finished but WAV missing/empty: {output_path}")
        return None
    except Exception as e:
        logger.error(f"[Voice] Indic TTS subprocess failed: {e}")
        return None


def synthesize_gnani_tts(
    text: str,
    output_path: str,
    language: str = "te",
    speaker: str = "male",
    config: Optional[Dict[str, Any]] = None,
    sentences: Optional[List[str]] = None,
    sentence_timings_out: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """
    Synthesize speech using Gnani.ai Vachana Cloud TTS API for Indian regional languages.
    Synthesizes sentence-by-sentence with 0.15s inter-sentence pauses and a 0.4s trailing
    silence pad so the final word is never clipped, and populates exact sentence timings.
    """
    import requests
    import soundfile as sf
    import base64
    import io
    import re

    if not text or not text.strip():
        logger.error("[Voice] Gnani: Empty text provided")
        return None

    cfg = config or {}
    voice_cfg = cfg.get("voice", {})
    gnani_cfg = voice_cfg.get("gnani", {})

    api_key = (os.environ.get("GNANI_API_KEY") or gnani_cfg.get("api_key", "")).strip().strip('"')
    access_key = (os.environ.get("GNANI_ACCESS_KEY") or gnani_cfg.get("access_key", "")).strip().strip('"')
    api_url = gnani_cfg.get("api_url", "https://api.vachana.ai/api/v1/tts/inference")
    gnani_model = gnani_cfg.get("model", "timbre-v3.0")
    lang_code = gnani_cfg.get("lang_code", "te-IN" if language in ("te", "Telugu") else (language if "-" in str(language) else f"{language}-IN"))
    sample_rate = int(gnani_cfg.get("sample_rate", 24000))

    voice_aliases = {"male": "Prakash", "female": "Lakshmi"}
    voice_name = voice_aliases.get(str(speaker).strip().lower(), str(speaker).strip() or "Prakash")

    if not api_key and not access_key:
        logger.warning("[Voice] GNANI_API_KEY / GNANI_ACCESS_KEY not configured in .env or config.yaml")
        print("\n  [WARNING] Gnani AI Cloud TTS selected but GNANI_API_KEY is empty in .env. Skipping cloud TTS.")
        return None

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key-ID"] = api_key
        if "vachana.ai" not in api_url:
            headers["x-api-key"] = api_key
    if access_key:
        headers["x-access-key"] = access_key

    if sentences and any(s.strip() for s in sentences):
        unit_list = [s.strip() for s in sentences if s and s.strip()]
    else:
        unit_list = [s.strip() for s in re.split(r'(?<=[।\.!?])\s+', text.strip()) if s.strip()]
        if not unit_list:
            unit_list = [text.strip()]

    logger.info(f"[Voice] Gnani TTS: Synthesizing {len(unit_list)} sentence(s) (Model: {gnani_model}, Voice: {voice_name}, Lang: {lang_code})...")
    speech_segments: List[np.ndarray] = []
    timings_collected: List[Dict[str, Any]] = []
    actual_sr = sample_rate
    cur_samples = 0

    for s_idx, unit_text in enumerate(unit_list):
        # Sub-chunk only if an individual sentence exceeds API safe length (~350 chars)
        sub_chunks: List[str] = []
        if len(unit_text) < 350:
            sub_chunks = [unit_text]
        else:
            words = unit_text.split()
            cur = ""
            for w in words:
                if len(cur) + len(w) + 1 < 350:
                    cur = f"{cur} {w}".strip() if cur else w
                else:
                    if cur:
                        sub_chunks.append(cur)
                    cur = w
            if cur:
                sub_chunks.append(cur)

        unit_audio_parts: List[np.ndarray] = []
        for chunk in sub_chunks:
            payload = {
                "text": chunk,
                "language": lang_code,
                "voice": voice_name,
                "model": gnani_model,
                "speed": float(gnani_cfg.get("speed", 1.0)),
                "audio_config": {
                    "sample_rate": sample_rate,
                    "num_channels": 1,
                    "sample_width": 2,
                    "encoding": "linear_pcm",
                    "container": "wav",
                },
            }

            success_chunk = False
            for attempt in range(3):
                try:
                    resp = requests.post(api_url, json=payload, headers=headers, timeout=25)
                    if resp.status_code == 200:
                        content = resp.content
                        if content.startswith(b"RIFF"):
                            data, sr = sf.read(io.BytesIO(content))
                            actual_sr = int(sr)
                            unit_audio_parts.append(np.asarray(data, dtype=np.float32))
                            success_chunk = True
                            break
                        else:
                            data_json = resp.json()
                            b64_audio = data_json.get("audioContent") or data_json.get("audio") or data_json.get("data")
                            if b64_audio:
                                raw_wav = base64.b64decode(b64_audio)
                                data, sr = sf.read(io.BytesIO(raw_wav))
                                actual_sr = int(sr)
                                unit_audio_parts.append(np.asarray(data, dtype=np.float32))
                                success_chunk = True
                                break
                            else:
                                logger.error(f"[Voice] Gnani returned unexpected JSON: {data_json}")
                    else:
                        logger.warning(f"[Voice] Gnani attempt {attempt+1} failed (Status {resp.status_code}): {resp.text[:200]}")
                        time.sleep(2)
                except Exception as e:
                    logger.warning(f"[Voice] Gnani request error on attempt {attempt+1}: {e}")
                    time.sleep(2)

            if not success_chunk:
                logger.error(f"[Voice] Gnani synthesis failed for sentence {s_idx+1}")
                return None

        sent_wav = np.concatenate(unit_audio_parts) if len(unit_audio_parts) > 1 else unit_audio_parts[0]
        sent_start = cur_samples / actual_sr
        speech_segments.append(sent_wav)
        cur_samples += len(sent_wav)
        sent_end = cur_samples / actual_sr
        timings_collected.append({
            "index": s_idx,
            "start": round(sent_start, 3),
            "end": round(sent_end, 3),
        })

        if s_idx < len(unit_list) - 1:
            pause_gap = np.zeros(int(0.15 * actual_sr), dtype=np.float32)
            speech_segments.append(pause_gap)
            cur_samples += len(pause_gap)

    if not speech_segments:
        logger.error("[Voice] Gnani synthesis failed for all sentences.")
        return None

    full_audio = np.concatenate(speech_segments).astype(np.float32)
    peak = float(np.abs(full_audio).max())
    if peak > 0:
        full_audio = full_audio * (0.95 / peak)

    # Append 0.4s trailing digital silence so final syllable never gets cut by encoder/concat
    tail_pad = np.zeros(int(0.40 * actual_sr), dtype=np.float32)
    full_audio = np.concatenate([full_audio, tail_pad]).astype(np.float32)

    if sentence_timings_out is not None:
        sentence_timings_out.clear()
        sentence_timings_out.extend(timings_collected)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(output_path, full_audio, actual_sr)
    logger.info(f"[Voice] Gnani TTS synthesis successful: {output_path} ({len(full_audio) / actual_sr:.2f}s across {len(timings_collected)} sentences)")
    return output_path


def synthesize_kokoro(
    text: str,
    output_path: str,
    voice_id: str = "am_adam",
    speed: float = 1.0,
    lang_code: str = "a",
    config: Optional[Dict[str, Any]] = None,
    sentences: Optional[List[str]] = None,
    sentence_timings_out: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """
    Synthesize text using Kokoro TTS (82M parameter open-weight model).
    Supports: en-us(a), en-gb(b), es(e), fr(f), it(i), ja(j), zh(z), pt-br(p), hi(h).
    Output: WAV, 24000 Hz, Mono, 16-bit PCM.
    """
    global _kokoro_pipeline, _kokoro_model
    import torch
    import soundfile as sf

    if not text or not text.strip():
        logger.error("[Voice] Kokoro: Empty text provided")
        return None

    KOKORO_SAMPLE_RATE = 24000

    try:
        from kokoro import KModel, KPipeline
    except ImportError as e:
        logger.error(f"[Voice] Cannot import kokoro: {e}. Run: pip install 'kokoro>=0.9.4'")
        return None

    try:
        # Detect CUDA
        device = "cuda" if torch.cuda.is_available() else "cpu"
        if device == "cpu":
            print("\n" + "="*80 + "\n[CRITICAL WARNING] CUDA NOT DETECTED! Kokoro TTS will run extremely slowly on the CPU. Check your PyTorch installation.\n" + "="*80 + "\n", flush=True)
            logger.warning("[CRITICAL WARNING] CUDA NOT DETECTED! Kokoro TTS will run extremely slowly on the CPU. Check your PyTorch installation.")

        # Initialize model once (cached globally)
        if _kokoro_model is None:
            logger.info(f"[Voice] Loading Kokoro model on {device}...")
            _kokoro_model = KModel().to(device).eval()

        # Initialize pipeline (recreate if lang_code changed)
        if _kokoro_pipeline is None or getattr(_kokoro_pipeline, '_lang_code', None) != lang_code:
            logger.info(f"[Voice] Initializing Kokoro pipeline for lang_code='{lang_code}' on {device}")
            try:
                _kokoro_pipeline = KPipeline(lang_code=lang_code, model=_kokoro_model, device=device)
            except (ModuleNotFoundError, ImportError):
                logger.warning(f"[WARNING] Missing G2P dependencies for lang_code='{lang_code}'. Falling back to English ('a').")
                lang_code = 'a'
                voice_id = 'am_adam'
                _kokoro_pipeline = KPipeline(lang_code=lang_code, model=_kokoro_model, device=device)
            _kokoro_pipeline._lang_code = lang_code  # Tag for cache invalidation

        # Dynamic speed based on video duration hint from config
        cfg_duration = (config or {}).get("_video_duration_hint", 0)
        if cfg_duration > 0 and speed == 1.0:
            speed = 1.05 if cfg_duration <= 60 else 1.0
            logger.info(f"[Voice] Kokoro dynamic speed: {speed} (video hint: {cfg_duration}s)")

        logger.info(f"[Voice] Kokoro synthesis: voice={voice_id}, speed={speed}, lang={lang_code}, chars={len(text)}")

        # Generate audio chunks (per sentence if sentences supplied, for exact timing alignment)
        audio_chunks = []
        timings_collected = []
        cur_samples = 0

        if sentences and any(s.strip() for s in sentences):
            unit_list = [s.strip() for s in sentences if s and s.strip()]
            for s_idx, sent in enumerate(unit_list):
                sent_parts = []
                for gs, ps, audio in _kokoro_pipeline(sent, voice=voice_id, speed=speed):
                    if audio is not None:
                        if torch.is_tensor(audio):
                            audio = audio.cpu().numpy()
                        elif hasattr(audio, "numpy"):
                            audio = audio.cpu().numpy() if hasattr(audio, "cpu") else audio.numpy()
                        if len(audio) > 0:
                            sent_parts.append(audio)
                if sent_parts:
                    sent_wav = np.concatenate(sent_parts, axis=0)
                    s_start = cur_samples / KOKORO_SAMPLE_RATE
                    audio_chunks.append(sent_wav)
                    cur_samples += len(sent_wav)
                    s_end = cur_samples / KOKORO_SAMPLE_RATE
                    timings_collected.append({"index": s_idx, "start": round(s_start, 3), "end": round(s_end, 3)})
                    if s_idx < len(unit_list) - 1:
                        gap = np.zeros(int(0.15 * KOKORO_SAMPLE_RATE), dtype=np.float32)
                        audio_chunks.append(gap)
                        cur_samples += len(gap)
        else:
            for gs, ps, audio in _kokoro_pipeline(text, voice=voice_id, speed=speed):
                if audio is not None:
                    if torch.is_tensor(audio):
                        audio = audio.cpu().numpy()
                    elif hasattr(audio, "numpy"):
                        audio = audio.cpu().numpy() if hasattr(audio, "cpu") else audio.numpy()
                    
                    if len(audio) > 0:
                        audio_chunks.append(audio)

        if not audio_chunks:
            raise ValueError("Kokoro generated no audio chunks")

        # Concatenate all chunks
        full_audio = np.concatenate(audio_chunks, axis=0).astype(np.float32)

        # Volume normalization (peak normalize to 0.95 to prevent clipping)
        peak = np.abs(full_audio).max()
        if peak > 0:
            full_audio = full_audio * (0.95 / peak)

        # Append 0.40s trailing digital silence to prevent end-of-word clip
        tail_pad = np.zeros(int(0.40 * KOKORO_SAMPLE_RATE), dtype=np.float32)
        full_audio = np.concatenate([full_audio, tail_pad]).astype(np.float32)

        if sentence_timings_out is not None and timings_collected:
            sentence_timings_out.clear()
            sentence_timings_out.extend(timings_collected)

        # Force 16-bit PCM WAV output
        full_audio_16 = (full_audio * 32767).astype(np.int16)

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        sf.write(output_path, full_audio_16, KOKORO_SAMPLE_RATE, subtype='PCM_16')

        duration_secs = len(full_audio) / KOKORO_SAMPLE_RATE
        logger.info(f"[Voice] Kokoro synthesis complete: {duration_secs:.1f}s -> {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"[Voice] Kokoro synthesis failed: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return None

def synthesize_speech(
    text: str,
    output_path: str,
    speaker_id: int = 0,
    speed: float = 1.0,
    language: str = "en",
    config: Optional[Dict[str, Any]] = None,
    max_retries: int = 3,
    sentences: Optional[List[str]] = None,
    sentence_timings_out: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """
    Synthesize text to speech and save as WAV file.
    
    Args:
        text: Text to synthesize
        output_path: Path to save WAV file
        speaker_id: Speaker ID (unused)
        speed: Speech speed multiplier
        language: "en" for English, "te" for Telugu
        config: Optional config dict
        max_retries: Number of retry attempts
        
    Returns:
        Path to saved WAV file, or None on failure
    """
    if not text or not text.strip():
        logger.error("[Voice] Empty text provided")
        return None

    if config is None:
        config = {}
    
    voice_cfg = config.get("voice", {})
    language = voice_cfg.get("language", language)
    lang = language
    
    if language in INDIC_REGIONAL_LANGS:
        lang_cfg = voice_cfg.get("telugu", {})
    else:
        lang_cfg = voice_cfg.get("english", {})
        
    speed = lang_cfg.get("speed", speed)
    raw_engine = lang_cfg.get("engine") or voice_cfg.get("engine")
    try:
        engine = resolve_tts_engine(language, raw_engine)
    except ValueError as ve:
        print(f"\n[FATAL ERROR] {ve}\n", file=sys.stderr)
        logger.error(f"[Voice] {ve}")
        return None

    _ensure_model_dirs()
    
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)

    for attempt in range(1, max_retries + 1):
        logger.info(f"[Voice] Attempt {attempt}/{max_retries} - Synthesizing {len(text)} chars with {engine}")

        try:
            if engine == "kokoro":
                kokoro_cfg = voice_cfg.get("kokoro", {})
                kokoro_voice = kokoro_cfg.get("voice_id", "af_heart")
                kokoro_lang = kokoro_cfg.get("lang_code", "a")
                kokoro_speed = kokoro_cfg.get("speed", speed)
                
                res = synthesize_kokoro(
                    text=text,
                    output_path=output_path,
                    voice_id=kokoro_voice,
                    speed=kokoro_speed,
                    lang_code=kokoro_lang,
                    config=config,
                    sentences=sentences,
                    sentence_timings_out=sentence_timings_out,
                )
                if res:
                    return res
                raise Exception("Kokoro TTS synthesis returned None")

            if engine == "local":
                indic_cfg = voice_cfg.get("indic", {})
                indic_lang = indic_cfg.get("language", "Telugu" if language == "te" else language)
                indic_speaker = indic_cfg.get("speaker", "Prakash")
                indic_vibe = indic_cfg.get("vibe", "1")
                
                res = synthesize_indic_tts(
                    text=text,
                    language=indic_lang,
                    speaker=indic_speaker,
                    vibe_profile=indic_vibe,
                    output_path=output_path,
                )
                if res:
                    return res
                raise Exception("Indic TTS synthesis returned None")

            if engine == "api":
                gnani_cfg = voice_cfg.get("gnani", {})
                gnani_lang = gnani_cfg.get("lang_code", f"{language}-IN")
                gnani_speaker = gnani_cfg.get("speaker", "Prakash")
                api_key = os.environ.get("GNANI_API_KEY") or gnani_cfg.get("api_key", "")
                access_key = os.environ.get("GNANI_ACCESS_KEY") or gnani_cfg.get("access_key", "")
                if not api_key and not access_key:
                    logger.error("[Voice] Gnani API selected (--tts api), but GNANI_API_KEY / GNANI_ACCESS_KEY are empty in .env.")
                    return None
                res = synthesize_gnani_tts(
                    text=text,
                    output_path=output_path,
                    language=gnani_lang,
                    speaker=gnani_speaker,
                    config=config,
                    sentences=sentences,
                    sentence_timings_out=sentence_timings_out,
                )
                if res:
                    return res
                raise Exception("Gnani TTS synthesis returned None")

        except ValueError as ve:
            print(f"\n[FATAL ERROR] {ve}\n", file=sys.stderr)
            logger.error(f"[Voice] {ve}")
            return None
        except Exception as e:
            logger.warning(f"[Voice] Attempt {attempt} failed: {e}")
            import traceback
            logger.warning(traceback.format_exc())
            
        if attempt < max_retries:
            logger.info(f"[Voice] Retrying in {2 ** attempt}s...")
            time.sleep(2 ** attempt)
            
    logger.error("[Voice] Failed after 3 attempts")
    return None


def get_audio_duration(wav_path: str) -> float:
    """Get duration of a WAV file in seconds."""
    try:
        from scipy.io import wavfile
        sample_rate, data = wavfile.read(wav_path)
        return len(data) / sample_rate
    except Exception as e:
        logger.error(f"[Voice] Error reading WAV: {e}")
        return 0.0


def split_text_to_sentences(text: str) -> list:
    """
    Split text into conceptual segments of 6 to 12 words each,
    deleting punctuation-based sentence splitting.
    """
    words = text.strip().split()
    if not words:
        return []
        
    segments = []
    i = 0
    total_words = len(words)
    
    while i < total_words:
        remaining = total_words - i
        if remaining <= 12:
            chunk_size = remaining
        elif remaining < 12 + 6:
            chunk_size = remaining // 2
        else:
            chunk_size = 9  # target 9 words per segment
            
        segment = " ".join(words[i : i + chunk_size])
        segments.append(segment)
        i += chunk_size
        
    return segments


def estimate_sentence_timings(sentences: list, total_duration: float) -> list:
    """
    Estimate start/end times for each sentence based on word count.
    
    Returns:
        List of (sentence, start_time, end_time) tuples
    """
    total_words = sum(len(s.split()) for s in sentences)
    if total_words == 0:
        return []
    
    timings = []
    current_time = 0.0
    
    for sentence in sentences:
        word_count = len(sentence.split())
        sentence_duration = (word_count / total_words) * total_duration
        
        timings.append({
            "text": sentence,
            "start": round(current_time, 3),
            "end": round(current_time + sentence_duration, 3),
            "words": sentence.split(),
        })
        current_time += sentence_duration
    
    return timings
