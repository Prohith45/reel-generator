"""
Kinetic Explainer Templates - ByteByteGo / KodeKloud Dark Minimalist Visual Engine.
==================================================================================
Provides programmatic HTML/CSS/SVG kinetic animation primitives for end-to-end
technical explainer reels:
  1. Interactive UI / Cursor Action (.cursor click, menu reveal, state toggle)
  2. Token & Data Split (raw stream translates and decomposes into colored bit boxes)
  3. Dynamic Tree / Graph (nodes pop in sequentially, animated vector link drawing)
  4. Comparative Metric Bars (dual horizontal progress meters, count-up badges)
  5. Kinetic Hook (high-impact title card, neon topic badge, kinetic typography)

Strict Design System:
  - Canvas: 1080x1920, background: #0A0B0E
  - Palette: #FF6B8B (Pink), #00E5FF (Cyan), #FFB300 (Amber), #00E676 (Lime), text #F8FAFC
  - Containers: background #141721, border 2px solid <accent>, border-radius 16px
  - Top Safe Zone: y=0 to y=350px reserved for karaoke subtitle overlays (content starts at y=380px)
  - Multi-Stage Timeline: 0-25% Entry, 25-75% Transformation, 75-100% Resolution
"""

import re
import html
from typing import Dict, Any, Optional

# Color Palette Constants
BG_COLOR = "#0A0B0E"
CARD_BG = "#141721"
COLOR_PINK = "#FF6B8B"
COLOR_CYAN = "#00E5FF"
COLOR_AMBER = "#FFB300"
COLOR_LIME = "#00E676"
COLOR_TEXT = "#F8FAFC"
COLOR_MUTED = "#94A3B8"
COLOR_BORDER = "rgba(255, 255, 255, 0.12)"

# Common CSS Stylesheet
BASE_CSS = f"""
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&family=JetBrains+Mono:wght@500;700;800&display=swap');

  html, body {{
    margin: 0;
    padding: 0;
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    background-color: {BG_COLOR};
    background-image: 
      radial-gradient(rgba(0, 229, 255, 0.08) 1.5px, transparent 1.5px),
      linear-gradient(to right, rgba(255, 255, 255, 0.02) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
    background-size: 32px 32px, 80px 80px, 80px 80px;
    font-family: 'Inter', -apple-system, sans-serif;
    color: {COLOR_TEXT};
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

  /* Top Safe Zone: Reserved for Karaoke Subtitles (y=0 to y=350px) */
  .safe-zone-marker {{
    position: absolute;
    top: 0;
    left: 0;
    width: 1080px;
    height: 350px;
    pointer-events: none;
    z-index: 999;
  }}

  /* Main Visual Content Canvas (Strictly y >= 380px) */
  .scene-canvas {{
    position: absolute;
    top: 380px;
    left: 60px;
    width: 960px;
    height: 1460px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
  }}

  /* Dark Rounded Containers */
  .dark-card {{
    background: {CARD_BG};
    border-radius: 16px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6), 0 0 30px rgba(0, 229, 255, 0.08);
    position: relative;
    overflow: hidden;
  }}

  .card-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 24px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    font-family: 'JetBrains Mono', monospace;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 1.5px;
  }}

  .card-dots {{
    display: flex;
    gap: 8px;
  }}
  .dot {{
    width: 12px;
    height: 12px;
    border-radius: 50%;
  }}
  .dot-red {{ background: #FF5F56; }}
  .dot-yellow {{ background: #FFBD2E; }}
  .dot-green {{ background: #27C93F; }}

  /* Badges & Tags */
  .badge {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 18px;
    border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 19px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
  }}

  .badge-cyan {{
    background: rgba(0, 229, 255, 0.12);
    border: 1.5px solid {COLOR_CYAN};
    color: {COLOR_CYAN};
  }}

  .badge-pink {{
    background: rgba(255, 107, 139, 0.12);
    border: 1.5px solid {COLOR_PINK};
    color: {COLOR_PINK};
  }}

  .badge-lime {{
    background: rgba(0, 230, 118, 0.12);
    border: 1.5px solid {COLOR_LIME};
    color: {COLOR_LIME};
  }}

  .badge-amber {{
    background: rgba(255, 179, 0, 0.12);
    border: 1.5px solid {COLOR_AMBER};
    color: {COLOR_AMBER};
  }}

  /* Universal Springs & Timelines */
  @keyframes popIn {{
    0% {{ opacity: 0; transform: scale(0.85) translateY(20px); }}
    70% {{ transform: scale(1.03) translateY(-4px); }}
    100% {{ opacity: 1; transform: scale(1) translateY(0); }}
  }}

  @keyframes pulseGlow {{
    0%, 100% {{ filter: drop-shadow(0 0 12px currentColor); }}
    50% {{ filter: drop-shadow(0 0 28px currentColor); }}
  }}
"""


def _wrap_in_root(body_content: str, duration: float, extra_css: str = "") -> str:
    """Wraps HTML snippet into a standard HyperFrames document."""
    dur_str = f"{duration:.2f}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>Kinetic Reel Scene</title>
  <style>
    {BASE_CSS}
    {extra_css}
  </style>
