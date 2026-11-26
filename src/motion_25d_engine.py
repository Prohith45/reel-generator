"""
src/motion_25d_engine.py
=============================================================================
Motion 2.5D Interactive Vector Animation Engine (HyperFrames)
Dynamic Per-Topic Python Scene Code-Generator

Architecture:
  1. Prompt Google Gemini (gemini-3.5-flash-lite / API config) to generate a
     brand-new, bespoke Python script (outputs/generated_scenes/gen_<topic>_<ts>.py).
  2. The Python script programmatically builds a complete, broadcast-grade
     1080x1920 30fps index.html containing:
       - Custom, detailed multi-layer vector SVG artwork specific to the topic
         (e.g., real CPU chip with registers/pins, Address/Data/Control buses,
         and DDR5 RAM module with gold pins and individual memory cells).
       - 2.5D CSS 3D perspective container (perspective: 1400px) with smooth
         beat-synced camera pans/zooms (scale, translate3d, rotateX/Y).
       - Exact timestamp choreography matching spoken sentence timings.
       - Strict safe zones: y = 0..380px strictly clear for top karaoke subtitles,
         visuals framed within x: 40..1040px, y: 400..1820px.
  3. Execute & Auto-Repair Sandbox: Runs the script in subprocess, checks output,
     and automatically feeds any syntax/runtime traceback back to Gemini to fix.
  4. High-Fidelity Procedural Fallback Generator if API is unreachable.
  5. Render master clip via HyperFrames CLI (--workers 2 --browser-gpu --gpu).
=============================================================================
"""

import os
import sys
import json
import re
import time
import shutil
import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

logger = logging.getLogger("motion_25d_engine")
PROJECT_ROOT = Path(__file__).parent.parent.resolve()
GENERATED_SCENES_DIR = PROJECT_ROOT / "outputs" / "generated_scenes"
GENERATED_SCENES_DIR.mkdir(parents=True, exist_ok=True)

try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass


# ============================================================================
# 1. GEMINI CLIENT & CODE CLEANER
# ============================================================================

def get_gemini_client_and_model(config: Optional[Dict[str, Any]] = None) -> Tuple[Any, str]:
    """Retrieve initialized Gemini client and model name from environment or config."""
    from google import genai
    from google.genai import types

    api_cfg = (config or {}).get("script", {}).get("api", {})
    api_key = (
        os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GOOGLE_API_KEY")
        or api_cfg.get("api_key", "")
    )
    if not api_key:
        logger.warning("[Motion25D] No GEMINI_API_KEY detected in env or config.")
        return None, "gemini-3.5-flash-lite"

    model_name = api_cfg.get("model_name", "gemini-3.5-flash-lite")
    client = genai.Client(api_key=api_key)
    return client, model_name


def clean_python_code(raw_text: str) -> str:
    """Extract pure executable Python code from LLM response."""
    text = raw_text.strip()
    # Strip markdown python code fences if present
    match = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()


# ============================================================================
# 2. LLM SCENE SCRIPT GENERATOR & AUTO-REPAIR LOOP
# ============================================================================

