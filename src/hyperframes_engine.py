"""
HyperFrames Engine - Programmatic HTML/CSS/SVG Kinetic Animation Video Engine.

Integrates HyperFrames (npx hyperframes, HeyGen's HTML-to-MP4 deterministic video engine)
to render 1080x1920 vertical video scenes with kinetic typography and SVG diagrams.
Features dynamic IEEE 315 / IEC 60617 schematic symbols and physical working-principle
simulations (electron flow, depletion modulation, inversion channels, magnetic flux).
"""

import os
import sys
import re
import json
import time
import shutil
import logging
import subprocess
from pathlib import Path
from typing import Optional, Dict, List, Any

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
logger = logging.getLogger(__name__)

# Ensure dotenv is loaded
try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass

from src.physical_animations import (
    COMPONENT_MAP,
    match_component_key,
    get_physical_animation,
    render_full_component_html,
    generate_slot_headline,
)
from src.kinetic_templates import (
    get_kinetic_scene_html,
    select_kinetic_primitive,
    render_kinetic_hook_scene,
    render_interactive_cursor_scene,
    render_token_split_scene,
    render_dynamic_tree_scene,
    render_comparative_metrics_scene,
    BG_COLOR,
    CARD_BG,
    COLOR_PINK,
    COLOR_CYAN,
    COLOR_AMBER,
    COLOR_LIME,
    COLOR_TEXT,
    COLOR_MUTED,
)


def _sanitize_filename(name: str) -> str:
    """Sanitize string to be safe for filenames on Windows/Linux."""
    name = name.replace(" ", "_")
    name = re.sub(r"[^\w\.\-]", "", name)
    return name[:40]


def _clean_markdown_code_fences(text: str) -> str:
    """Remove markdown code fences (e.g. ```html ... ```) from LLM output."""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def _enforce_hyperframes_contract(html: str, duration: float, scene_role: str, topic: str, sentence_text: str) -> str:
    """
    Enforce strict HyperFrames DOM contract:
    - Root Element with data-composition-id="reel-scene", data-no-timeline, data-width="1080", data-height="1920", data-fps="30", data-duration="..."
    - Timed elements with class="clip", data-start="0", data-duration="...", data-track-index="0"
    - Viewport CSS 1080x1920
    """
    html = _clean_markdown_code_fences(html)
    dur_str = f"{duration:.2f}"

    has_root = 'id="root"' in html or "id='root'" in html
    has_composition_id = 'data-composition-id=' in html
    has_clip = 'class="clip"' in html or "class='clip'" in html or 'class="clip ' in html

    if has_root and has_composition_id and has_clip:
        if "data-no-timeline" not in html:
            html = html.replace('data-composition-id="reel-scene"', 'data-composition-id="reel-scene" data-no-timeline')
            html = html.replace("data-composition-id='reel-scene'", "data-composition-id='reel-scene' data-no-timeline")
        return html

    body_content = ""
    head_styles = ""
    
    style_match = re.search(r"<style[^>]*>(.*?)</style>", html, flags=re.DOTALL | re.IGNORECASE)
    if style_match:
        head_styles = style_match.group(1)

    body_match = re.search(r"<body[^>]*>(.*?)</body>", html, flags=re.DOTALL | re.IGNORECASE)
    if body_match:
        body_content = body_match.group(1).strip()
    else:
        body_content = html.strip()

    if not has_clip:
        body_content = f"""
    <div id="clip-main" class="clip" data-start="0" data-duration="{dur_str}" data-track-index="0">
      {body_content}
    </div>
"""

    if not has_root or not has_composition_id:
        body_content = f"""
  <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{dur_str}">
    {body_content}
  </div>
"""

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
      background: #090D16;
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      color: #FFFFFF;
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
  {body_content}
