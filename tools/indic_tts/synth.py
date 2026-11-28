#!/usr/bin/env python3
"""
Isolated worker for AI4Bharat Indic-Parler-TTS.
Executed via tools/indic_tts/.venv/bin/python from src/tts.py so parler-tts
and its transformers version stay completely isolated from the main ./venv.
"""

import argparse
import os
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from transformers import AutoTokenizer
from parler_tts import ParlerTTSForConditionalGeneration

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_hf_token_from_env() -> None:
    """Populate HF_TOKEN / HUGGING_FACE_HUB_TOKEN from repo .env if present."""
    if os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN"):
        return
    env_file = PROJECT_ROOT / ".env"
    if not env_file.exists():
        return
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN") and v:
                os.environ.setdefault(k, v)
    except Exception:
        pass

VIBE_PROFILES = {
    "1": "{speaker}'s voice is clear, with a normal pace and a balanced pitch, delivered in a very clear audio recording, close-sounding, with absolutely no background noise.",
    "2": "{speaker}'s voice is highly expressive, with a slightly higher pitch and a fast-paced delivery, captured in a very clear audio recording close up with no background noise.",
    "3": "{speaker}'s voice is slightly slower in delivery and carries a neutral, monotone yet reassuring tone. The recording is clear, close up, with minimal background ambient noise.",
}

SPEAKER_PROFILES = {
    "Prakash": "{speaker}'s voice is clear, expressive, and natural with a normal pace and balanced pitch, recorded in high studio quality with no background noise.",
    "Lalitha": "{speaker}'s voice is clear, warm, friendly, and expressive with a clear pace and pleasant pitch, recorded in high studio quality with no background noise.",
    "Kiran": "{speaker}'s voice is energetic, confident, crisp, and clear with a slightly fast pace, recorded in high quality with no background noise.",
}


def _split_chunks(text: str, max_chars: int = 300) -> list[str]:
    text = text.strip()
    if len(text) <= max_chars:
        return [text] if text else []
    sentences = re.split(r"(?<=[।\.!?])\s+", text)
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        if len(current) + len(sentence) + 1 <= max_chars:
            current = f"{current} {sentence}".strip() if current else sentence
        else:
            if current:
                chunks.append(current)
            if len(sentence) <= max_chars:
                current = sentence
            else:
                for idx in range(0, len(sentence), max_chars):
                    part = sentence[idx : idx + max_chars].strip()
                    if part:
                        chunks.append(part)
                current = ""
    if current:
        chunks.append(current)
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description="Isolated Indic-Parler-TTS synthesis worker")
    parser.add_argument("--text", required=True, help="Text to synthesize")
    parser.add_argument("--output", required=True, help="Output WAV path")
    parser.add_argument("--lang", default="te", help="Target language code or name (default: te)")
    parser.add_argument("--speaker", default="Prakash", help="Speaker name (default: Prakash)")
    parser.add_argument("--vibe", default="1", help="Vibe profile 1/2/3 (default: 1)")
    parser.add_argument("--description", default=None, help="Optional explicit voice description prompt")
    args = parser.parse_args()

    text = args.text.strip()
    if not text:
        print("[ERROR] Empty text passed to indic_tts/synth.py", file=sys.stderr)
        return 1

    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch_dtype = torch.float16 if device == "cuda" else torch.float32
    model_id = "ai4bharat/indic-parler-tts"

    if args.description:
        description_text = args.description
    elif args.speaker in SPEAKER_PROFILES:
        description_text = SPEAKER_PROFILES[args.speaker].format(speaker=args.speaker)
    else:
        template = VIBE_PROFILES.get(str(args.vibe), VIBE_PROFILES["1"])
        description_text = template.format(speaker=args.speaker)

    _load_hf_token_from_env()
    hf_token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN") or None

    print(f"[IndicTTS] Loading {model_id} on {device} ({torch_dtype}) [lang={args.lang}, speaker={args.speaker}]...")
    try:
        model = ParlerTTSForConditionalGeneration.from_pretrained(model_id, token=hf_token).to(device, dtype=torch_dtype)
        tokenizer = AutoTokenizer.from_pretrained(model_id, token=hf_token)
        desc_tokenizer = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path, token=hf_token)
    except Exception as load_err:
        err_str = str(load_err)
        if "401" in err_str or "GatedRepoError" in type(load_err).__name__ or "gated repo" in err_str.lower():
            print(
                "[ERROR] ai4bharat/indic-parler-tts is a gated HuggingFace repo. "
                "Accept the license at https://huggingface.co/ai4bharat/indic-parler-tts "
                "and set HF_TOKEN in .env (or run huggingface-cli login).",
                file=sys.stderr,
            )
            return 1
        raise

    chunks = _split_chunks(text, max_chars=300)
    if not chunks:
        print("[ERROR] No text chunks produced", file=sys.stderr)
        return 1

    all_audio = []
    desc_enc = desc_tokenizer(description_text, return_tensors="pt")
    input_ids = desc_enc.input_ids.to(device)
    attention_mask = desc_enc.attention_mask.to(device)

    for i, chunk in enumerate(chunks, 1):
        print(f"[IndicTTS] Synthesizing chunk {i}/{len(chunks)} ({len(chunk)} chars)...")
        prompt_enc = tokenizer(chunk, return_tensors="pt")
        prompt_input_ids = prompt_enc.input_ids.to(device)
        prompt_attention_mask = prompt_enc.attention_mask.to(device)

        with torch.no_grad():
            generation = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                prompt_input_ids=prompt_input_ids,
                prompt_attention_mask=prompt_attention_mask,
            )

        audio_arr = generation[0].cpu().to(torch.float32).numpy()
        if len(audio_arr) > 0:
            all_audio.append(audio_arr)

    if not all_audio:
        print("[ERROR] Indic-Parler-TTS generated empty audio", file=sys.stderr)
        return 1

    full_audio = np.concatenate(all_audio).astype(np.float32)
    peak = float(np.abs(full_audio).max())
    if peak > 0:
        full_audio = full_audio * (0.95 / peak)

    sr = int(model.config.sampling_rate)
    tail_pad = np.zeros(int(0.40 * sr), dtype=np.float32)
    full_audio = np.concatenate([full_audio, tail_pad]).astype(np.float32)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_path), full_audio, sr)
    print(f"[IndicTTS] Saved WAV -> {out_path} ({len(full_audio) / sr:.2f}s @ {sr} Hz)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