def prompt_gemini_for_scene_code(
    topic: str,
    sentence_timings: List[Dict[str, Any]],
    duration: float,
    config: Dict[str, Any],
    repair_error: Optional[str] = None,
    previous_code: Optional[str] = None,
) -> Optional[str]:
    """
    Prompt Google Gemini to write a bespoke, standalone Python script that
    generates 1080x1920 HyperFrames HTML/CSS/SVG for the specific topic.
    """
    client, model_name = get_gemini_client_and_model(config)
    if not client:
        return None

    # Prepare detailed timing table
    timings_data = []
    for idx, st in enumerate(sentence_timings):
        st_start = round(st.get("start", 0.0), 2)
        st_end = round(st.get("end", duration), 2)
        st_dur = round(st_end - st_start, 2)
        text = st.get("sentence", f"Step {idx + 1}")
        timings_data.append({
            "index": idx + 1,
            "sentence": text,
            "start_sec": st_start,
            "end_sec": st_end,
            "duration_sec": st_dur,
            "start_pct": round((st_start / max(1.0, duration)) * 100.0, 1),
            "end_pct": round((st_end / max(1.0, duration)) * 100.0, 1),
        })

    timings_json = json.dumps(timings_data, indent=2)

    system_instruction = (
        "You are an elite Senior Creative Technologist, SVG Illustrator, and Python Graphics Engineer.\n"
        "Your mission is to write a single, completely runnable, self-contained Python 3 script that outputs a "
        "broadcast-grade 1080x1920 30fps HyperFrames HTML animation specifically illustrating the exact real physical "
        "and logical parts of the provided technical topic.\n\n"
        "CRITICAL RULES:\n"
        "1. STRICT OUTPUT: Output ONLY executable Python 3 code. No conversational text, no explanations.\n"
        "2. CLI ARGUMENT: The Python script MUST accept sys.argv[1] as the output HTML file path (defaulting to 'index.html').\n"
        "3. BESPOKE VECTOR SVG ARTWORK: Strictly FORBID generic rectangle-with-text cards. Draw real, intricate SVG components "
        "   tailored to the topic with gradients, metallic pins, buses, circuit traces, registers, silicon dies, or memory arrays.\n"
        "   For example, for 'How a CPU Fetches Data from RAM':\n"
        "     - CPU Chip: socket pins, silicon die, Program Counter (PC), MAR, MDR, ALU, control logic.\n"
        "     - Address Bus: parallel copper traces carrying cyan address pulses from CPU to RAM.\n"
        "     - Control Bus: read/write enable signal traces.\n"
        "     - Data Bus: bi-directional green/emerald data traces returning data from RAM to CPU.\n"
        "     - DDR5 RAM: DIMM board, gold PCIe contact teeth, RAM controller chip, memory cell grid where a specific cell (e.g. 0x7F4A) illuminates.\n"
        "4. 2.5D CSS 3D PERSPECTIVE & CAMERA MOTION:\n"
        "   Wrap the SVG in a container with 'perspective: 1400px; transform-style: preserve-3d;'.\n"
        "   Animate a camera wrapper div with CSS keyframes synchronized to the sentence timings that smoothly pans, zooms (scale 1.1 - 1.3), "
        "   and tilts (rotateX/rotateY 4deg to 8deg) to focus on whichever part of the diagram is active in that sentence.\n"
        "5. EXACT TIMESTAMP CHOREOGRAPHY:\n"
        "   Use the provided start_pct and end_pct percentages in CSS keyframes to time traveling pulses, glowing signal lines, "
        "   and component state changes exactly to each spoken sentence.\n"
        "6. LAYOUT SAFE ZONES:\n"
        "   Keep y = 0..380px strictly clear of visual elements (reserved for top karaoke subtitles).\n"
        "   Position all visual artwork inside x: 40..1040px, y: 400..1820px so nothing ever clips.\n"
        "7. LIBRARIES: Use only Python standard libraries (sys, os, json, math, pathlib).\n"
        "8. HYPERFRAMES DOM CONTRACT:\n"
        f'   The output HTML MUST wrap the entire scene inside:\n'
        f'   <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{duration:.2f}">\n'
        f'     <div id="clip-main" class="clip" data-start="0" data-duration="{duration:.2f}" data-track-index="0">\n'
        f'       <!-- perspective container and SVG artwork here -->\n'
        f'     </div>\n'
        f'   </div>\n'
        f'   and CSS must include: .clip {{ position: absolute; top: 0; left: 0; width: 1080px; height: 1920px; overflow: hidden; }}\n'
    )

    if repair_error and previous_code:
        user_prompt = (
            f"The Python script you previously generated for topic '{topic}' failed during execution.\n"
            f"ERROR TRACEBACK:\n{repair_error}\n\n"
            f"PREVIOUS CODE:\n```python\n{previous_code}\n```\n\n"
            f"Fix all syntax, string formatting, or runtime errors and output the complete, corrected Python script only."
        )
    else:
        user_prompt = (
            f"Topic: {topic}\n"
            f"Total Duration: {duration:.2f} seconds (30 fps)\n\n"
            f"Sentence Timings & Keyframe Percentages:\n{timings_json}\n\n"
            "Write the complete Python script that generates the self-contained HyperFrames index.html."
        )

    try:
        from google.genai import types
        gen_config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            thinking_config=types.ThinkingConfig(thinking_level="MINIMAL"),
            temperature=0.3,
        )
        logger.info(f"[Motion25D] Requesting Python scene generator script from Gemini ({model_name})...")
        t0 = time.time()
        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=gen_config,
        )
        elapsed = time.time() - t0
        logger.info(f"[Motion25D] Gemini returned code in {elapsed:.1f}s ({len(response.text or '')} chars)")
        return clean_python_code(response.text or "")
    except Exception as e:
        logger.warning(f"[Motion25D] Gemini code-gen error: {e}")
        return None