</head>
<body>
  <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{dur_str}">
    <div id="clip-main" class="clip" data-start="0" data-duration="{dur_str}" data-track-index="0">
      <div class="safe-zone-marker"></div>
      <div class="scene-canvas">
        {body_content}
      </div>
    </div>
  </div>
</body>
</html>"""


# ==============================================================================
# PRIMITIVE 0: KINETIC HOOK (Sentence 0 / Hook Scene)
# ==============================================================================

def render_kinetic_hook_scene(topic: str, sentence_text: str, duration: float) -> str:
    """
    Renders high-impact ByteByteGo opening title card:
    - Glowing neon topic badge
    - Kinetic bold typography
    - Animated architectural visual teaser
    """
    clean_topic = html.escape(topic)
    words = clean_topic.split()
    headline_words = []
    for i, w in enumerate(words):
        if i % 2 == 1:
            headline_words.append(f'<span class="accent-word">{w}</span>')
        else:
            headline_words.append(w)
    headline_html = " ".join(headline_words)

    extra_css = f"""
      .hook-card {{
        width: 940px;
        border: 2px solid {COLOR_CYAN};
        padding: 40px;
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        animation: popIn 0.8s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      .accent-word {{
        color: {COLOR_CYAN};
        text-shadow: 0 0 25px rgba(0, 229, 255, 0.6);
      }}

      .hook-title {{
        font-size: 58px;
        font-weight: 900;
        line-height: 1.15;
        margin: 30px 0 20px 0;
        letter-spacing: -1px;
      }}

      .hook-subtitle {{
        font-size: 26px;
        color: {COLOR_MUTED};
        font-family: 'JetBrains Mono', monospace;
        margin-bottom: 40px;
        letter-spacing: 0.5px;
      }}

      /* Center Animated Architecture Teaser */
      .teaser-box {{
        width: 860px;
        height: 520px;
        background: #0D1017;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        overflow: hidden;
      }}

      .matrix-stream {{
        position: absolute;
        width: 100%;
        height: 100%;
      }}

      .stream-line {{
        stroke-dasharray: 12 24;
        animation: streamFlow 1.2s linear infinite;
      }}

      @keyframes streamFlow {{
        to {{ stroke-dashoffset: -36; }}
      }}

      .pulse-node {{
        animation: nodePulse 2s ease-in-out infinite;
      }}
      @keyframes nodePulse {{
        0%, 100% {{ transform: scale(1); filter: drop-shadow(0 0 8px {COLOR_CYAN}); }}
        50% {{ transform: scale(1.12); filter: drop-shadow(0 0 22px {COLOR_CYAN}); }}
      }}

      .metric-badge-row {{
        display: flex;
        gap: 20px;
        margin-top: 36px;
      }}
    """

    body = f"""
      <div class="dark-card hook-card">
        <div class="badge badge-cyan" style="animation: pulseGlow 2s infinite;">
          <span style="font-size: 22px;">⚡</span> SYSTEM ARCHITECTURE & ALGORITHMS
        </div>
        
        <h1 class="hook-title">{headline_html}</h1>
        <div class="hook-subtitle">VISUAL STEP-BY-STEP EXPLAINER</div>

        <div class="teaser-box">
          <svg width="860" height="520" viewBox="0 0 860 520" class="matrix-stream">
            <defs>
              <linearGradient id="grad-cyan" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="{COLOR_CYAN}" stop-opacity="0.9"/>
                <stop offset="100%" stop-color="{COLOR_PINK}" stop-opacity="0.9"/>
              </linearGradient>
            </defs>
            
            <!-- Connection Bus -->
            <path d="M 120 260 L 320 260 L 430 160 L 640 160 L 740 260" 
                  fill="none" stroke="{COLOR_CYAN}" stroke-width="4" class="stream-line" stroke-opacity="0.8"/>
            <path d="M 320 260 L 430 360 L 640 360 L 740 260" 
                  fill="none" stroke="{COLOR_PINK}" stroke-width="4" class="stream-line" stroke-opacity="0.8"/>

            <!-- Nodes -->
            <g transform="translate(120, 260)">
              <circle r="36" fill="{CARD_BG}" stroke="{COLOR_CYAN}" stroke-width="3" class="pulse-node"/>
              <text text-anchor="middle" dy="7" fill="{COLOR_TEXT}" font-family="JetBrains Mono" font-size="20" font-weight="700">IN</text>
            </g>

            <g transform="translate(430, 160)">
              <rect x="-60" y="-30" width="120" height="60" rx="10" fill="{CARD_BG}" stroke="{COLOR_CYAN}" stroke-width="2"/>
              <text text-anchor="middle" dy="7" fill="{COLOR_CYAN}" font-family="JetBrains Mono" font-size="18" font-weight="700">TREE (0)</text>
            </g>

            <g transform="translate(430, 360)">
              <rect x="-60" y="-30" width="120" height="60" rx="10" fill="{CARD_BG}" stroke="{COLOR_PINK}" stroke-width="2"/>
              <text text-anchor="middle" dy="7" fill="{COLOR_PINK}" font-family="JetBrains Mono" font-size="18" font-weight="700">TREE (1)</text>
            </g>

            <g transform="translate(740, 260)">
              <circle r="36" fill="{CARD_BG}" stroke="{COLOR_LIME}" stroke-width="3" class="pulse-node"/>
              <text text-anchor="middle" dy="7" fill="{COLOR_LIME}" font-family="JetBrains Mono" font-size="20" font-weight="700">OUT</text>
            </g>
          </svg>
        </div>

        <div class="metric-badge-row">
          <div class="badge badge-lime">✓ 100% LOSSLESS</div>
          <div class="badge badge-pink">★ OPTIMAL PREFIX</div>
          <div class="badge badge-amber">⚡ HIGH THROUGHPUT</div>
        </div>
      </div>
    """
    return _wrap_in_root(body, duration, extra_css)


# ==============================================================================
# PRIMITIVE 1: INTERACTIVE UI / CURSOR ACTION (Click, Menu Reveal, State Toggle)
# ==============================================================================

def render_interactive_cursor_scene(topic: str, sentence_text: str, duration: float) -> str:
    """
    Interactive UI / Cursor Action:
    - SVG pointer (.cursor) enters and translates across screen.
    - Clicks target button with transform: scale(0.85) and ripple wave.
    - State changes from INACTIVE/UNCOMPRESSED to ACTIVE/COMPRESSED.
    - Result panel unfolds with resolved data.
    """
    clean_sent = html.escape(sentence_text)
    extra_css = f"""
      .ui-window {{
        width: 940px;
        border: 2px solid {COLOR_CYAN};
        animation: popIn 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      .ui-body {{
        padding: 36px;
        display: flex;
        flex-direction: column;
        gap: 30px;
        position: relative;
      }}

      .control-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #0D1017;
        padding: 24px 30px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
      }}

      .action-btn {{
        background: {COLOR_AMBER};
        color: #000;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 800;
        font-size: 22px;
        padding: 16px 36px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 8px 24px rgba(255, 179, 0, 0.4);
        animation: btnStateChange {duration:.2f}s forwards;
      }}

      /* Cursor Path & Click Animation */
      .svg-cursor-layer {{
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 10;
      }}

      .cursor-pointer {{
        animation: cursorMoveClick {duration:.2f}s cubic-bezier(0.25, 1, 0.5, 1) forwards;
      }}

      @keyframes cursorMoveClick {{
        0% {{ transform: translate(120px, 450px) scale(1); opacity: 0; }}
        20% {{ transform: translate(120px, 450px) scale(1); opacity: 1; }}
        50% {{ transform: translate(660px, 95px) scale(1); opacity: 1; }}
        55% {{ transform: translate(660px, 95px) scale(0.82); }}
        60% {{ transform: translate(660px, 95px) scale(1); }}
        85% {{ transform: translate(720px, 140px) scale(1); opacity: 1; }}
        100% {{ transform: translate(820px, 200px) scale(1); opacity: 0; }}
      }}

      /* Button transforms to Lime 'EXECUTED' on click at ~55% */
      @keyframes btnStateChange {{
        0%, 54% {{
          background: {COLOR_AMBER};
          color: #000;
        }}
        58%, 100% {{
          background: {COLOR_LIME};
          color: #000;
          box-shadow: 0 0 35px rgba(0, 230, 118, 0.7);
        }}
      }}

      /* Dropdown / Result Unfold at 60% */
      .result-panel {{
        background: #0D1017;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 24px;
        animation: unfoldPanel {duration:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      @keyframes unfoldPanel {{
        0%, 55% {{
          opacity: 0;
          transform: translateY(-20px) scale(0.95);
          max-height: 0;
        }}
        65%, 100% {{
          opacity: 1;
          transform: translateY(0) scale(1);
          max-height: 400px;
        }}
      }}

      .data-row {{
        display: flex;
        justify-content: space-between;
        padding: 12px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        font-family: 'JetBrains Mono', monospace;
        font-size: 20px;
      }}
    """

    body = f"""
      <div class="dark-card ui-window">
        <div class="card-header">
          <div class="card-dots">
            <span class="dot dot-red"></span>
            <span class="dot dot-yellow"></span>
            <span class="dot dot-green"></span>
          </div>
          <span style="color: {COLOR_CYAN};">INTERACTIVE CONTROLLER</span>
          <span style="color: {COLOR_MUTED}; font-size: 16px;">v2.4</span>
        </div>

        <div class="ui-body">
          <div class="control-row">
            <div>
              <div style="font-size: 24px; font-weight: 700; margin-bottom: 6px;">Algorithm Execution</div>
              <div style="color: {COLOR_MUTED}; font-family: 'JetBrains Mono', monospace; font-size: 18px;">Target: {html.escape(topic[:30])}</div>
            </div>
            <div class="action-btn">
              <span>⚡ RUN PIPELINE</span>
            </div>
          </div>

          <!-- Unfolded Result Panel -->
          <div class="result-panel">
            <div style="color: {COLOR_LIME}; font-weight: 700; font-size: 22px; margin-bottom: 16px; display: flex; align-items: center; gap: 10px;">
              <span>✓ EXECUTION COMPLETED</span>
              <span class="badge badge-lime" style="padding: 4px 12px; font-size: 14px;">STATUS: ACTIVE</span>
            </div>
            <div class="data-row">
              <span style="color: {COLOR_MUTED};">Input Operation:</span>
              <span style="color: {COLOR_TEXT};">Symbol Frequency Scan</span>
            </div>
            <div class="data-row">
              <span style="color: {COLOR_MUTED};">Prefix Constraint:</span>
              <span style="color: {COLOR_CYAN}; font-weight: 700;">Unambiguous Stream</span>
            </div>
            <div class="data-row" style="border-bottom: none;">
              <span style="color: {COLOR_MUTED};">Optimization:</span>
              <span style="color: {COLOR_PINK}; font-weight: 700;">Entropy Bounded</span>
            </div>
          </div>

          <!-- Descriptive Subtitle Card -->
          <div style="padding: 18px 24px; background: rgba(0, 229, 255, 0.06); border-left: 4px solid {COLOR_CYAN}; border-radius: 8px; font-size: 20px; line-height: 1.4;">
            {clean_sent}
          </div>

          <!-- SVG Pointer Cursor -->
          <svg class="svg-cursor-layer" viewBox="0 0 940 500">
            <g class="cursor-pointer">
              <!-- Cursor Arrow -->
              <path d="M 0 0 L 0 32 L 8 24 L 18 36 L 24 33 L 14 21 L 26 21 Z" 
                    fill="{COLOR_PINK}" stroke="#FFFFFF" stroke-width="2" filter="drop-shadow(0 4px 10px rgba(0,0,0,0.8))"/>
              <!-- Ripple Wave upon click -->
              <circle cx="0" cy="0" r="28" fill="none" stroke="{COLOR_CYAN}" stroke-width="3" opacity="0">
                <animate attributeName="r" values="6;36" dur="0.6s" begin="{duration * 0.55:.2f}s" fill="freeze"/>
                <animate attributeName="opacity" values="1;0" dur="0.6s" begin="{duration * 0.55:.2f}s" fill="freeze"/>
              </circle>
            </g>
          </svg>
        </div>
      </div>
    """
    return _wrap_in_root(body, duration, extra_css)


# ==============================================================================
# PRIMITIVE 2: TOKEN & DATA SPLIT (Decomposes String into Colored Frequency Tokens)
# ==============================================================================

def render_token_split_scene(topic: str, sentence_text: str, duration: float) -> str:
    """
    Token & Data Split:
    - Raw input data block enters at 0-25%.
    - Translates forward and breaks into discrete colored token boxes at 25-75%.
    - Tokens slide along designated paths into frequency buckets.
    - Assigned binary prefix bits (0, 10, 110) illuminate beneath each token at 75-100%.
    """
    clean_sent = html.escape(sentence_text)
    extra_css = f"""
      .split-window {{
        width: 940px;
        border: 2px solid {COLOR_PINK};
        animation: popIn 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      .split-body {{
        padding: 36px;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 30px;
      }}

      /* Initial Input Stream Block */
      .raw-stream-card {{
        width: 860px;
        background: #0D1017;
        border: 2px dashed rgba(255, 255, 255, 0.2);
        border-radius: 14px;
        padding: 24px;
        text-align: center;
        animation: streamEntry {duration:.2f}s ease-in-out forwards;
      }}

      @keyframes streamEntry {{
        0% {{ opacity: 0; transform: translateY(-20px); }}
        20%, 30% {{ opacity: 1; transform: translateY(0); }}
        45%, 100% {{ opacity: 0.35; transform: scale(0.96); }}
      }}

      .token-grid {{
        display: flex;
        gap: 16px;
        justify-content: center;
        margin-top: 15px;
      }}

      /* Individual Animated Split Tokens */
      .token-box {{
        padding: 16px 20px;
        border-radius: 12px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 24px;
        font-weight: 800;
        text-align: center;
        display: flex;
        flex-direction: column;
        gap: 8px;
        animation: tokenDisperse {duration:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      @keyframes tokenDisperse {{
        0%, 30% {{
          opacity: 0;
          transform: translateY(-40px) scale(0.7);
        }}
        50%, 75% {{
          opacity: 1;
          transform: translateY(0) scale(1);
        }}
        100% {{
          opacity: 1;
          transform: translateY(0) scale(1);
        }}
      }}

      /* Frequency & Bit Tag */
      .bit-tag {{
        font-size: 18px;
        padding: 4px 10px;
        border-radius: 6px;
        background: rgba(0, 0, 0, 0.5);
        color: #FFF;
        animation: bitLightUp {duration:.2f}s forwards;
      }}

      @keyframes bitLightUp {{
        0%, 70% {{ opacity: 0; transform: scale(0.5); }}
        80%, 100% {{ opacity: 1; transform: scale(1); box-shadow: 0 0 16px currentColor; }}
      }}
    """

    body = f"""
      <div class="dark-card split-window">
        <div class="card-header">
          <div class="card-dots">
            <span class="dot dot-red"></span>
            <span class="dot dot-yellow"></span>
            <span class="dot dot-green"></span>
          </div>
          <span style="color: {COLOR_PINK};">DATA STREAM TOKENIZATION</span>
          <span class="badge badge-pink" style="padding: 4px 12px; font-size: 14px;">PHASE: SPLIT</span>
        </div>

        <div class="split-body">
          <!-- Top Input Stream -->
          <div class="raw-stream-card">
            <div style="color: {COLOR_MUTED}; font-family: 'JetBrains Mono'; font-size: 16px; margin-bottom: 8px;">UNCOMPRESSED INPUT STREAM</div>
            <div style="font-family: 'JetBrains Mono'; font-size: 38px; font-weight: 800; letter-spacing: 10px; color: {COLOR_TEXT};">
              A B R A C A D A B R A
            </div>
          </div>

          <div style="color: {COLOR_CYAN}; font-family: 'JetBrains Mono'; font-size: 20px; font-weight: 700;">
            ⬇ DECOMPOSE INTO FREQUENCY TOKENS ⬇
          </div>

          <!-- Tokens Dispersing into Frequency Buckets -->
          <div class="token-grid">
            <div class="token-box" style="background: rgba(0, 229, 255, 0.15); border: 2px solid {COLOR_CYAN}; color: {COLOR_CYAN};">
              <span>'A'</span>
              <span style="font-size: 15px; color: {COLOR_MUTED};">FREQ: 5</span>
              <div class="bit-tag" style="border: 1px solid {COLOR_CYAN};">BIT: 0</div>
            </div>

            <div class="token-box" style="background: rgba(255, 107, 139, 0.15); border: 2px solid {COLOR_PINK}; color: {COLOR_PINK};">
              <span>'B'</span>
              <span style="font-size: 15px; color: {COLOR_MUTED};">FREQ: 2</span>
              <div class="bit-tag" style="border: 1px solid {COLOR_PINK};">BIT: 10</div>
            </div>

            <div class="token-box" style="background: rgba(255, 179, 0, 0.15); border: 2px solid {COLOR_AMBER}; color: {COLOR_AMBER};">
              <span>'R'</span>
              <span style="font-size: 15px; color: {COLOR_MUTED};">FREQ: 2</span>
              <div class="bit-tag" style="border: 1px solid {COLOR_AMBER};">BIT: 110</div>
            </div>

            <div class="token-box" style="background: rgba(0, 230, 118, 0.15); border: 2px solid {COLOR_LIME}; color: {COLOR_LIME};">
              <span>'C'</span>
              <span style="font-size: 15px; color: {COLOR_MUTED};">FREQ: 1</span>
              <div class="bit-tag" style="border: 1px solid {COLOR_LIME};">BIT: 1110</div>
            </div>

            <div class="token-box" style="background: rgba(224, 64, 251, 0.15); border: 2px solid #E040FB; color: #E040FB;">
              <span>'D'</span>
              <span style="font-size: 15px; color: {COLOR_MUTED};">FREQ: 1</span>
              <div class="bit-tag" style="border: 1px solid #E040FB;">BIT: 1111</div>
            </div>
          </div>

          <!-- Resolution Summary Box -->
          <div style="width: 860px; background: #0D1017; border-radius: 12px; padding: 22px; border-left: 4px solid {COLOR_PINK};">
            <div style="color: {COLOR_PINK}; font-family: 'JetBrains Mono'; font-weight: 700; font-size: 18px; margin-bottom: 6px;">
              ★ VARIABLE LENGTH ENCODING
            </div>
            <div style="font-size: 19px; line-height: 1.4; color: {COLOR_TEXT};">
              {clean_sent}
            </div>
          </div>
        </div>
      </div>
    """
    return _wrap_in_root(body, duration, extra_css)


# ==============================================================================
# PRIMITIVE 3: DYNAMIC TREE / GRAPH (Animated Vector Node Drawing & Traversal)
# ==============================================================================

def render_dynamic_tree_scene(topic: str, sentence_text: str, duration: float) -> str:
    """
    Dynamic Tree / Graph:
    - Root and leaf nodes appear with spring pop transforms at 0-25%.
    - Vector links draw dynamically via SVG stroke-dashoffset at 25-75%.
    - Branch labels ('0' and '1') illuminate along paths.
    - Highlight packet traverses path and illuminates target code badge at 75-100%.
    """
    clean_sent = html.escape(sentence_text)
    extra_css = f"""
      .tree-window {{
        width: 940px;
        border: 2px solid {COLOR_LIME};
        animation: popIn 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      .tree-body {{
        padding: 30px;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 24px;
      }}

      /* SVG Animated Branch Links */
      .tree-svg {{
        width: 860px;
        height: 560px;
        background: #0D1017;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.08);
      }}

      .branch-link {{
        stroke-dasharray: 200;
        stroke-dashoffset: 200;
        animation: drawBranch {duration:.2f}s cubic-bezier(0.4, 0, 0.2, 1) forwards;
      }}

      @keyframes drawBranch {{
        0%, 25% {{ stroke-dashoffset: 200; }}
        65%, 100% {{ stroke-dashoffset: 0; }}
      }}

      /* Node Appear Animation */
      .tree-node {{
        animation: nodeSpring {duration:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      @keyframes nodeSpring {{
        0% {{ opacity: 0; transform: scale(0); }}
        30%, 100% {{ opacity: 1; transform: scale(1); }}
      }}

      /* Active Traversal Packet */
      .pulse-packet {{
        animation: pulsePacketAnim 1.5s infinite;
      }}
      @keyframes pulsePacketAnim {{
        0%, 100% {{ filter: drop-shadow(0 0 8px {COLOR_CYAN}); }}
        50% {{ filter: drop-shadow(0 0 20px {COLOR_CYAN}); }}
      }}
    """

    body = f"""
      <div class="dark-card tree-window">
        <div class="card-header">
          <div class="card-dots">
            <span class="dot dot-red"></span>
            <span class="dot dot-yellow"></span>
            <span class="dot dot-green"></span>
          </div>
          <span style="color: {COLOR_LIME};">BINARY PREFIX TREE</span>
          <span class="badge badge-lime" style="padding: 4px 12px; font-size: 14px;">OPTIMAL GRAPH</span>
        </div>

        <div class="tree-body">
          <svg class="tree-svg" viewBox="0 0 860 560">
            <defs>
              <filter id="glow-lime">
                <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
                <feMerge>
                  <feMergeNode in="coloredBlur"/>
                  <feMergeNode in="SourceGraphic"/>
                </feMerge>
              </filter>
            </defs>

            <!-- Vector Branches -->
            <!-- Root (430, 80) -> Left (230, 220) -->
            <path d="M 430 80 L 230 220" fill="none" stroke="{COLOR_CYAN}" stroke-width="4" class="branch-link"/>
            <text x="310" y="140" fill="{COLOR_CYAN}" font-family="JetBrains Mono" font-size="22" font-weight="800">0</text>

            <!-- Root (430, 80) -> Right (630, 220) -->
            <path d="M 430 80 L 630 220" fill="none" stroke="{COLOR_PINK}" stroke-width="4" class="branch-link"/>
            <text x="540" y="140" fill="{COLOR_PINK}" font-family="JetBrains Mono" font-size="22" font-weight="800">1</text>

            <!-- Right (630, 220) -> Sub-Left (520, 360) -->
            <path d="M 630 220 L 520 360" fill="none" stroke="{COLOR_CYAN}" stroke-width="3" class="branch-link"/>
            <text x="560" y="280" fill="{COLOR_CYAN}" font-family="JetBrains Mono" font-size="20" font-weight="800">0</text>

            <!-- Right (630, 220) -> Sub-Right (740, 360) -->
            <path d="M 630 220 L 740 360" fill="none" stroke="{COLOR_PINK}" stroke-width="3" class="branch-link"/>
            <text x="695" y="280" fill="{COLOR_PINK}" font-family="JetBrains Mono" font-size="20" font-weight="800">1</text>

            <!-- Sub-Right (740, 360) -> Sub-Left (670, 480) & Sub-Right (800, 480) -->
            <path d="M 740 360 L 670 480" fill="none" stroke="{COLOR_CYAN}" stroke-width="3" class="branch-link"/>
            <path d="M 740 360 L 800 480" fill="none" stroke="{COLOR_PINK}" stroke-width="3" class="branch-link"/>

            <!-- Dynamic Traversal Packet (Glowing Cyan Circle along Root->Left) -->
            <circle cx="0" cy="0" r="10" fill="{COLOR_CYAN}" class="pulse-packet">
              <animateMotion path="M 430 80 L 230 220" dur="1.2s" repeatCount="indefinite" begin="{duration * 0.4:.2f}s"/>
            </circle>

            <!-- Nodes -->
            <!-- ROOT NODE -->
            <g transform="translate(430, 80)" class="tree-node">
              <circle r="34" fill="{CARD_BG}" stroke="{COLOR_TEXT}" stroke-width="3"/>
              <text text-anchor="middle" dy="7" fill="{COLOR_TEXT}" font-family="JetBrains Mono" font-size="18" font-weight="700">∑: 11</text>
            </g>

            <!-- LEAF 'A' (Most frequent -> Shortest code 0) -->
            <g transform="translate(230, 220)" class="tree-node">
              <rect x="-55" y="-35" width="110" height="70" rx="14" fill="{CARD_BG}" stroke="{COLOR_CYAN}" stroke-width="3" filter="url(#glow-lime)"/>
              <text text-anchor="middle" dy="-4" fill="{COLOR_CYAN}" font-family="JetBrains Mono" font-size="24" font-weight="800">'A' [5]</text>
              <text text-anchor="middle" dy="22" fill="{COLOR_TEXT}" font-family="JetBrains Mono" font-size="16" font-weight="700">CODE: 0</text>
            </g>

            <!-- INTERNAL NODE (6) -->
            <g transform="translate(630, 220)" class="tree-node">
              <circle r="28" fill="{CARD_BG}" stroke="{COLOR_PINK}" stroke-width="2"/>
              <text text-anchor="middle" dy="6" fill="{COLOR_PINK}" font-family="JetBrains Mono" font-size="17" font-weight="700">6</text>
            </g>

            <!-- LEAF 'B' -->
            <g transform="translate(520, 360)" class="tree-node">
              <rect x="-45" y="-30" width="90" height="60" rx="12" fill="{CARD_BG}" stroke="{COLOR_AMBER}" stroke-width="2"/>
              <text text-anchor="middle" dy="-2" fill="{COLOR_AMBER}" font-family="JetBrains Mono" font-size="20" font-weight="800">'B' [2]</text>
              <text text-anchor="middle" dy="20" fill="{COLOR_TEXT}" font-family="JetBrains Mono" font-size="14">10</text>
            </g>

            <!-- INTERNAL NODE (4) -->
            <g transform="translate(740, 360)" class="tree-node">
              <circle r="26" fill="{CARD_BG}" stroke="{COLOR_PINK}" stroke-width="2"/>
              <text text-anchor="middle" dy="6" fill="{COLOR_PINK}" font-family="JetBrains Mono" font-size="16" font-weight="700">4</text>
            </g>

            <!-- LEAF 'R' -->
            <g transform="translate(670, 480)" class="tree-node">
              <rect x="-40" y="-26" width="80" height="52" rx="10" fill="{CARD_BG}" stroke="{COLOR_LIME}" stroke-width="2"/>
              <text text-anchor="middle" dy="-2" fill="{COLOR_LIME}" font-family="JetBrains Mono" font-size="18" font-weight="800">'R' [2]</text>
              <text text-anchor="middle" dy="18" fill="{COLOR_TEXT}" font-family="JetBrains Mono" font-size="13">110</text>
            </g>

            <!-- LEAF 'C/D' -->
            <g transform="translate(800, 480)" class="tree-node">
              <rect x="-40" y="-26" width="80" height="52" rx="10" fill="{CARD_BG}" stroke="#E040FB" stroke-width="2"/>
              <text text-anchor="middle" dy="-2" fill="#E040FB" font-family="JetBrains Mono" font-size="18" font-weight="800">'C/D'</text>
              <text text-anchor="middle" dy="18" fill="{COLOR_TEXT}" font-family="JetBrains Mono" font-size="13">111x</text>
            </g>
          </svg>

          <!-- Descriptive Text Card -->
          <div style="width: 860px; background: #0D1017; border-radius: 12px; padding: 22px; border-left: 4px solid {COLOR_LIME};">
            <div style="font-size: 19px; line-height: 1.4; color: {COLOR_TEXT};">
              {clean_sent}
            </div>
          </div>
        </div>
      </div>
    """
    return _wrap_in_root(body, duration, extra_css)


# ==============================================================================
# PRIMITIVE 4: COMPARATIVE METRIC BARS (Progress Meters & Percentage Badges)
# ==============================================================================

def render_comparative_metrics_scene(topic: str, sentence_text: str, duration: float) -> str:
    """
    Comparative Metric Bars:
    - Dual horizontal progress bars growing from 0% to target at 25-75%.
    - Standard 8-bit uncompressed vs Optimized variable Huffman code.
    - Highlight badge bursts in at 75-100% ('74% COMPRESSION SAVINGS').
    """
    clean_sent = html.escape(sentence_text)
    extra_css = f"""
      .metrics-window {{
        width: 940px;
        border: 2px solid {COLOR_AMBER};
        animation: popIn 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      .metrics-body {{
        padding: 36px;
        display: flex;
        flex-direction: column;
        gap: 32px;
      }}

      .meter-card {{
        background: #0D1017;
        border-radius: 14px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.08);
      }}

      .meter-header {{
        display: flex;
        justify-content: space-between;
        margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 20px;
        font-weight: 700;
      }}

      .progress-track {{
        width: 100%;
        height: 38px;
        background: rgba(255, 255, 255, 0.06);
        border-radius: 8px;
        overflow: hidden;
        position: relative;
      }}

      /* Before Bar (100% Full) */
      .bar-uncompressed {{
        height: 100%;
        background: linear-gradient(90deg, #475569, #64748B);
        border-radius: 8px;
        animation: barGrowFull {duration:.2f}s cubic-bezier(0.25, 1, 0.5, 1) forwards;
      }}

      @keyframes barGrowFull {{
        0%, 25% {{ width: 0%; }}
        70%, 100% {{ width: 100%; }}
      }}

      /* After Bar (Compressed 26%) */
      .bar-compressed {{
        height: 100%;
        background: linear-gradient(90deg, {COLOR_CYAN}, {COLOR_LIME});
        border-radius: 8px;
        box-shadow: 0 0 25px rgba(0, 230, 118, 0.5);
        animation: barGrowComp {duration:.2f}s cubic-bezier(0.25, 1, 0.5, 1) forwards;
      }}

      @keyframes barGrowComp {{
        0%, 25% {{ width: 0%; }}
        70%, 100% {{ width: 26%; }}
      }}

      /* Big Resolution Badge at 75% */
      .resolution-badge-card {{
        background: rgba(0, 230, 118, 0.1);
        border: 2px solid {COLOR_LIME};
        border-radius: 14px;
        padding: 26px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        animation: burstCallout {duration:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
      }}

      @keyframes burstCallout {{
        0%, 70% {{ opacity: 0; transform: scale(0.85); }}
        80%, 100% {{ opacity: 1; transform: scale(1); box-shadow: 0 0 35px rgba(0, 230, 118, 0.4); }}
      }}
    """

    body = f"""
      <div class="dark-card metrics-window">
        <div class="card-header">
          <div class="card-dots">
            <span class="dot dot-red"></span>
            <span class="dot dot-yellow"></span>
            <span class="dot dot-green"></span>
          </div>
          <span style="color: {COLOR_AMBER};">EFFICIENCY BENCHMARK</span>
          <span class="badge badge-amber" style="padding: 4px 12px; font-size: 14px;">METRICS</span>
        </div>

        <div class="metrics-body">
          <!-- Uncompressed Bar -->
          <div class="meter-card">
            <div class="meter-header">
              <span style="color: {COLOR_MUTED};">STANDARD 8-BIT FIXED ENCODING</span>
              <span style="color: {COLOR_MUTED};">88 BITS (100%)</span>
            </div>
            <div class="progress-track">
              <div class="bar-uncompressed"></div>
            </div>
          </div>

          <!-- Huffman Compressed Bar -->
          <div class="meter-card">
            <div class="meter-header">
              <span style="color: {COLOR_CYAN};">HUFFMAN VARIABLE PREFIX ENCODING</span>
              <span style="color: {COLOR_LIME}; font-weight: 800;">23 BITS (26%)</span>
            </div>
            <div class="progress-track">
              <div class="bar-compressed"></div>
            </div>
          </div>

          <!-- Highlight Resolution Callout -->
          <div class="resolution-badge-card">
            <div>
              <div style="color: {COLOR_MUTED}; font-family: 'JetBrains Mono'; font-size: 16px; margin-bottom: 4px;">STORAGE SAVINGS</div>
              <div style="font-size: 42px; font-weight: 900; color: {COLOR_LIME}; font-family: 'JetBrains Mono';">
                74% SPACE SAVED
              </div>
            </div>
            <div style="text-align: right;">
              <div class="badge badge-lime" style="font-size: 22px; padding: 10px 24px;">3.8x RATIO</div>
              <div style="color: {COLOR_MUTED}; font-size: 15px; margin-top: 6px;">Zero Quality Loss</div>
            </div>
          </div>

          <!-- Summary Subtitle -->
          <div style="background: #0D1017; border-radius: 12px; padding: 22px; border-left: 4px solid {COLOR_AMBER};">
            <div style="font-size: 19px; line-height: 1.4; color: {COLOR_TEXT};">
              {clean_sent}
            </div>
          </div>
        </div>
      </div>
    """
    return _wrap_in_root(body, duration, extra_css)


# ==============================================================================
# SMART PRIMITIVE SELECTOR
# ==============================================================================

def select_kinetic_primitive(sentence_text: str, slot_idx: int, total_slots: int, topic: str) -> str:
    """
    Selects the optimal kinetic primitive based on slot position and keyword semantics.
    """
    if slot_idx == 0:
        return "hook"

    text_lower = (sentence_text + " " + topic).lower()

    # Final slot or metric keywords -> Comparative Metric Bars
    is_last = (slot_idx == total_slots - 1)
    metric_keywords = ["percent", "ratio", "faster", "saved", "saving", "efficiency", "compare", "size", "benchmark", "vs", "gain", "smaller", "reduction"]
    if is_last or any(k in text_lower for k in metric_keywords):
        return "comparative_metrics"

    # Tree / Graph hierarchy keywords
    tree_keywords = ["tree", "node", "branch", "leaf", "graph", "hierarchy", "path", "network", "traverse", "link", "root", "binary", "prefix"]
    if any(k in text_lower for k in tree_keywords):
        return "dynamic_tree"

    # Token / Data split / Frequency keywords
    token_keywords = ["split", "token", "byte", "bit", "character", "frequency", "encode", "divide", "separate", "decompose", "stream", "packet", "chunk", "symbol"]
    if any(k in text_lower for k in token_keywords):
        return "token_split"

    # Interactive / UI / Action keywords
    action_keywords = ["click", "select", "interface", "step", "trigger", "execute", "cursor", "input", "choose", "table", "lookup", "button", "switch", "control"]
    if any(k in text_lower for k in action_keywords):
        return "interactive_cursor"

    # Fallback rotation across the primitives for diversity
    rotation = ["token_split", "dynamic_tree", "interactive_cursor", "comparative_metrics"]
    return rotation[(slot_idx - 1) % len(rotation)]


def get_kinetic_scene_html(topic: str, sentence_text: str, duration: float, slot_idx: int, total_slots: int) -> str:
    """
    Generates the complete ByteByteGo kinetic explainer HTML for any sentence slot.
    """
    primitive = select_kinetic_primitive(sentence_text, slot_idx, total_slots, topic)
    if primitive == "hook":
        return render_kinetic_hook_scene(topic, sentence_text, duration)
    elif primitive == "token_split":
        return render_token_split_scene(topic, sentence_text, duration)
    elif primitive == "dynamic_tree":
        return render_dynamic_tree_scene(topic, sentence_text, duration)
    elif primitive == "interactive_cursor":
        return render_interactive_cursor_scene(topic, sentence_text, duration)
    elif primitive == "comparative_metrics":
        return render_comparative_metrics_scene(topic, sentence_text, duration)
    return render_kinetic_hook_scene(topic, sentence_text, duration)