</body>
</html>"""
    return wrapped_html



def sanitize_html_math(html: str) -> str:
    """
    Sanitize raw LaTeX math expressions and symbols into semantic HTML.
    Converts:
      $C_0$ or $C_{eff}$ -> C<sub>0</sub> / C<sub>eff</sub>
      $V_{{GS}}$ -> V<sub>GS</sub>
      $X^{2}$ or $X^2$ -> X<sup>2</sup>
      Stray $ delimiters -> stripped
    """
    if not html or "$" not in html:
        return html

    # 1. Greek letters & common math symbols inside math delimiters
    greek_map = {
        r"\\Delta": "Δ",
        r"\\epsilon": "ε",
        r"\\mu": "µ",
        r"\\Omega": "Ω",
        r"\\times": "×",
        r"\\approx": "≈",
        r"\\pm": "±",
        r"\\leq": "≤",
        r"\\geq": "≥",
    }
    for latex_sym, unicode_char in greek_map.items():
        html = re.sub(latex_sym, unicode_char, html)

    # 2. Subscripts with braces: $V_{{GS}}$ -> V<sub>GS</sub>, $C_{eff}$ -> C<sub>eff</sub>
    html = re.sub(r"\$([A-Za-z0-9]+)_\{([A-Za-z0-9+-]+)\}\$", r"\1<sub>\2</sub>", html)

    # 3. Subscripts without braces: $C_0$ -> C<sub>0</sub>, $V_1$ -> V<sub>1</sub>
    html = re.sub(r"\$([A-Za-z0-9]+)_([A-Za-z0-9]+)\$", r"\1<sub>\2</sub>", html)

    # 4. Superscripts with braces: $X^{2}$ -> X<sup>2</sup>, $cm^{3}$ -> cm<sup>3</sup>
    html = re.sub(r"\$([A-Za-z0-9]+)\^\{([A-Za-z0-9+-]+)\}\$", r"\1<sup>\2</sup>", html)

    # 5. Superscripts without braces: $X^2$ -> X<sup>2</sup>
    html = re.sub(r"\$([A-Za-z0-9]+)\^([0-9]+)\$", r"\1<sup>\2</sup>", html)

    # 6. Combined sub and sup: $X_0^2$ -> X<sub>0</sub><sup>2</sup>
    html = re.sub(r"\$([A-Za-z0-9]+)_([A-Za-z0-9]+)\^([A-Za-z0-9]+)\$", r"\1<sub>\2</sub><sup>\3</sup>", html)

    # 7. Non-bracketed text with subscripts outside $: e.g. C_{0} or V_{{GS}} in raw text
    html = re.sub(r"\b([A-Za-z])_\{([A-Za-z0-9+-]+)\}\b", r"\1<sub>\2</sub>", html)

    # 8. Remaining paired math delimiters: $formula$ -> formula
    html = re.sub(r"\$([^$]+)\$", r"\1", html)

    # 9. Strip any remaining stray $ (not preceding numbers like $100 currency)
    html = re.sub(r"\$(?!\d)", "", html)

    return html


def _enforce_vertical_layout(html: str) -> str:
    """
    Ensure the HTML has strict vertical layout flow:
    - padding-top: 380px on the main container so y < 380px is strictly reserved for subtitles.
    - display: flex; flex-direction: column; justify-content: flex-start; gap: 28px/32px;
    - Zero position: absolute overlap between title and SVG diagrams.
    """
    layout_override = """
  <style id="vertical-layout-enforcement">
    .scene-body, .scene-canvas, #scene-body, .scene-container, .main-container, .content-container {
      position: absolute !important;
      top: 0px !important;
      left: 0px !important;
      width: 1080px !important;
      height: 1920px !important;
      display: flex !important;
      flex-direction: column !important;
      align-items: center !important;
      justify-content: flex-start !important;
      padding-top: 380px !important;
      padding-left: 50px !important;
      padding-right: 50px !important;
      padding-bottom: 80px !important;
      gap: 28px !important;
      text-align: center !important;
      box-sizing: border-box !important;
      overflow: hidden !important;
    }
    .kinetic-title, .scene-title, h1 {
      position: relative !important;
      top: auto !important;
      left: auto !important;
      margin: 0 !important;
      max-width: 940px !important;
      z-index: 10 !important;
    }
    .kinetic-sub, .scene-subtitle, .desc-text, p {
      position: relative !important;
      top: auto !important;
      left: auto !important;
      margin: 0 !important;
      max-width: 860px !important;
      z-index: 10 !important;
    }
    .simulation-card, .diagram-card, #schematic-slot, #visual-slot, .svg-container {
      position: relative !important;
      top: auto !important;
      left: auto !important;
      margin-top: 0 !important;
      z-index: 5 !important;
    }
  </style>