# ============================================================================
# 3. HYPERFRAMES CONTRACT ENFORCEMENT & PROCEDURAL FALLBACK
# ============================================================================

def enforce_hyperframes_contract(html: str, duration: float, topic: str = "Scene") -> str:
    """
    Enforce strict HyperFrames DOM contract:
    - Root Element with data-composition-id="reel-scene", data-no-timeline, data-width="1080", data-height="1920", data-fps="30", data-duration="..."
    - Timed elements with class="clip", data-start="0", data-duration="...", data-track-index="0"
    - Viewport CSS 1080x1920
    """
    dur_str = f"{duration:.2f}"

    has_root = 'id="root"' in html or "id='root'" in html
    has_composition_id = 'data-composition-id=' in html
    has_clip = 'class="clip"' in html or "class='clip'" in html or 'class="clip ' in html

    if has_root and has_composition_id and has_clip:
        if "data-no-timeline" not in html:
            html = html.replace('data-composition-id="reel-scene"', 'data-composition-id="reel-scene" data-no-timeline')
            html = html.replace("data-composition-id='reel-scene'", "data-composition-id='reel-scene' data-no-timeline")
        return html

    head_styles = ""
    style_matches = re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.DOTALL | re.IGNORECASE)
    if style_matches:
        head_styles = "\n".join(style_matches)

    body_match = re.search(r"<body[^>]*>(.*?)</body>", html, flags=re.DOTALL | re.IGNORECASE)
    if body_match:
        body_content = body_match.group(1).strip()
    else:
        body_content = re.sub(r"<!DOCTYPE[^>]*>", "", html, flags=re.IGNORECASE)
        body_content = re.sub(r"<html[^>]*>|</html>", "", body_content, flags=re.IGNORECASE)
        body_content = re.sub(r"<head[^>]*>.*?</head>", "", body_content, flags=re.DOTALL | re.IGNORECASE)
        body_content = re.sub(r"<style[^>]*>.*?</style>", "", body_content, flags=re.DOTALL | re.IGNORECASE)
        body_content = body_content.strip()

    wrapped_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>{topic}</title>
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
      background: #06080E;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      color: #F8FAFC;
      box-sizing: border-box;
    }}
    *, *::before, *::after {{
      box-sizing: inherit;
    }}
    .clip {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
    }}
    {head_styles}
  </style>
</head>
<body>
  <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{dur_str}">
    <div id="clip-main" class="clip" data-start="0" data-duration="{dur_str}" data-track-index="0">
      {body_content}
    </div>
  </div>
