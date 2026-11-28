"""
src/director_4act.py
====================
Phase 2: 4-Act Macro-to-Micro Script & Palette Director for Pipeline 2 Style B.
Generates a topic-specific `blueprint.json` enforcing:
  - Act 1 — Macro Context (~12-15% runtime, real environment + strong 2s hook)
  - Act 2 — Transition / Dive-In (~12-15% runtime, X-ray fade / cutaway push-in)
  - Act 3 — Micro Mechanism (~45-55% runtime, internal physics/electronics animated)
  - Act 4 — Consequence / Climax (~20-25% runtime, pullback + camera shake + payoff)
  - Target total script length: ~85-115 words (~35-45s spoken audio)
  - Custom topic hex color palette (world, key, rim, accent, danger)
"""

import os
import re
import json
import time
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

logger = logging.getLogger("director_4act")
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _call_llm_json(
    system_prompt: str,
    user_prompt: str,
    config: Optional[Dict[str, Any]] = None,
    temperature: float = 0.45,
) -> str:
    """Invoke Gemini API (or local GGUF fallback) and return raw text response."""
    cfg = config or {}
    script_cfg = cfg.get("script", {})
    llm_mode = str(script_cfg.get("llm_mode", "api")).lower()

    if llm_mode == "api":
        api_cfg = script_cfg.get("api", {})
        api_key = (api_cfg.get("api_key") or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
        model_name = api_cfg.get("model_name", "gemini-3.5-flash-lite")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY missing in .env or config.yaml")

        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        gen_cfg = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
            response_mime_type="application/json",
        )
        last_err = None
        for attempt in range(4):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=gen_cfg,
                )
                txt = (resp.text or "").strip()
                if txt:
                    return txt
            except Exception as e:
                last_err = e
                logger.warning(f"[Director4Act] Gemini attempt {attempt + 1}/4 error: {e}")
                time.sleep(3)
        raise RuntimeError(f"Gemini 4-Act Director failed: {last_err}")

    # Local fallback via llama-cpp-python / Ollama / OpenAI-compat local
    from openai import OpenAI
    api_cfg = script_cfg.get("api", {})
    client = OpenAI(
        base_url=api_cfg.get("base_url", "http://127.0.0.1:11434/v1"),
        api_key=api_cfg.get("api_key") or os.environ.get("GEMINI_API_KEY") or "local",
    )
    resp = client.chat.completions.create(
        model=api_cfg.get("model_name", "gemini-3.5-flash-lite"),
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
    )
    return (resp.choices[0].message.content or "").strip()


def _extract_json_block(raw: str) -> Dict[str, Any]:
    txt = raw.strip()
    if txt.startswith("```"):
        txt = re.sub(r"^```(?:json)?\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", txt, re.DOTALL)
        if not m:
            raise ValueError(f"Could not locate JSON object in Director output:\n{raw[:400]}")
        return json.loads(m.group(0))


def _normalize_hex(val: Any, fallback: str) -> str:
    s = str(val or "").strip()
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", s):
        return s.upper()
    if re.fullmatch(r"[0-9A-Fa-f]{6}", s):
        return "#" + s.upper()
    return fallback


def _split_script_into_4_acts(script_text: str) -> List[str]:
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", script_text.strip()) if s.strip()]
    if len(sents) < 4:
        words = script_text.split()
        n = max(1, len(words))
        q1 = max(1, int(n * 0.16))
        q2 = max(q1 + 1, int(n * 0.32))
        q3 = max(q2 + 1, int(n * 0.78))
        return [
            " ".join(words[:q1]),
            " ".join(words[q1:q2]),
            " ".join(words[q2:q3]),
            " ".join(words[q3:]),
        ]
    a1 = sents[0]
    a2 = sents[1]
    rem = sents[2:]
    split_idx = max(1, len(rem) - 1) if len(rem) <= 2 else max(1, int(round(len(rem) * 0.68)))
    a3 = " ".join(rem[:split_idx])
    a4 = " ".join(rem[split_idx:]) if split_idx < len(rem) else rem[-1]
    return [a1, a2, a3, a4]