"""
    if "vertical-layout-enforcement" not in html:
        if "</head>" in html:
            html = html.replace("</head>", f"{layout_override}\n</head>")
        elif "<body" in html:
            html = re.sub(r"(<body[^>]*>)", r"\1\n" + layout_override, html, count=1)
        else:
            html = layout_override + html

    return html


def _ensure_physical_animation_injected(
    html: str,
    phys_spec: Dict[str, Any],
    topic: str = "",
    sentence_text: str = "",
    scene_role: str = "hook",
) -> str:
    """
    Ensure the physical working principle simulation card is embedded in the HTML.
    Guarantees:
    - Never injects into Hook (Slot 0) if the hook already has a hero visual.
    - If HTML already contains an animated SVG/card, does NOT inject a duplicate copy.
    - Replaces the visual container (#visual-slot, #schematic-slot, etc.) cleanly rather than appending.
    - Enforces strict vertical layout starting at y >= 380px (subtitle safe zone).
    """
    if not phys_spec:
        return sanitize_html_math(html)

    # 1. Slot 0 (Hook) hero visual check:
    # If this is a hook and it already has a substantive visual / SVG, DO NOT inject a duplicate!
    if scene_role == "hook":
        has_hero_svg = bool(re.search(r"<svg[^>]*>.*?(?:<path|<rect|<circle|<polygon|<g)[^>]*>.*?</svg>", html, re.DOTALL | re.IGNORECASE))
        has_kinetic_card = any(cls in html for cls in ["simulation-card", "schematic-slot", "visual-slot", "hero-card", "dark-card"])
        if has_hero_svg or has_kinetic_card:
            logger.info("[HyperFrames] Hook already has hero visual. Skipping physical animation duplicate injection.")
            return sanitize_html_math(_enforce_vertical_layout(html))

    # 2. Check if the HTML already has a genuine animated SVG simulation (must be inside <svg>...</svg>, not just in <style>)
    svg_matches = re.findall(r"<svg[^>]*>(.*?)</svg>", html, flags=re.DOTALL | re.IGNORECASE)
    has_animated_svg = False
    for svg_body in svg_matches:
        if len(svg_body.strip()) > 100:
            if any(sig in svg_body for sig in ["animateMotion", "animateTransform", "<animate", "current-path", "particle", "dipole-grid", "inversion-channel"]):
                has_animated_svg = True
                break

    if has_animated_svg:
        logger.info("[HyperFrames] HTML already contains verified animated simulation SVG. Preserving single instance.")
        return sanitize_html_math(_enforce_vertical_layout(html))

    # 3. Build the clean card HTML
    card_html = f"""
    <div class="simulation-card" id="visual-slot" style="width: 940px; background: rgba(15, 23, 42, 0.85); border: 2px solid rgba(56, 189, 248, 0.4); border-radius: 28px; box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6), 0 0 35px rgba(56, 189, 248, 0.2); padding: 25px; margin: 20px auto; display: flex; flex-direction: column; align-items: center; box-sizing: border-box;">
      {phys_spec["state_badges_html"]}
      <div class="svg-container" style="width: 880px; height: 440px; display: flex; align-items: center; justify-content: center;">
        {phys_spec["svg_html"]}
      </div>
    </div>
    """

    # Inject required CSS animations if missing
    if "flowParticles" not in html and phys_spec.get("css_styles"):
        style_inject = f"<style>{phys_spec['css_styles']}</style>"
        if "</head>" in html:
            html = html.replace("</head>", f"{style_inject}\n</head>")
        else:
            html = f"{style_inject}\n{html}"

    # 4. Clean Container Replacement (Single-Slot Ownership)
    replacement_targets = [
        r'(<div[^>]*id=["\']visual-slot["\'][^>]*>)(.*?)(</div>)',
        r'(<div[^>]*id=["\']schematic-slot["\'][^>]*>)(.*?)(</div>)',
        r'(<div[^>]*class=["\'][^"\']*visual-container[^"\']*["\'][^>]*>)(.*?)(</div>)',
        r'(<div[^>]*class=["\'][^"\']*diagram-card[^"\']*["\'][^>]*>)(.*?)(</div>)',
    ]
    for pattern in replacement_targets:
        match = re.search(pattern, html, flags=re.DOTALL | re.IGNORECASE)
        if match:
            html = html[:match.start()] + card_html + html[match.end():]
            logger.info("[HyperFrames] Cleanly replaced existing slot container with physical simulation card.")
            return sanitize_html_math(_enforce_vertical_layout(html))

    # Check if there is an existing static SVG inside .scene-body that should be replaced
    body_match = re.search(r'(<div[^>]*class=["\'][^"\']*scene-body[^"\']*["\'][^>]*>)(.*?)(</div>\s*</div>\s*</div>|\Z)', html, flags=re.DOTALL | re.IGNORECASE)
    if body_match:
        inner_content = body_match.group(2)
        svg_match = re.search(r'(<svg[^>]*>.*?</svg>)', inner_content, flags=re.DOTALL | re.IGNORECASE)
        if svg_match:
            new_inner = inner_content[:svg_match.start()] + card_html + inner_content[svg_match.end():]
            html = html[:body_match.start(2)] + new_inner + html[body_match.end(2):]
            logger.info("[HyperFrames] Replaced lone un-animated SVG with physical simulation card.")
            return sanitize_html_math(_enforce_vertical_layout(html))
        else:
            new_inner = inner_content + f"\n{card_html}\n"
            html = html[:body_match.start(2)] + new_inner + html[body_match.end(2):]
            logger.info("[HyperFrames] Appended physical simulation card to .scene-body.")
            return sanitize_html_math(_enforce_vertical_layout(html))

    for container_pattern in [
        r'(<div[^>]*class=["\'][^"\']*clip[^"\']*["\'][^>]*>)',
        r'(<body[^>]*>)',
    ]:
        match = re.search(container_pattern, html, flags=re.IGNORECASE)
        if match:
            insert_pos = match.end()
            html = html[:insert_pos] + f"\n{card_html}\n" + html[insert_pos:]
            return sanitize_html_math(_enforce_vertical_layout(html))

    return sanitize_html_math(_enforce_vertical_layout(html))


def _ensure_schemdraw_svg_injected(html: str, svg_snippet: str, component_name: str) -> str:
    """
    Post-generation safety guarantee for static IEEE schematic symbols:
    Guarantees that the verified IEEE schemdraw SVG is present in the HTML.
    """
    if not svg_snippet:
        return html

    slot_wrapper = (
        f'<div id="schematic-slot" style="width: 560px; height: 380px; margin: 25px auto; display: flex; '
        f'align-items: center; justify-content: center; background: rgba(15, 23, 42, 0.75); '
        f'border: 2px solid rgba(56, 189, 248, 0.4); border-radius: 24px; padding: 20px; '
        f'box-shadow: 0 15px 40px rgba(0, 0, 0, 0.6), 0 0 30px rgba(56, 189, 248, 0.2);">\n'
        f'{svg_snippet}\n'
        f'</div>'
    )

    slot_pattern = r'(<div[^>]*id=["\']schematic-slot["\'][^>]*>)(.*?)(</div>)'
    match = re.search(slot_pattern, html, flags=re.DOTALL | re.IGNORECASE)
    if match:
        inner = match.group(2)
        if "<svg" not in inner or "<path" not in inner or len(inner.strip()) < 100:
            html = html[:match.start(2)] + f"\n{svg_snippet}\n" + html[match.end(2):]
            logger.info("[HyperFrames] Replaced mangled/empty #schematic-slot with verified schemdraw SVG.")
        return html

    if "viewBox=" in html and "<path" in html:
        if "schemdraw" in html or "Bjt" in html or "id=\"schematic-slot\"" in html:
            return html

    for container_pattern in [
        r'(<div[^>]*class=["\'][^"\']*(?:scene-body|diagram-card)[^"\']*["\'][^>]*>)',
        r'(<div[^>]*class=["\'][^"\']*clip[^"\']*["\'][^>]*>)',
        r'(<body[^>]*>)',
    ]:
        match = re.search(container_pattern, html, flags=re.IGNORECASE)
        if match:
            insert_pos = match.end()
            html = html[:insert_pos] + f"\n{slot_wrapper}\n" + html[insert_pos:]
            logger.info(f"[HyperFrames] Injected #schematic-slot ({component_name}) into {match.group(1)[:40]}")
            return html

    return html


def _generate_fallback_html(
    topic: str,
    sentence_text: str,
    duration: float,
    scene_role: str,
    svg_snippet: Optional[str] = None,
    component_name: Optional[str] = None,
    comp_key: Optional[str] = None,
    slot_idx: int = 0,
    total_slots: int = 1,
) -> str:
    """
    Generate high-aesthetic fallback HTML when API is unavailable or fails.
    If an electronic component is detected, uses the physical working-principle animation.
    Otherwise, uses the ByteByteGo / KodeKloud kinetic explainer primitives.
    """
    if comp_key:
        return render_full_component_html(
            component_key=comp_key,
            topic=topic,
            sentence_text=sentence_text,
            duration=duration,
            scene_role=scene_role,
        )

    # Use ByteByteGo / KodeKloud kinetic explainer templates
    return get_kinetic_scene_html(
        topic=topic,
        sentence_text=sentence_text,
        duration=duration,
        slot_idx=slot_idx,
        total_slots=total_slots,
    )

    if scene_role == "hook":
        badge_text = f"IEEE STANDARD: {component_name.upper()}" if component_name else "CORE TECH INSIGHT"
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>{clean_topic}</title>
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
      background: #090D16;
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      color: #FFFFFF;
    }}
    .clip {{
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
    }}
    .scene-body {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-start;
      padding-top: 380px;
      padding-left: 50px;
      padding-right: 50px;
      padding-bottom: 80px;
      gap: 28px;
      text-align: center;
      box-sizing: border-box;
    }}
    .grid-bg {{
      position: absolute;
      inset: 0;
      background-image: 
        linear-gradient(rgba(0, 245, 212, 0.07) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 245, 212, 0.07) 1px, transparent 1px);
      background-size: 60px 60px;
      animation: gridFloat {duration:.2f}s linear infinite;
    }}
    @keyframes gridFloat {{
      0% {{ transform: translateY(0); }}
      100% {{ transform: translateY(60px); }}
    }}
    .radial-glow {{
      position: absolute;
      width: 800px;
      height: 800px;
      background: radial-gradient(circle, rgba(0, 245, 212, 0.15) 0%, rgba(123, 44, 191, 0.1) 50%, transparent 70%);
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      pointer-events: none;
      animation: pulseGlow 2.5s ease-in-out infinite alternate;
    }}
    @keyframes pulseGlow {{
      0% {{ transform: translate(-50%, -50%) scale(0.9); opacity: 0.6; }}
      100% {{ transform: translate(-50%, -50%) scale(1.15); opacity: 1.0; }}
    }}
    .neon-badge {{
      display: inline-flex;
      align-items: center;
      gap: 12px;
      padding: 14px 32px;
      border-radius: 9999px;
      background: rgba(0, 245, 212, 0.12);
      border: 2px solid #00F5D4;
      box-shadow: 0 0 25px rgba(0, 245, 212, 0.45), inset 0 0 15px rgba(0, 245, 212, 0.2);
      font-size: 24px;
      font-weight: 800;
      letter-spacing: 3px;
      text-transform: uppercase;
      color: #00F5D4;
      animation: popIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
      margin-bottom: 35px;
    }}
    .neon-dot {{
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: #00F5D4;
      box-shadow: 0 0 12px #00F5D4;
      animation: blink 1s infinite alternate;
    }}
    @keyframes blink {{
      0% {{ opacity: 0.4; }}
      100% {{ opacity: 1.0; }}
    }}
    .kinetic-title {{
      font-size: 68px;
      font-weight: 900;
      line-height: 1.15;
      letter-spacing: -1.5px;
      background: linear-gradient(135deg, #FFFFFF 20%, #70A1FF 60%, #00F5D4 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin: 0 0 25px 0;
      animation: slideUp 0.7s cubic-bezier(0.16, 1, 0.3, 1) 0.15s both;
      text-shadow: 0 10px 40px rgba(0, 0, 0, 0.8);
      max-width: 920px;
    }}
    .kinetic-sub {{
      font-size: 32px;
      font-weight: 500;
      line-height: 1.4;
      color: #94A3B8;
      max-width: 820px;
      animation: fadeIn 0.8s ease 0.35s both;
    }}
    .flow-line {{
      stroke-dasharray: 200;
      stroke-dashoffset: 400;
      animation: dashFlow 2s linear infinite;
    }}
    @keyframes dashFlow {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes popIn {{
      0% {{ transform: scale(0.6); opacity: 0; }}
      100% {{ transform: scale(1); opacity: 1; }}
    }}
    @keyframes slideUp {{
      0% {{ transform: translateY(60px); opacity: 0; }}
      100% {{ transform: translateY(0); opacity: 1; }}
    }}
    @keyframes fadeIn {{
      0% {{ opacity: 0; transform: translateY(20px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{dur}">
    <div id="clip-bg" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
      <div class="grid-bg"></div>
      <div class="radial-glow"></div>
    </div>
    <div id="clip-main" class="clip" data-start="0" data-duration="{dur}" data-track-index="1">
      <div class="scene-body">
        <div class="neon-badge">
          <span class="neon-dot"></span>
          <span>{badge_text}</span>
        </div>
        <h1 class="kinetic-title">{clean_topic}</h1>
        <p class="kinetic-sub">{clean_text}</p>
        {schematic_html}
      </div>
    </div>
  </div>
</body>
</html>"""
    else:
        badge_title = f"ANALYSIS · {component_name.upper()}" if component_name else "SYSTEM ARCHITECTURE & FLOW"
        diagram_headline = generate_slot_headline(sentence_text, topic)
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>{clean_topic} - Diagram</title>
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
      background: #090D16;
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      color: #FFFFFF;
    }}
    .clip {{
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
    }}
    .scene-body {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-start;
      padding-top: 380px;
      padding-left: 50px;
      padding-right: 50px;
      padding-bottom: 80px;
      gap: 28px;
      text-align: center;
      box-sizing: border-box;
    }}
    .grid-bg {{
      position: absolute;
      inset: 0;
      background-image: 
        linear-gradient(rgba(59, 130, 246, 0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(59, 130, 246, 0.06) 1px, transparent 1px);
      background-size: 50px 50px;
    }}
    .glow {{
      position: absolute;
      width: 700px;
      height: 700px;
      background: radial-gradient(circle, rgba(59, 130, 246, 0.15) 0%, transparent 70%);
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      pointer-events: none;
    }}
    .diagram-card {{
      width: 920px;
      background: rgba(15, 23, 42, 0.85);
      border: 2px solid rgba(59, 130, 246, 0.4);
      border-radius: 28px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6), 0 0 30px rgba(59, 130, 246, 0.2);
      padding: 44px;
      display: flex;
      flex-direction: column;
      align-items: center;
      animation: popIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) both;
    }}
    .badge {{
      display: inline-block;
      padding: 8px 24px;
      background: rgba(59, 130, 246, 0.18);
      border: 1px solid #3B82F6;
      border-radius: 9999px;
      color: #60A5FA;
      font-size: 20px;
      font-weight: 700;
      letter-spacing: 2px;
      margin-bottom: 20px;
      text-transform: uppercase;
    }}
    .desc-text {{
      font-size: 32px;
      font-weight: 600;
      line-height: 1.4;
      color: #E2E8F0;
      margin: 0 0 30px 0;
      max-width: 800px;
    }}
    .flow-line {{
      stroke-dasharray: 120;
      stroke-dashoffset: 240;
      animation: dashFlow 2s linear infinite;
    }}
    @keyframes dashFlow {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes popIn {{
      0% {{ transform: scale(0.9) translateY(40px); opacity: 0; }}
      100% {{ transform: scale(1) translateY(0); opacity: 1; }}
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{dur}">
    <div id="clip-bg" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
      <div class="grid-bg"></div>
      <div class="glow"></div>
    </div>
    <div id="clip-main" class="clip" data-start="0" data-duration="{dur}" data-track-index="1">
      <div class="scene-body">
        <div class="diagram-card">
          <div class="badge">{badge_title}</div>
          <h1 class="kinetic-title" style="font-size: 52px; margin: 0 0 16px 0;">{diagram_headline}</h1>
          <p class="desc-text">{clean_text}</p>
          {schematic_html}
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""


def generate_hyperframes_html(
    topic: str,
    sentence_text: str,
    duration: float,
    scene_role: str,
    config: dict,
    slot_idx: int = 0,
    total_slots: int = 1,
) -> str:
    """
    Generate a single standalone index.html document adhering to the HyperFrames DOM contract.
    Dynamically injects verified IEEE standard schematic SVGs, physical working-principle
    simulations (electron flow, depletion modulation), or ByteByteGo / KodeKloud kinetic explainer scenes.

    Args:
        topic: The video's core technical topic
        sentence_text: Spoken sentence timing slot text
        duration: Duration in seconds for this slot
        scene_role: "hook", "token_split", "dynamic_tree", "interactive_cursor", "comparative_metrics", or "diagram"
        config: Master configuration dictionary
        slot_idx: 0-based sentence slot index
        total_slots: Total number of sentence slots in the reel

    Returns:
        Clean, validated HTML string ready for HyperFrames render.
    """
    # ── 1. Check for physical semiconductor / circuit animation match ──
    comp_key = match_component_key(topic, sentence_text)
    phys_spec = get_physical_animation(comp_key, duration=duration) if comp_key else None

    # ── 2. For kinetic explanation primitives (ByteByteGo style), use kinetic templates ──
    kinetic_roles = ("hook", "token_split", "dynamic_tree", "interactive_cursor", "comparative_metrics")
    if scene_role in kinetic_roles and not phys_spec:
        logger.info(f"[HyperFrames] Generating ByteByteGo kinetic explainer scene: {scene_role} (slot {slot_idx}/{total_slots})")
        return get_kinetic_scene_html(
            topic=topic,
            sentence_text=sentence_text,
            duration=duration,
            slot_idx=slot_idx,
            total_slots=total_slots,
        )

    # ── 3. Query schemdraw for standard IEEE schematic symbol ──
    from src.svg_symbols import get_standard_svg_for_topic
    svg_snippet, component_name = get_standard_svg_for_topic(topic, sentence_text)

    script_cfg = config.get("script", {})
    api_cfg = script_cfg.get("api", {})

    model_name = api_cfg.get("model") or api_cfg.get("model_name") or "gemini-3.5-flash-lite"
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or api_cfg.get("api_key", "")

    # If API key is not configured or offline, return high-fidelity procedural simulation
    if not api_key:
        logger.info("[HyperFrames] API key not found. Using high-fidelity procedural simulation.")
        return _generate_fallback_html(
            topic, sentence_text, duration, scene_role,
            svg_snippet=svg_snippet, component_name=component_name, comp_key=comp_key,
            slot_idx=slot_idx, total_slots=total_slots,
        )

    # ── 3. Construct strict system prompt enforcing HyperFrames contract & physical animation rules ──
    system_prompt = f"""You are an elite web animator and HyperFrames video developer creating a vertical 1080x1920 video scene.
You MUST output ONLY valid, standalone HTML code with inline CSS and SVG.
DO NOT wrap your output in markdown code fences. DO NOT include explanations.

CRITICAL HYPERFRAMES DOM CONTRACT:
1. Viewport CSS:
   html, body {{
     margin: 0;
     padding: 0;
     width: 1080px;
     height: 1920px;
     overflow: hidden;
     background: #090D16;
     font-family: 'Inter', system-ui, sans-serif;
     color: #FFFFFF;
   }}
2. Root Element:
   <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{duration:.2f}">
3. Timed Elements inside #root:
   <div id="clip-main" class="clip" data-start="0" data-duration="{duration:.2f}" data-track-index="0">
     ... your visual content ...
   </div>
4. SUBTITLE SAFE ZONE & STRICT VERTICAL FLOW:
   CRITICAL: The TOP 380px of the screen (y: 0 to 380px) MUST BE KEPT 100% EMPTY of all text and diagrams because karaoke subtitles render there!
   Enforce strict vertical flow:
   .scene-body {{
     position: absolute;
     top: 0;
     left: 0;
     width: 1080px;
     height: 1920px;
     display: flex;
     flex-direction: column;
     align-items: center;
     justify-content: flex-start;
     padding-top: 380px;
     gap: 32px;
     box-sizing: border-box;
   }}
   ZERO position: absolute overlaps between title text and SVG diagrams. Everything flows downwards starting at y >= 380px!

5. DIAGRAM HEADLINES & ZERO RAW LATEX:
   - For scene_role == 'diagram' (Slots > 0): DO NOT use the global reel topic as the <h1> title.
     Generate a crisp 3-5 word headline derived from the Spoken Line (e.g. 'Microscopic Electric Dipoles', 'Dipoles Lock Under DC Bias') for the main title / card header, and place the spoken line cleanly below it as the explanatory subtitle.
   - NEVER output raw LaTeX dollar signs like $C_0$ or $V_{{GS}}$ in HTML.
     Always write them as proper HTML tags: C<sub>0</sub>, V<sub>GS</sub>, X<sup>2</sup>.

PHYSICAL WORKING PRINCIPLE ANIMATION RULES:
- Electron & Current Flow System:
  Use CSS animated dashed strokes:
  .current-path {{
    stroke-dasharray: 8 14;
    animation: flowParticles 0.8s linear infinite;
  }}
  @keyframes flowParticles {{
    to {{ stroke-dashoffset: -22; }}
  }}
  Use SVG <circle> particles with <animateMotion dur="1.2s" repeatCount="indefinite" path="..." /> to stream glowing cyan charges along conductor paths.
- Dynamic Component Mechanics:
  - MOSFET: Gate terminal pulses with glowing voltage badge (0V -> +10V). Oxide barrier reveals electric field arrows; inverted channel between Drain and Source expands in width. Conduction streams rapid cyan electrons between Drain and Source.
  - BJT: Base current trigger pulse collapses depletion barrier; massive carrier surge flows from Emitter to Collector.
  - Relay: Coil energizes with expanding circular magnetic flux; armature switch arm rotates on pivot from NO to NC; contact spark triggers secondary load.
  - Capacitor: Opposing charges accumulate along parallel plates; dielectric electric field vectors ramp in opacity.
  - Diode: Depletion region collapses during forward bias, letting charge carriers stream freely.
  - Transformer: Oscillating magnetic flux loops circulate through the core, driving induced secondary current.
"""

    if phys_spec:
        system_prompt += f"""
5. MANDATORY VERIFIED PHYSICAL REFERENCE:
   Below is the verified physical SVG and CSS architecture for '{phys_spec["title"]}':
   You MUST include the physical semiconductor cross-section or dynamic working simulation with animated electron stream and state badges.
   CSS to include:
   {phys_spec["css_styles"]}
   SVG markup:
   {phys_spec["svg_html"]}
"""
    elif svg_snippet and component_name:
        system_prompt += f"""
5. MANDATORY IEEE/IEC SYMBOL RULE:
   Below is the mathematically verified IEEE standard SVG schematic for '{component_name}' generated by schemdraw:
   <div id="schematic-slot" style="width: 540px; height: 360px; margin: 25px auto; display: flex; align-items: center; justify-content: center; background: rgba(15, 23, 42, 0.7); border: 2px solid rgba(56, 189, 248, 0.4); border-radius: 24px; padding: 20px;">
     {svg_snippet}
   </div>
"""

    user_prompt = (
        f"Topic: '{topic}'\n"
        f"Spoken Line: '{sentence_text}'\n"
        f"Target Duration: {duration:.2f} seconds\n"
        f"Scene Role: {scene_role}\n"
    )
    if phys_spec:
        user_prompt += f"\nImplement full working physical animation for: '{phys_spec['title']}'.\n"
    elif svg_snippet and component_name:
        user_prompt += f"\nInclude IEEE Standard Schematic for: '{component_name}'.\n"
    user_prompt += "Generate the complete standalone index.html now."

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        gen_config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            thinking_config=types.ThinkingConfig(thinking_level="MINIMAL"),
            temperature=0.3,
        )

        logger.info(f"[HyperFrames] Generating HTML scene via {model_name} (Role: {scene_role}, Duration: {duration:.2f}s)...")
        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=gen_config,
        )

        raw_html = response.text.strip() if response and response.text else ""
        if raw_html:
            clean_html = _enforce_hyperframes_contract(raw_html, duration, scene_role, topic, sentence_text)
            if phys_spec:
                clean_html = _ensure_physical_animation_injected(clean_html, phys_spec, topic=topic, sentence_text=sentence_text, scene_role=scene_role)
            elif svg_snippet and component_name:
                clean_html = _ensure_schemdraw_svg_injected(clean_html, svg_snippet, component_name)
            clean_html = sanitize_html_math(clean_html)
            logger.info(f"[HyperFrames] Generated HTML successfully ({len(clean_html)} chars)")
            return clean_html

        logger.warning("[HyperFrames] Gemini returned empty response. Falling back to procedural simulation.")
        return _generate_fallback_html(
            topic, sentence_text, duration, scene_role,
            svg_snippet=svg_snippet, component_name=component_name, comp_key=comp_key,
            slot_idx=slot_idx, total_slots=total_slots,
        )

    except Exception as e:
        logger.warning(f"[HyperFrames] Gemini HTML generation failed ({e}). Using procedural simulation.")
        return _generate_fallback_html(
            topic, sentence_text, duration, scene_role,
            svg_snippet=svg_snippet, component_name=component_name, comp_key=comp_key,
            slot_idx=slot_idx, total_slots=total_slots,
        )


def _render_via_playwright_fallback(
    index_html_path: Path,
    output_mp4_path: str,
    duration: float,
    fps: int = 30,
) -> Optional[str]:
    """
    Deterministic headless Chromium + FFmpeg frame capturer via Playwright.
    Steps through window.__hf_seek(t) for every frame at 1080x1920 and pipes
    raw PNG frames straight into FFmpeg (h264_nvenc if available, else libx264).
    """
    try:
        from playwright.sync_api import sync_playwright
        from imageio_ffmpeg import get_ffmpeg_exe
        from src.video_engine import is_nvenc_available

        ffmpeg_exe = shutil.which("ffmpeg") or get_ffmpeg_exe()
        use_nvenc = is_nvenc_available()

        cmd = [
            ffmpeg_exe, "-y",
            "-f", "image2pipe",
            "-vcodec", "png",
            "-framerate", str(fps),
            "-i", "-",
            "-c:v", "h264_nvenc" if use_nvenc else "libx264",
        ]
        if use_nvenc:
            cmd += ["-preset", "p4", "-rc", "vbr", "-cq", "23", "-b:v", "8000k"]
        else:
            cmd += ["-preset", "medium", "-crf", "18"]
        cmd += ["-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output_mp4_path)]

        total_frames = max(1, int(round(duration * fps)))
        logger.info(
            f"[HyperFrames Fallback] Capturing {total_frames} frames via Playwright Chromium "
            f"(1080x1920 @ {fps}fps, encoder={'h264_nvenc' if use_nvenc else 'libx264'})..."
        )

        vulkan_args = [
            "--use-gl=angle", "--use-angle=vulkan", "--enable-webgl",
            "--disable-dev-shm-usage", "--no-sandbox",
        ]
        egl_args = [
            "--use-gl=egl", "--enable-webgl", "--disable-dev-shm-usage", "--no-sandbox",
        ]

        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
        )

        try:
            with sync_playwright() as p:
                try:
                    browser = p.chromium.launch(headless=True, args=vulkan_args)
                except Exception:
                    browser = p.chromium.launch(headless=True, args=egl_args)

                try:
                    context = browser.new_context(
                        viewport={"width": 1080, "height": 1920},
                        device_scale_factor=1,
                    )
                    page = context.new_page()
                    page.goto(index_html_path.resolve().as_uri(), wait_until="domcontentloaded", timeout=30000)
                    try:
                        page.wait_for_load_state("networkidle", timeout=5000)
                    except Exception:
                        pass
                    try:
                        page.evaluate("async () => { if (document.fonts) await document.fonts.ready; }")
                    except Exception:
                        pass
                    # Freeze any auto rAF loop so __hf_seek(t) owns every frame deterministically
                    page.evaluate("window.requestAnimationFrame = () => 0;")

                    for i in range(total_frames):
                        t = i / float(fps)
                        page.evaluate(
                            "(t) => { if (typeof window.__hf_seek === 'function') window.__hf_seek(t); }",
                            t,
                        )
                        png_bytes = page.screenshot(type="png")
                        if proc.stdin:
                            proc.stdin.write(png_bytes)
                finally:
                    browser.close()
        finally:
            if proc.stdin:
                try:
                    proc.stdin.close()
                except Exception:
                    pass
            _, stderr_bytes = proc.communicate(timeout=120)

        if proc.returncode != 0:
            logger.error(f"[HyperFrames Fallback] FFmpeg failed ({proc.returncode}): {stderr_bytes.decode(errors='replace')[-400:]}")
            return None

        if Path(output_mp4_path).exists() and Path(output_mp4_path).stat().st_size > 0:
            logger.info(f"[HyperFrames Fallback] Successfully rendered {output_mp4_path}")
            return output_mp4_path
        return None

    except Exception as e:
        logger.error(f"[HyperFrames Fallback] Playwright fallback failed: {e}")
        return None


def render_hyperframes_clip(
    html_content: str,
    output_mp4_path: str,
    duration: float,
    fps: int = 30,
) -> Optional[str]:
    """
    Render a standalone HTML document to an MP4 video clip using HyperFrames CLI.
    Falls back to Playwright + FFmpeg if HyperFrames CLI encounters an unrecoverable failure.

    Args:
        html_content: Complete HTML document string
        output_mp4_path: Target path for the output .mp4
        duration: Clip duration in seconds
        fps: Target frame rate (default 30)

    Returns:
        Path to rendered MP4 if successful, None otherwise.
    """
    out_path = Path(output_mp4_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tmp_root = PROJECT_ROOT / "outputs/videos/hyperframes_tmp"
    comp_dir = tmp_root / f"comp_{int(time.time() * 1000)}_{os.getpid()}"
    comp_dir.mkdir(parents=True, exist_ok=True)

    index_html = comp_dir / "index.html"
    html_content = sanitize_html_math(html_content)
    index_html.write_text(html_content, encoding="utf-8")

    logger.info(f"[HyperFrames] Rendering clip ({duration:.2f}s @ {fps}fps) -> {out_path.name}...")
    t0 = time.time()

    # Configure Linux Chromium GPU flags and HyperFrames workers
    render_env = os.environ.copy()
    render_env["HF_WORKERS"] = "2"
    render_env["PUPPETEER_ARGS"] = "--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox"
    render_env["CHROMIUM_FLAGS"] = "--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox"

    hf_bin = shutil.which("hyperframes") or "hyperframes"
    npx_bin = shutil.which("npx") or "npx"
    commands_to_try = [
        [hf_bin, "render", str(comp_dir), "-o", str(out_path), "--fps", str(fps), "--workers", "2", "--browser-gpu", "--gpu"],
        [npx_bin, "hyperframes", "render", str(comp_dir), "-o", str(out_path), "--fps", str(fps), "--workers", "2", "--browser-gpu", "--gpu"],
        [hf_bin, "render", str(comp_dir), "-o", str(out_path), "--fps", str(fps)],
    ]

    rendered_ok = False
    for cmd in commands_to_try:
        try:
            logger.info(f"[HyperFrames] Executing: {' '.join(cmd)}")
            res = subprocess.run(cmd, capture_output=True, text=True, shell=False, env=render_env)
            if res.returncode == 0 and out_path.exists() and out_path.stat().st_size > 0:
                elapsed = time.time() - t0
                logger.info(f"[HyperFrames] Rendered successfully in {elapsed:.1f}s: {out_path.name} ({out_path.stat().st_size} bytes)")
                rendered_ok = True
                break
            else:
                logger.warning(f"[HyperFrames] Command failed (Code {res.returncode}): {res.stderr[:300]}")
        except Exception as e:
            logger.warning(f"[HyperFrames] Execution error with {cmd[0]}: {e}")

    if not rendered_ok or not out_path.exists() or out_path.stat().st_size == 0:
        logger.info("[HyperFrames] HyperFrames CLI did not produce output. Engaging Playwright headless Chromium fallback...")
        fallback_res = _render_via_playwright_fallback(index_html, str(out_path), duration, fps)
        if fallback_res and out_path.exists() and out_path.stat().st_size > 0:
            rendered_ok = True

    try:
        shutil.rmtree(comp_dir, ignore_errors=True)
    except Exception:
        pass

    if rendered_ok and out_path.exists() and out_path.stat().st_size > 0:
        return str(out_path)

    logger.error(f"[HyperFrames] Failed to render clip: {output_mp4_path}")
    return None


def build_hyperframes_scenes(
    topic: str,
    sentence_timings: List[Dict[str, Any]],
    config: Dict[str, Any],
    output_dir: str,
    mode: str = "hyperframes",
) -> Dict[int, str]:
    """
    Build and render HyperFrames scene clips for a video based on sentence timings and mode.

    Modes:
      - 'hyperframes':
          Slot 0: The Hook (scene_role='hook')
          Up to 2 middle technical slots: Animated SVG/CSS diagrams (scene_role='diagram')
          Other slots: Static scraped images
      - 'hyperframes_full':
          Slot 0: The Hook (scene_role='hook')
          All other slots: Animated diagrams (scene_role='diagram')

    Returns:
        dict mapping slot_idx -> rendered_mp4_path
    """
    if not sentence_timings:
        logger.warning("[HyperFrames] No sentence timings provided.")
        return {}

    hf_cfg = config.get("hyperframes", {})
    fps = hf_cfg.get("fps", 30)
    max_diagrams = hf_cfg.get("max_diagram_inserts", 2)

    scenes_dir = Path(output_dir) / "hyperframes_clips"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    selected_slots: Dict[int, str] = {}
    num_sentences = len(sentence_timings)

    if mode == "hyperframes_full":
        for i in range(num_sentences):
            if i == 0:
                selected_slots[i] = "hook"
            else:
                sent_text = sentence_timings[i].get("sentence", topic)
                selected_slots[i] = select_kinetic_primitive(sent_text, i, num_sentences, topic)
    else:
        selected_slots[0] = "hook"
        if num_sentences >= 6:
            middle_1 = 2
            middle_2 = min(5, num_sentences - 2)
            if middle_2 > middle_1:
                selected_slots[middle_1] = "diagram"
                selected_slots[middle_2] = "diagram"
            else:
                selected_slots[middle_1] = "diagram"
        elif num_sentences in (4, 5):
            selected_slots[2] = "diagram"
            if num_sentences == 5 and max_diagrams >= 2:
                selected_slots[3] = "diagram"
        elif num_sentences == 3:
            selected_slots[1] = "diagram"

    logger.info(f"[HyperFrames] Selected slots for rendering ({mode} mode): {selected_slots}")

    results: Dict[int, str] = {}
    safe_topic = _sanitize_filename(topic)

    force_render = hf_cfg.get("force_render", False) or os.environ.get("HYPERFRAMES_FORCE_RENDER", "").lower() in ("1", "true", "yes")

    for slot_idx, role in selected_slots.items():
        if slot_idx >= len(sentence_timings):
            continue

        sent_item = sentence_timings[slot_idx]
        sent_text = sent_item.get("sentence", topic)
        sent_start = sent_item.get("start", 0.0)
        sent_end = sent_item.get("end", sent_start + 3.0)
        slot_duration = max(1.0, sent_end - sent_start)

        clip_filename = f"{safe_topic}_slot{slot_idx:02d}_{role}.mp4"
        clip_path = str(scenes_dir / clip_filename)

        if not force_render and os.path.exists(clip_path) and os.path.getsize(clip_path) > 50000:
            logger.info(f"[HyperFrames] Reusing existing rendered clip for slot {slot_idx}: {clip_path}")
            results[slot_idx] = clip_path
            continue

        logger.info(f"[HyperFrames] Building slot {slot_idx} ({role}, {slot_duration:.2f}s): \"{sent_text[:50]}...\"")

        html_content = generate_hyperframes_html(
            topic=topic,
            sentence_text=sent_text,
            duration=slot_duration,
            scene_role=role,
            config=config,
            slot_idx=slot_idx,
            total_slots=num_sentences,
        )

        rendered_path = render_hyperframes_clip(
            html_content=html_content,
            output_mp4_path=clip_path,
            duration=slot_duration,
            fps=fps,
        )

        if rendered_path and os.path.exists(rendered_path) and os.path.getsize(rendered_path) > 0:
            results[slot_idx] = rendered_path
            logger.info(f"[HyperFrames] Slot {slot_idx} successfully mapped to {rendered_path}")
        else:
            logger.warning(f"[HyperFrames] Failed to render clip for slot {slot_idx}. Keeping original media.")

    logger.info(f"[HyperFrames] Successfully prepared {len(results)}/{len(selected_slots)} HyperFrames scene clips.")
    return results