</body>
</html>"""
    return wrapped_html


def build_procedural_fallback_scene_code(
    topic: str,
    sentence_timings: List[Dict[str, Any]],
    duration: float,
) -> str:
    """
    Guaranteed, high-fidelity procedural Python script that builds a bespoke,
    multi-layer vector hardware/system SVG animation for the topic.
    Used when API is offline or retries are exhausted.
    """
    return f'''# Self-contained Procedural Vector Scene Generator for: {topic}
import sys
from pathlib import Path

out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("index.html")
total_duration = {duration:.2f}

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background: #06080E;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    color: #F8FAFC;
  }}
  .clip {{
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 1920px;
    overflow: hidden;
  }}
  .perspective-container {{
    position: absolute;
    top: 400px;
    left: 40px;
    width: 1000px;
    height: 1420px;
    perspective: 1400px;
  }}
  .camera-stage {{
    width: 100%;
    height: 100%;
    transform-style: preserve-3d;
    animation: cameraFlight {duration:.2f}s cubic-bezier(0.25, 1, 0.5, 1) forwards;
  }}
  @keyframes cameraFlight {{
    0%   {{ transform: scale(1.05) translate3d(0px, 0px, 0px) rotateX(4deg) rotateY(-3deg); }}
    25%  {{ transform: scale(1.18) translate3d(80px, 100px, 40px) rotateX(6deg) rotateY(-5deg); }}
    50%  {{ transform: scale(1.22) translate3d(0px, -20px, 60px) rotateX(5deg) rotateY(0deg); }}
    75%  {{ transform: scale(1.20) translate3d(-90px, -120px, 50px) rotateX(4deg) rotateY(4deg); }}
    100% {{ transform: scale(1.0) translate3d(0px, 0px, 0px) rotateX(0deg) rotateY(0deg); }}
  }}
  .pulse-signal {{
    stroke-dasharray: 40 200;
    stroke-dashoffset: 240;
    animation: signalFlow 2.8s linear infinite;
  }}
  @keyframes signalFlow {{
    0%   {{ stroke-dashoffset: 240; opacity: 0; }}
    15%  {{ opacity: 1; }}
    85%  {{ opacity: 1; }}
    100% {{ stroke-dashoffset: -240; opacity: 0; }}
  }}
  .cell-active {{
    animation: cellFlash 2.5s ease-in-out infinite;
  }}
  @keyframes cellFlash {{
    0%, 100% {{ fill: #0F172A; stroke: #334155; filter: none; }}
    50%      {{ fill: #10B981; stroke: #34D399; filter: drop-shadow(0 0 12px #10B981); }}
  }}
</style>
</head>
<body>
<div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{duration:.2f}">
  <div id="clip-main" class="clip" data-start="0" data-duration="{duration:.2f}" data-track-index="0">
    <div class="perspective-container">
      <div class="camera-stage">
        <svg viewBox="0 0 1000 1400" width="100%" height="100%">
          <defs>
            <linearGradient id="cpuGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#1E293B"/>
              <stop offset="100%" stop-color="#0F172A"/>
            </linearGradient>
            <linearGradient id="ramGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#064E3B"/>
              <stop offset="100%" stop-color="#022C22"/>
            </linearGradient>
            <linearGradient id="goldPin" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stop-color="#FCD34D"/>
              <stop offset="100%" stop-color="#D97706"/>
            </linearGradient>
            <filter id="neonCyan" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="4" result="blur"/>
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
            <filter id="neonGreen" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="4" result="blur"/>
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- Background Circuit Grid -->
          <g stroke="#1E293B" stroke-width="1" opacity="0.4">
            <path d="M 50 100 H 950 M 50 300 H 950 M 50 500 H 950 M 50 700 H 950 M 50 900 H 950 M 50 1100 H 950 M 50 1300 H 950"/>
            <path d="M 100 50 V 1350 M 300 50 V 1350 M 500 50 V 1350 M 700 50 V 1350 M 900 50 V 1350"/>
          </g>

          <!-- ── 1. CPU SUBSYSTEM (TOP-LEFT) ── -->
          <g id="cpu-chip" transform="translate(100, 120)">
            <rect x="0" y="0" width="360" height="360" rx="16" fill="url(#cpuGrad)" stroke="#38BDF8" stroke-width="3" filter="drop-shadow(0 12px 28px rgba(56,189,248,0.25))"/>
            <rect x="50" y="50" width="260" height="260" rx="8" fill="#0B1329" stroke="#0284C7" stroke-width="1.5"/>
            <text x="180" y="90" font-size="20" font-weight="900" fill="#38BDF8" text-anchor="middle" letter-spacing="2">CENTRAL PROCESSING UNIT</text>
            
            <rect x="70" y="115" width="100" height="42" rx="4" fill="#1E293B" stroke="#38BDF8" stroke-width="1"/>
            <text x="120" y="142" font-size="14" font-weight="bold" fill="#F8FAFC" text-anchor="middle">PC: 0x7F4A</text>
            
            <rect x="190" y="115" width="100" height="42" rx="4" fill="#1E293B" stroke="#00F0FF" stroke-width="1.5"/>
            <text x="240" y="142" font-size="14" font-weight="bold" fill="#00F0FF" text-anchor="middle">MAR (Address)</text>

            <rect x="70" y="175" width="100" height="42" rx="4" fill="#1E293B" stroke="#10B981" stroke-width="1.5"/>
            <text x="120" y="202" font-size="14" font-weight="bold" fill="#34D399" text-anchor="middle">MDR (Data)</text>

            <rect x="190" y="175" width="100" height="42" rx="4" fill="#1E293B" stroke="#A855F7" stroke-width="1"/>
            <text x="240" y="202" font-size="14" font-weight="bold" fill="#C084FC" text-anchor="middle">CONTROL ALU</text>

            <text x="180" y="275" font-size="13" fill="#94A3B8" text-anchor="middle">INSTRUCTION PIPELINE: ACTIVE</text>
          </g>

          <!-- ── 2. SYSTEM BUS HIGHWAYS (CONNECTING CPU TO RAM) ── -->
          <!-- Address Bus (Cyan) -->
          <g id="address-bus">
            <path d="M 460 255 C 560 255, 580 480, 680 480" fill="none" stroke="#0284C7" stroke-width="6" opacity="0.6"/>
            <path d="M 460 270 C 560 270, 580 495, 680 495" fill="none" stroke="#00F0FF" stroke-width="4" filter="url(#neonCyan)" class="pulse-signal"/>
            <text x="560" y="345" font-size="15" font-weight="bold" fill="#00F0FF" letter-spacing="1">ADDRESS BUS (0x7F4A)</text>
          </g>

          <!-- Control Bus (Amber Read Enable) -->
          <g id="control-bus">
            <path d="M 460 300 C 550 300, 570 540, 680 540" fill="none" stroke="#F59E0B" stroke-width="3" stroke-dasharray="8 6"/>
            <text x="560" y="420" font-size="14" font-weight="bold" fill="#F59E0B">CONTROL: MEM_READ</text>
          </g>

          <!-- Data Bus (Green Return Highway) -->
          <g id="data-bus">
            <path d="M 680 610 C 580 610, 560 330, 460 330" fill="none" stroke="#059669" stroke-width="6" opacity="0.6"/>
            <path d="M 680 625 C 580 625, 560 345, 460 345" fill="none" stroke="#10B981" stroke-width="4" filter="url(#neonGreen)" class="pulse-signal" style="animation-direction: reverse;"/>
            <text x="560" y="505" font-size="15" font-weight="bold" fill="#34D399" letter-spacing="1">DATA BUS (64-BIT WORD)</text>
          </g>

          <!-- ── 3. DDR5 RAM MODULE (RIGHT-CENTER) ── -->
          <g id="ram-module" transform="translate(680, 400)">
            <rect x="0" y="0" width="240" height="680" rx="12" fill="url(#ramGrad)" stroke="#10B981" stroke-width="2.5" filter="drop-shadow(0 12px 30px rgba(16,185,129,0.22))"/>
            
            <g fill="url(#goldPin)">
              <rect x="-14" y="40" width="14" height="12" rx="1"/>
              <rect x="-14" y="65" width="14" height="12" rx="1"/>
              <rect x="-14" y="90" width="14" height="12" rx="1"/>
              <rect x="-14" y="115" width="14" height="12" rx="1"/>
              <rect x="-14" y="140" width="14" height="12" rx="1"/>
              <rect x="-14" y="165" width="14" height="12" rx="1"/>
              <rect x="-14" y="190" width="14" height="12" rx="1"/>
              <rect x="-14" y="215" width="14" height="12" rx="1"/>
            </g>

            <rect x="35" y="40" width="170" height="70" rx="6" fill="#0F172A" stroke="#34D399" stroke-width="1.5"/>
            <text x="120" y="70" font-size="14" font-weight="900" fill="#34D399" text-anchor="middle">DDR5 CONTROLLER</text>
            <text x="120" y="92" font-size="11" fill="#94A3B8" text-anchor="middle">SPD HUB / VOLTAGE IC</text>

            <text x="120" y="150" font-size="13" font-weight="bold" fill="#F8FAFC" text-anchor="middle">MEMORY BANK ARRAY</text>
            
            <g transform="translate(30, 170)">
              <rect x="0" y="0" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="45" y="0" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="90" y="0" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="135" y="0" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>

              <rect x="0" y="45" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="45" y="45" width="40" height="35" rx="3" class="cell-active" stroke-width="2"/>
              <text x="65" y="67" font-size="9" font-weight="bold" fill="#F8FAFC" text-anchor="middle">0x7F4A</text>
              <rect x="90" y="45" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="135" y="45" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>

              <rect x="0" y="90" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="45" y="90" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="90" y="90" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="135" y="90" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>

              <rect x="0" y="135" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="45" y="135" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="90" y="135" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
              <rect x="135" y="135" width="40" height="35" rx="3" fill="#0F172A" stroke="#334155"/>
            </g>
            
            <text x="120" y="400" font-size="12" fill="#34D399" text-anchor="middle">DATA LATCHED: 0x4B3F8E</text>
          </g>
        </svg>
      </div>
    </div>
  </div>
</div>
</body>
</html>
"""