def direct_4act_blueprint(
    topic: str,
    slug: str,
    output_json_path: Optional[Path] = None,
    config: Optional[Dict[str, Any]] = None,
    script_override: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Generate a 4-Act Macro-to-Micro cinematic blueprint with topic-driven hex palette,
    85-115 words total narration, per-act 3D visual staging, and earshot SFX cues.
    """
    system_prompt = (
        "You are an elite 3D science/engineering documentary film director for vertical 9:16 shorts.\n"
        "Output ONLY valid JSON matching the exact schema below.\n\n"
        "REQUIREMENTS:\n"
        "1. Structure the explainer into EXACTLY 4 Acts telling a continuous visual story from real-world macro to micro physics and back to real-world consequence:\n"
        "   - Act 1 (role='macro', ~12-15% runtime): Real-world everyday object in a real environment + immediate 2-second hook. Zero slow intros. ~14-18 words.\n"
        "   - Act 2 (role='dive', ~12-15% runtime): Camera pushes physically through outer shell (X-ray fade / cutaway reveal) straight into hidden internals. ~14-18 words.\n"
        "   - Act 3 (role='micro', ~45-55% runtime): Core internal physics/chemistry/electronics animated dramatically with emissive energy & motion. ~42-55 words.\n"
        "   - Act 4 (role='climax', ~20-25% runtime): Camera pulls back showing real-world consequence/climax (venting, takeoff, thrust, failure, or payoff) with subtle camera shake and punchy closing line. ~18-24 words.\n"
        "2. TOTAL spoken word count across all 4 acts MUST be strictly between 85 and 115 words (for 35-45s narration). Do NOT use markdown or labels inside narration_en.\n"
        "3. Design a rich, topic-specific dark cinematic hex color palette (NO dull grey CAD default):\n"
        "   - world: dark rich tinted studio background (#RRGGBB, deep dark hue appropriate to topic)\n"
        "   - key: main cinematic key light hex\n"
        "   - rim: high-contrast separation rim light hex\n"
        "   - accent: secondary energetic highlight hex\n"
        "   - danger: warning/heat/energy climax hex\n"
        "4. Include per-act `sfx_cues` using only valid earshot kinds: 'whoosh', 'click', 'pop', 'ding'.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        '  "topic": "string",\n'
        '  "title_hook": "short 3-5 word cinematic title",\n'
        '  "palette": {"world": "#0A101D", "key": "#FFE8C8", "rim": "#38BDF8", "accent": "#22C55E", "danger": "#FF4500"},\n'
        '  "acts": [\n'
        "    {\n"
        '      "act_number": 1,\n'
        '      "role": "macro",\n'
        '      "label": "Act 1 Macro",\n'
        '      "narration_en": "spoken English sentences for Act 1",\n'
        '      "visual_brief": "exact 3D scene elements, environment surface, materials, and motion for Act 1",\n'
        '      "camera_hint": "macro real-world angle & focal target",\n'
        '      "sfx_cues": [{"offset": "start", "kind": "whoosh"}]\n'
        "    },\n"
        '    {"act_number": 2, "role": "dive", "label": "Act 2 Dive-In", ...},\n'
        '    {"act_number": 3, "role": "micro", "label": "Act 3 Micro", ...},\n'
        '    {"act_number": 4, "role": "climax", "label": "Act 4 Climax", ...}\n'
        "  ]\n"
        "}"
    )

    override_note = ""
    override_acts = None
    if script_override and script_override.strip():
        override_acts = _split_script_into_4_acts(script_override.strip())
        override_note = (
            "\n\nUSER PROVIDED SCRIPT (use these EXACT 4 narration_en texts verbatim for Acts 1..4):\n"
            + "\n".join(f"Act {i+1}: {txt}" for i, txt in enumerate(override_acts))
        )

    user_prompt = f"Topic: {topic}{override_note}\n\nGenerate the 4-Act cinematic blueprint JSON now."

    blueprint: Dict[str, Any] = {}
    for attempt in range(3):
        raw = _call_llm_json(system_prompt, user_prompt, config=config, temperature=0.4)
        parsed = _extract_json_block(raw)
        acts = parsed.get("acts") or []
        if len(acts) != 4:
            user_prompt = f"Topic: {topic}\nPrevious response had {len(acts)} acts; you MUST output EXACTLY 4 acts totaling 85-115 words."
            continue

        if override_acts:
            for idx, txt in enumerate(override_acts):
                acts[idx]["narration_en"] = txt

        total_words = sum(len(str(a.get("narration_en", "")).split()) for a in acts)
        if not override_acts and not (78 <= total_words <= 125) and attempt < 2:
            logger.info(f"[Director4Act] Total words {total_words} outside 85-115 target; tightening (attempt {attempt + 1}/3)...")
            user_prompt = (
                f"Topic: {topic}\n"
                f"Previous total narration was {total_words} words. Adjust ONLY narration_en across the 4 acts "
                f"so the TOTAL word count is strictly between 90 and 110 words while keeping all 4 acts and strong visual briefs."
            )
            continue

        blueprint = parsed
        break

    if not blueprint or len(blueprint.get("acts", [])) != 4:
        raise RuntimeError(f"Director failed to produce a valid 4-act blueprint for '{topic}'")

    pal = blueprint.get("palette") or {}
    blueprint["topic"] = topic
    blueprint["slug"] = slug
    blueprint["palette"] = {
        "world": _normalize_hex(pal.get("world"), "#090E1A"),
        "key": _normalize_hex(pal.get("key"), "#FFEAD2"),
        "rim": _normalize_hex(pal.get("rim"), "#38BDF8"),
        "accent": _normalize_hex(pal.get("accent"), "#10B981"),
        "danger": _normalize_hex(pal.get("danger"), "#FF4500"),
    }

    roles = [("macro", "Act 1 Macro"), ("dive", "Act 2 Dive-In"), ("micro", "Act 3 Micro"), ("climax", "Act 4 Climax")]
    clean_acts = []
    for idx, act in enumerate(blueprint["acts"][:4]):
        role, label = roles[idx]
        narration = re.sub(r"\*\*|__|##|\[.*?\]", "", str(act.get("narration_en", ""))).strip()
        cues = act.get("sfx_cues") or [{"offset": "start", "kind": ["whoosh", "click", "pop", "ding"][idx]}]
        valid_cues = []
        for c in cues:
            kind = str(c.get("kind", "click")).lower()
            if kind not in ("whoosh", "click", "pop", "ding"):
                kind = "click"
            valid_cues.append({"offset": str(c.get("offset", "start")).lower(), "kind": kind})
        clean_acts.append({
            "act_number": idx + 1,
            "role": role,
            "label": label,
            "narration_en": narration,
            "word_count": len(narration.split()),
            "visual_brief": str(act.get("visual_brief", "")).strip(),
            "camera_hint": str(act.get("camera_hint", label)).strip(),
            "sfx_cues": valid_cues,
        })

    blueprint["acts"] = clean_acts
    blueprint["total_words"] = sum(a["word_count"] for a in clean_acts)

    if output_json_path:
        output_json_path.parent.mkdir(parents=True, exist_ok=True)
        output_json_path.write_text(json.dumps(blueprint, indent=2, ensure_ascii=False), encoding="utf-8")
        logger.info(f"[Director4Act] Blueprint saved: {output_json_path} ({blueprint['total_words']} words, palette={blueprint['palette']})")

    return blueprint