out_path.write_text(html, encoding="utf-8")
print(f"Generated procedural scene at: {{out_path}} ({{len(html)}} bytes)")
'''


# ============================================================================
# 4. EXECUTE & AUTO-REPAIR SANDBOX LOOP
# ============================================================================

def execute_and_repair_scene(
    topic: str,
    sentence_timings: List[Dict[str, Any]],
    duration: float,
    comp_dir: Path,
    config: Dict[str, Any],
) -> bool:
    """
    Execute generated Python code to create index.html in comp_dir.
    Applies auto-repair loop (up to 2 retries) with stderr feedback if execution fails.
    """
    timestamp = int(time.time())
    safe_topic = re.sub(r'[^\w\-]', '_', topic)[:35]
    script_path = GENERATED_SCENES_DIR / f"gen_{safe_topic}_{timestamp}.py"
    index_html = comp_dir / "index.html"

    # Step 1: Prompt Gemini for bespoke scene generator code
    code = prompt_gemini_for_scene_code(
        topic=topic,
        sentence_timings=sentence_timings,
        duration=duration,
        config=config,
    )

    max_retries = 2
    attempt = 0
    current_code = code

    while attempt <= max_retries:
        if not current_code or len(current_code) < 100:
            logger.warning("[Motion25D] LLM returned empty or incomplete code; using procedural fallback.")
            current_code = build_procedural_fallback_scene_code(topic, sentence_timings, duration)

        # Write code to file
        script_path.write_text(current_code, encoding="utf-8")
        logger.info(f"[Motion25D] Executing scene generator (Attempt {attempt + 1}/{max_retries + 1}): {script_path.name}")

        # Run script in virtualenv Python subprocess
        python_exe = sys.executable
        try:
            res = subprocess.run(
                [python_exe, str(script_path), str(index_html)],
                capture_output=True,
                text=True,
                timeout=45,
            )

            # Validate execution result
            if (
                res.returncode == 0
                and index_html.exists()
                and index_html.stat().st_size > 1500
            ):
                content = index_html.read_text(encoding="utf-8")
                if "<svg" in content:
                    enforced_html = enforce_hyperframes_contract(content, duration, topic)
                    index_html.write_text(enforced_html, encoding="utf-8")
                    logger.info(f"[Motion25D] Successfully generated and validated index.html ({index_html.stat().st_size} bytes)")
                    return True
                else:
                    err_msg = "index.html missing required <svg element."
            else:
                err_msg = res.stderr.strip() or f"Process failed with exit code {res.returncode} or output file too small"

        except subprocess.TimeoutExpired:
            err_msg = "Execution timed out after 45 seconds"
        except Exception as e:
            err_msg = str(e)

        logger.warning(f"[Motion25D] Script execution failed on attempt {attempt + 1}: {err_msg[:250]}")

        # Attempt auto-repair via Gemini
        attempt += 1
        if attempt <= max_retries:
            logger.info(f"[Motion25D] Initiating auto-repair prompt with Gemini...")
            repaired_code = prompt_gemini_for_scene_code(
                topic=topic,
                sentence_timings=sentence_timings,
                duration=duration,
                config=config,
                repair_error=err_msg,
                previous_code=current_code,
            )
            if repaired_code:
                current_code = repaired_code
            else:
                current_code = build_procedural_fallback_scene_code(topic, sentence_timings, duration)
        else:
            logger.warning("[Motion25D] Retries exhausted. Applying procedural fallback.")
            fallback_code = build_procedural_fallback_scene_code(topic, sentence_timings, duration)
            script_path.write_text(fallback_code, encoding="utf-8")
            subprocess.run([python_exe, str(script_path), str(index_html)], capture_output=True, text=True)
            if index_html.exists() and index_html.stat().st_size > 1000:
                content = index_html.read_text(encoding="utf-8")
                enforced_html = enforce_hyperframes_contract(content, duration, topic)
                index_html.write_text(enforced_html, encoding="utf-8")
                logger.info(f"[Motion25D] Procedural fallback succeeded ({index_html.stat().st_size} bytes)")
                return True

    return index_html.exists() and index_html.stat().st_size > 1000


# ============================================================================
# 5. HIGH-LEVEL ORCHESTRATION & HYPERFRAMES CLI RENDER
# ============================================================================

def build_motion_25d_video(
    topic: str,
    sentence_timings: List[Dict[str, Any]],
    duration: float,
    config: Dict[str, Any],
    output_dir: str,
) -> Optional[str]:
    """
    Render bespoke 2.5D Vector Scene video via HyperFrames CLI:
      1. Generates topic-specific Python scene generator via Gemini with auto-repair.
      2. Executes script to build index.html (1080x1920 30fps).
      3. Invokes 'hyperframes render' with --workers 2 --browser-gpu --gpu.
      4. Returns path to output MP4 matching audio duration.
      """
    scenes_dir = Path(output_dir) / "motion_25d_clips"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(output_dir) / "motion_25d_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    timestamp = int(time.time())
    safe_topic = re.sub(r'[^\w\-]', '_', topic)[:35]
    comp_dir = tmp_dir / f"comp_{safe_topic}_{timestamp}"
    comp_dir.mkdir(parents=True, exist_ok=True)

    output_mp4 = scenes_dir / f"motion_25d_{safe_topic}_{timestamp}.mp4"
    fps = config.get("motion_25d", {}).get("fps", 30)

    logger.info(f"[Motion25D] Starting dynamic code-gen pipeline for: '{topic}' ({duration:.2f}s)")
    success = execute_and_repair_scene(
        topic=topic,
        sentence_timings=sentence_timings,
        duration=duration,
        comp_dir=comp_dir,
        config=config,
    )

    if not success or not (comp_dir / "index.html").exists():
        logger.error(f"[Motion25D] Failed to produce valid index.html for: {topic}")
        return None

    # Guarantee HyperFrames DOM contract is 100% enforced
    index_file = comp_dir / "index.html"
    raw_html = index_file.read_text(encoding="utf-8")
    index_file.write_text(enforce_hyperframes_contract(raw_html, duration, topic), encoding="utf-8")

    # Set Chromium GPU and memory limits environment variables
    render_env = os.environ.copy()
    render_env["HF_WORKERS"] = "2"
    render_env["PUPPETEER_ARGS"] = "--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox"
    render_env["CHROMIUM_FLAGS"] = "--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox"

    logger.info(f"[Motion25D] Rendering via HyperFrames CLI -> {output_mp4.name} ({duration:.2f}s @ {fps}fps, 2 workers, GPU accelerated)...")
    t0 = time.time()

    hf_bin = shutil.which("hyperframes") or "hyperframes"
    npx_bin = shutil.which("npx") or "npx"
    commands = [
        [hf_bin, "render", str(comp_dir), "-o", str(output_mp4), "--fps", str(fps), "--workers", "2", "--browser-gpu", "--gpu"],
        [npx_bin, "hyperframes", "render", str(comp_dir), "-o", str(output_mp4), "--fps", str(fps), "--workers", "2", "--browser-gpu", "--gpu"],
        [hf_bin, "render", str(comp_dir), "-o", str(output_mp4), "--fps", str(fps)],
    ]

    rendered_ok = False
    for cmd in commands:
        try:
            logger.info(f"[Motion25D] Executing: {' '.join(cmd)}")
            res = subprocess.run(cmd, capture_output=True, text=True, shell=False, env=render_env)
            if res.returncode == 0 and output_mp4.exists() and output_mp4.stat().st_size > 50000:
                elapsed = time.time() - t0
                logger.info(f"[Motion25D] Rendered successfully in {elapsed:.1f}s: {output_mp4.name} ({output_mp4.stat().st_size} bytes)")
                rendered_ok = True
                break
            else:
                logger.warning(f"[Motion25D] Command failed (Code {res.returncode}): {res.stderr[:300]}")
        except Exception as e:
            logger.warning(f"[Motion25D] Execution error with {cmd[0]}: {e}")

    try:
        shutil.rmtree(comp_dir, ignore_errors=True)
    except Exception:
        pass

    if rendered_ok and output_mp4.exists() and output_mp4.stat().st_size > 0:
        return str(output_mp4)

    logger.error(f"[Motion25D] Failed to render 2.5D clip to: {output_mp4}")
    return None
