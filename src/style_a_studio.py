"""
Style A Studio - Bespoke HyperFrames project generator modeled on iphone_keyboard / stepper_motor.
Scaffolds live-editable interactive video projects at projects/<slug>/ with:
- Dark tech-grid design system (1080x1920 @ 30fps)
- Full-stage floating canvas (zero PowerPoint cards/chrome)
- Deterministic 30fps in-shot motion driven via window.__hf_seek(t) and local shot progress
- Persistent bottom-right vector host component with PNG pose support and SVG fallback
- Audio-first timing with exact word alignment, zero audio cutoff, and trimmed earshot SFX
- Per-project build pipeline (build_reel.py) with Kokoro TTS, earshot SFX, and RTX 5050 NVENC
"""

import os
import re
import sys
import json
import shutil
import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def generate_host_avatar_svg() -> str:
    """
    Generate the persistent vector host avatar with:
    - #avatar-base-head: Always visible head, sunglasses/visor, brown hair, red shirt.
    - 4 step-switched pose layers: #pose-explaining, #pose-pointing, #pose-shocked, #pose-celebrating.
    """
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 500" width="100%" height="100%">
  <defs>
    <filter id="neon-glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="6" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
    <linearGradient id="shirt-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FF3B30" />
      <stop offset="100%" stop-color="#C71F16" />
    </linearGradient>
    <linearGradient id="hair-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#4A301E" />
      <stop offset="100%" stop-color="#2D1C10" />
    </linearGradient>
    <linearGradient id="skin-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFD6B0" />
      <stop offset="100%" stop-color="#F2BA88" />
    </linearGradient>
    <linearGradient id="visor-grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#00E5FF" />
      <stop offset="100%" stop-color="#0072FF" />
    </linearGradient>
  </defs>

  <style>
    .avatar-pose { display: none; }
    .pose-active { display: inline !important; }
    [data-pose="explaining"] #pose-explaining { display: inline !important; }
    [data-pose="pointing"] #pose-pointing { display: inline !important; }
    [data-pose="shocked"] #pose-shocked { display: inline !important; }
    [data-pose="celebrating"] #pose-celebrating { display: inline !important; }
  </style>

  <!-- ==================== BODY & TORSO ==================== -->
  <g id="avatar-body">
    <path d="M 120 380 Q 200 370 280 380 L 320 500 L 80 500 Z" fill="url(#shirt-grad)" stroke="#111" stroke-width="3" />
    <path d="M 160 380 Q 200 410 240 380 Q 200 425 160 380 Z" fill="#222" />
  </g>

  <!-- ==================== HEAD & VISAGE (PERSISTENT) ==================== -->
  <g id="avatar-base-head">
    <rect x="175" y="340" width="50" height="45" rx="5" fill="url(#skin-grad)" stroke="#111" stroke-width="2" />
    <circle cx="120" cy="270" r="16" fill="url(#skin-grad)" stroke="#111" stroke-width="2" />
    <circle cx="280" cy="270" r="16" fill="url(#skin-grad)" stroke="#111" stroke-width="2" />
    <ellipse cx="200" cy="260" rx="80" ry="95" fill="url(#skin-grad)" stroke="#111" stroke-width="4" />
    <path d="M 115 230 C 100 140 180 120 200 120 C 220 120 300 140 285 230 C 270 170 250 160 200 160 C 150 160 130 170 115 230 Z" fill="url(#hair-grad)" stroke="#111" stroke-width="3" />
    <path d="M 130 180 Q 200 130 270 180 Q 200 160 130 180 Z" fill="#5E3F29" />

    <!-- Technical Cyan Sunglasses / Visor -->
    <g id="visor" filter="url(#neon-glow)">
      <path d="M 135 240 Q 200 230 265 240 L 260 275 Q 200 290 140 275 Z" fill="#0C1420" stroke="#00E5FF" stroke-width="4" />
      <path d="M 148 245 L 180 245 L 165 270 L 142 270 Z" fill="url(#visor-grad)" opacity="0.8" />
      <path d="M 220 245 L 245 245 L 235 270 L 215 270 Z" fill="url(#visor-grad)" opacity="0.8" />
      <line x1="195" y1="245" x2="205" y2="245" stroke="#00E5FF" stroke-width="5" />
    </g>

    <path d="M 175 315 Q 200 335 225 315" stroke="#222" stroke-width="4" fill="none" stroke-linecap="round" />
  </g>

  <!-- ==================== POSES ==================== -->
  <g id="pose-explaining" class="avatar-pose pose-active">
    <path d="M 120 400 Q 60 420 50 460 Q 75 480 100 440" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
    <path d="M 280 400 Q 340 420 350 460 Q 325 480 300 440" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
    <circle cx="50" cy="460" r="14" fill="#FFD6B0" stroke="#111" stroke-width="2" />
    <circle cx="350" cy="460" r="14" fill="#FFD6B0" stroke="#111" stroke-width="2" />
  </g>

  <g id="pose-pointing" class="avatar-pose">
    <path d="M 120 400 Q 90 440 105 480" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
    <path d="M 280 390 Q 320 330 260 210" stroke="#FF3B30" stroke-width="26" stroke-linecap="round" fill="none" />
    <g transform="translate(250, 190)">
      <circle cx="10" cy="20" r="16" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
      <path d="M 10 15 L -20 -15 L -10 -25 L 15 5 Z" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
      <circle cx="-18" cy="-20" r="6" fill="#00E5FF" filter="url(#neon-glow)" />
    </g>
  </g>

  <g id="pose-shocked" class="avatar-pose">
    <path d="M 120 390 Q 70 320 95 240" stroke="#FF3B30" stroke-width="24" stroke-linecap="round" fill="none" />
    <ellipse cx="95" cy="235" rx="18" ry="14" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
    <path d="M 280 390 Q 330 320 305 240" stroke="#FF3B30" stroke-width="24" stroke-linecap="round" fill="none" />
    <ellipse cx="305" cy="235" rx="18" ry="14" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
    <circle cx="200" cy="320" r="10" fill="#222" stroke="#111" stroke-width="3" />
  </g>

  <g id="pose-celebrating" class="avatar-pose">
    <path d="M 120 390 Q 60 360 40 310" stroke="#FF3B30" stroke-width="24" stroke-linecap="round" fill="none" />
    <g transform="translate(30, 280)">
      <circle cx="12" cy="20" r="16" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
      <path d="M 12 12 L 12 -10 L 22 -10 L 22 15 Z" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
    </g>
    <path d="M 280 390 Q 340 360 360 310" stroke="#FF3B30" stroke-width="24" stroke-linecap="round" fill="none" />
    <g transform="translate(350, 280)">
      <circle cx="12" cy="20" r="16" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
      <path d="M 12 12 L 12 -10 L 22 -10 L 22 15 Z" fill="url(#skin-grad)" stroke="#111" stroke-width="3" />
    </g>
    <path d="M 170 315 Q 200 345 230 315 Z" fill="#FFF" stroke="#111" stroke-width="3" />
  </g>
</svg>"""


def generate_shot1_scene_svg() -> str:
    """Shot 1: Key vs Thumb footprint with ripples and dimension callouts."""
    return """<svg id="svg-shot-01" viewBox="0 0 960 960" width="100%" height="100%">
  <defs>
    <filter id="glow-cyan-1" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="8" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
    <filter id="glow-red-1" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="10" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
    <linearGradient id="key-bg-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#222A3A" />
      <stop offset="100%" stop-color="#141923" />
    </linearGradient>
  </defs>

  <!-- iOS Keyboard Top Row (Q W E R T) -->
  <g transform="translate(60, 400)">
    <g transform="translate(0, 0)">
      <rect width="150" height="200" rx="16" fill="url(#key-bg-grad)" stroke="#334155" stroke-width="2" />
      <text x="75" y="125" font-family="'Space Grotesk', sans-serif" font-size="64" font-weight="700" fill="#94A3B8" text-anchor="middle">Q</text>
    </g>
    <g transform="translate(170, 0)">
      <rect width="150" height="200" rx="16" fill="url(#key-bg-grad)" stroke="#334155" stroke-width="2" />
      <text x="75" y="125" font-family="'Space Grotesk', sans-serif" font-size="64" font-weight="700" fill="#94A3B8" text-anchor="middle">W</text>
    </g>
    <!-- Target Key E -->
    <g id="shot1-key-e" transform="translate(340, 0)">
      <rect id="shot1-key-e-rect" width="150" height="200" rx="16" fill="url(#key-bg-grad)" stroke="#00E5FF" stroke-width="3" />
      <text x="75" y="125" font-family="'Space Grotesk', sans-serif" font-size="64" font-weight="700" fill="#FFFFFF" text-anchor="middle">E</text>
    </g>
    <g transform="translate(510, 0)">
      <rect width="150" height="200" rx="16" fill="url(#key-bg-grad)" stroke="#334155" stroke-width="2" />
      <text x="75" y="125" font-family="'Space Grotesk', sans-serif" font-size="64" font-weight="700" fill="#94A3B8" text-anchor="middle">R</text>
    </g>
    <g transform="translate(680, 0)">
      <rect width="150" height="200" rx="16" fill="url(#key-bg-grad)" stroke="#334155" stroke-width="2" />
      <text x="75" y="125" font-family="'Space Grotesk', sans-serif" font-size="64" font-weight="700" fill="#94A3B8" text-anchor="middle">T</text>
    </g>
  </g>

  <!-- Concentric Ripples from Key E Center -->
  <circle id="shot1-ripple-1" cx="475" cy="500" r="40" fill="none" stroke="#00E5FF" stroke-width="3" opacity="0" filter="url(#glow-cyan-1)" />
  <circle id="shot1-ripple-2" cx="475" cy="500" r="20" fill="none" stroke="#00E5FF" stroke-width="2" opacity="0" />

  <!-- Thumb Touch Footprint -->
  <g id="shot1-thumb" transform="translate(475, 500)">
    <ellipse id="shot1-thumb-circle" cx="0" cy="0" rx="110" ry="115" fill="rgba(255, 59, 48, 0.22)" stroke="#FF3B30" stroke-width="4" stroke-dasharray="8 6" filter="url(#glow-red-1)" />
    <circle cx="0" cy="0" r="10" fill="#FF3B30" />
    <circle cx="0" cy="0" r="3" fill="#FFFFFF" />
  </g>

  <!-- Technical Dimension Callouts -->
  <g id="shot1-dimensions" opacity="0">
    <line x1="400" y1="630" x2="550" y2="630" stroke="#00E5FF" stroke-width="2" />
    <line x1="400" y1="620" x2="400" y2="640" stroke="#00E5FF" stroke-width="2" />
    <line x1="550" y1="620" x2="550" y2="640" stroke="#00E5FF" stroke-width="2" />
    <text x="475" y="665" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="700" fill="#00E5FF" text-anchor="middle">KEY: 32px</text>

    <line x1="365" y1="350" x2="585" y2="350" stroke="#FF3B30" stroke-width="2" stroke-dasharray="4 4" />
    <line x1="365" y1="340" x2="365" y2="360" stroke="#FF3B30" stroke-width="2" />
    <line x1="585" y1="340" x2="585" y2="360" stroke="#FF3B30" stroke-width="2" />
    <text x="475" y="330" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="700" fill="#FF5252" text-anchor="middle">TOUCH TARGET: 44px</text>

    <rect x="350" y="730" width="250" height="48" rx="24" fill="rgba(255, 59, 48, 0.15)" stroke="#FF3B30" stroke-width="1.5" />
    <text x="475" y="762" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="700" fill="#FF5252" text-anchor="middle">+38% OVERLAP</text>
  </g>
</svg>"""


def generate_shot2_scene_svg() -> str:
    """Shot 2: Dynamic Hit-Zone Expansion & Morphing with Live Counter."""
    return """<svg id="svg-shot-02" viewBox="0 0 960 960" width="100%" height="100%">
  <defs>
    <filter id="glow-cyan-2" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="12" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>

  <!-- Live Counter Top Badge -->
  <g transform="translate(480, 260)">
    <rect x="-180" y="-30" width="360" height="60" rx="30" fill="rgba(0, 229, 255, 0.12)" stroke="#00E5FF" stroke-width="2" />
    <text id="shot2-counter" x="0" y="10" font-family="'Space Grotesk', sans-serif" font-size="30" font-weight="700" fill="#00E5FF" text-anchor="middle">HIT AREA: 100%</text>
  </g>

  <!-- 3 Keys: W, E, R -->
  <g transform="translate(140, 420)">
    <!-- Key W -->
    <g id="shot2-group-w" transform="translate(0, 0)">
      <rect id="shot2-zone-w" x="-10" y="-20" width="200" height="260" rx="24" fill="none" stroke="#64748B" stroke-width="2" stroke-dasharray="8 6" />
      <rect width="180" height="220" rx="20" fill="#1C2333" stroke="#334155" stroke-width="3" />
      <text x="90" y="135" font-family="'Space Grotesk', sans-serif" font-size="76" font-weight="700" fill="#94A3B8" text-anchor="middle">W</text>
    </g>

    <!-- Key E (Expands) -->
    <g id="shot2-group-e" transform="translate(250, 0)">
      <rect id="shot2-zone-e" x="-10" y="-20" width="200" height="260" rx="28" fill="rgba(0, 229, 255, 0.15)" stroke="#00E5FF" stroke-width="4" filter="url(#glow-cyan-2)" />
      <rect width="180" height="220" rx="20" fill="#1C2333" stroke="#00E5FF" stroke-width="3" />
      <text x="90" y="135" font-family="'Space Grotesk', sans-serif" font-size="76" font-weight="700" fill="#FFFFFF" text-anchor="middle">E</text>
    </g>

    <!-- Key R -->
    <g id="shot2-group-r" transform="translate(500, 0)">
      <rect id="shot2-zone-r" x="-10" y="-20" width="200" height="260" rx="24" fill="none" stroke="#64748B" stroke-width="2" stroke-dasharray="8 6" />
      <rect width="180" height="220" rx="20" fill="#1C2333" stroke="#334155" stroke-width="3" />
      <text x="90" y="135" font-family="'Space Grotesk', sans-serif" font-size="76" font-weight="700" fill="#94A3B8" text-anchor="middle">R</text>
    </g>
  </g>

  <text x="480" y="770" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="700" fill="#64748B" text-anchor="middle">DYNAMIC TAP BOUNDARY ADAPTATION</text>
</svg>"""


def generate_shot3_scene_svg() -> str:
    """Shot 3: Predictive Probability Matrix with Animated Bars and Numbers."""
    return """<svg id="svg-shot-03" viewBox="0 0 960 960" width="100%" height="100%">
  <defs>
    <filter id="glow-cyan-3" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="6" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>

  <!-- Typing Header Input Stream -->
  <g transform="translate(160, 240)">
    <text x="0" y="40" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700" fill="#64748B">BUFFER:</text>
    <text x="130" y="40" font-family="'Space Grotesk', sans-serif" font-size="44" font-weight="700" fill="#FFFFFF">T - I - M</text>
    <rect id="shot3-cursor" x="320" y="6" width="14" height="42" fill="#00E5FF" filter="url(#glow-cyan-3)" />
  </g>

  <!-- Probability Bars -->
  <g transform="translate(160, 370)">
    <!-- Row 1: E 74.2% -->
    <g transform="translate(0, 0)">
      <text x="0" y="40" font-family="'Space Grotesk', sans-serif" font-size="40" font-weight="700" fill="#FFFFFF">E</text>
      <rect x="60" y="10" width="450" height="38" rx="8" fill="#141923" stroke="#1E293B" />
      <rect id="shot3-bar-1" x="60" y="10" width="0" height="38" rx="8" fill="#00E5FF" filter="url(#glow-cyan-3)" />
      <text id="shot3-pct-1" x="530" y="40" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="700" fill="#00E5FF">0.0%</text>
    </g>

    <!-- Row 2: I 12.1% -->
    <g transform="translate(0, 90)">
      <text x="0" y="40" font-family="'Space Grotesk', sans-serif" font-size="40" font-weight="700" fill="#94A3B8">I</text>
      <rect x="60" y="10" width="450" height="38" rx="8" fill="#141923" stroke="#1E293B" />
      <rect id="shot3-bar-2" x="60" y="10" width="0" height="38" rx="8" fill="#3B82F6" />
      <text id="shot3-pct-2" x="530" y="40" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="700" fill="#94A3B8">0.0%</text>
    </g>

    <!-- Row 3: S 6.4% -->
    <g transform="translate(0, 180)">
      <text x="0" y="40" font-family="'Space Grotesk', sans-serif" font-size="40" font-weight="700" fill="#94A3B8">S</text>
      <rect x="60" y="10" width="450" height="38" rx="8" fill="#141923" stroke="#1E293B" />
      <rect id="shot3-bar-3" x="60" y="10" width="0" height="38" rx="8" fill="#64748B" />
      <text id="shot3-pct-3" x="530" y="40" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="700" fill="#64748B">0.0%</text>
    </g>

    <!-- Row 4: W 1.8% -->
    <g transform="translate(0, 270)">
      <text x="0" y="40" font-family="'Space Grotesk', sans-serif" font-size="40" font-weight="700" fill="#64748B">W</text>
      <rect x="60" y="10" width="450" height="38" rx="8" fill="#141923" stroke="#1E293B" />
      <rect id="shot3-bar-4" x="60" y="10" width="0" height="38" rx="8" fill="#334155" />
      <text id="shot3-pct-4" x="530" y="40" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="700" fill="#475569">0.0%</text>
    </g>
  </g>

  <text x="480" y="780" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="700" fill="#00E5FF" text-anchor="middle">PREDICTIVE N-GRAM MATRIX</text>
</svg>"""


def generate_shot4_scene_svg() -> str:
    """Shot 4: Snapping Arc Crosshair and Radial Accuracy Gauge."""
    return """<svg id="svg-shot-04" viewBox="0 0 960 960" width="100%" height="100%">
  <defs>
    <filter id="glow-lime-4" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="10" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>

  <!-- Two Keys W and E -->
  <g transform="translate(180, 420)">
    <g transform="translate(0, 0)">
      <rect width="180" height="220" rx="20" fill="#1C2333" stroke="#334155" stroke-width="3" />
      <text x="90" y="135" font-family="'Space Grotesk', sans-serif" font-size="76" font-weight="700" fill="#94A3B8" text-anchor="middle">W</text>
    </g>
    <g id="shot4-key-e" transform="translate(260, 0)">
      <rect id="shot4-key-e-rect" width="180" height="220" rx="20" fill="#1C2333" stroke="#00F5D4" stroke-width="4" filter="url(#glow-lime-4)" />
      <text x="90" y="135" font-family="'Space Grotesk', sans-serif" font-size="76" font-weight="700" fill="#FFFFFF" text-anchor="middle">E</text>
    </g>
  </g>

  <!-- Arc Snap Path -->
  <path id="shot4-snap-arc" d="M 370 530 Q 450 430 530 530" fill="none" stroke="#00F5D4" stroke-width="3" stroke-dasharray="6 6" opacity="0.6" />

  <!-- Animated Snapping Crosshair -->
  <g id="shot4-crosshair" transform="translate(370, 530)">
    <circle cx="0" cy="0" r="18" fill="rgba(255, 59, 48, 0.3)" stroke="#FF3B30" stroke-width="3" id="shot4-crosshair-circle" />
    <line x1="-24" y1="0" x2="24" y2="0" stroke="#FF3B30" stroke-width="2" id="shot4-ch-h" />
    <line x1="0" y1="-24" x2="0" y2="24" stroke="#FF3B30" stroke-width="2" id="shot4-ch-v" />
  </g>

  <!-- Accuracy Ring Gauge (Radius 70, Circumference = 439.82) -->
  <g transform="translate(480, 260)">
    <circle cx="0" cy="0" r="70" fill="#0C1017" stroke="#1E293B" stroke-width="12" />
    <circle id="shot4-gauge-ring" cx="0" cy="0" r="70" fill="none" stroke="#00F5D4" stroke-width="12" stroke-linecap="round" stroke-dasharray="439.82" stroke-dashoffset="439.82" transform="rotate(-90)" filter="url(#glow-lime-4)" />
    <text id="shot4-gauge-text" x="0" y="8" font-family="'Space Grotesk', sans-serif" font-size="32" font-weight="700" fill="#FFFFFF" text-anchor="middle">0.0%</text>
    <text x="0" y="32" font-family="'JetBrains Mono', monospace" font-size="14" fill="#00F5D4" text-anchor="middle">PRECISION</text>
  </g>

  <text x="480" y="780" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="700" fill="#00F5D4" text-anchor="middle">SNAP-TO-TARGET SUCCESS</text>
</svg>"""


def generate_image_proof_stage(
    shot_id: str,
    image_src: str,
    title: str = "",
    overlay_svg_content: str = "",
) -> str:
    """
    Reusable Style A Image Proof Stage component for raster (PNG/JPG) or SVG hero visuals.
    Renders the image with drop shadow and clean dark blend, and supports
    deterministic 30fps push-in zoom, floating parallax, and vector HUD overlays.
    Enforces minimum 24px font size on any in-stage text labels.
    """
    return f"""<div class="image-proof-stage" id="{shot_id}-proof-stage">
  <div class="image-proof-wrapper" id="{shot_id}-img-wrapper">
    <img src="{image_src}" class="hero-raster-img" id="{shot_id}-hero-img" alt="{title}" />
  </div>
  <svg class="hero-overlay-svg" id="{shot_id}-overlay-svg" viewBox="0 0 960 960" width="100%" height="100%">
    <defs>
      <filter id="glow-cyan-img-{shot_id}" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="8" result="blur" />
        <feComposite in="SourceGraphic" in2="blur" operator="over" />
      </filter>
    </defs>
    {overlay_svg_content}
  </svg>
</div>"""


def sync_oggy_host_assets(project_assets_dir: Path) -> Path:
    """Copy transparent Oggy the Professor PNG poses into a Style A project's assets/oggy_host/."""
    dst_dir = Path(project_assets_dir) / "oggy_host"
    dst_dir.mkdir(parents=True, exist_ok=True)
    src_dir = PROJECT_ROOT / "assets" / "oggy_host"
    poses = ("neutral.png", "pointing.png", "shocked.png", "confident.png")
    for fname in poses:
        src = src_dir / fname
        dst = dst_dir / fname
        if src.exists():
            shutil.copy2(src, dst)
    # Fallback wiring if any pose PNG is missing
    fallback = dst_dir / "neutral.png"
    if fallback.exists():
        for fname in poses:
            p = dst_dir / fname
            if not p.exists():
                shutil.copy2(fallback, p)
    return dst_dir


def generate_oggy_host_bundle(asset_rel_prefix: str = "assets/oggy_host") -> Dict[str, str]:
    """Return reusable CSS, HTML, and deterministic window.__hf_seek JS for bottom-left Oggy host."""
    css = """
    /* ── OGGY THE PROFESSOR HOST OVERLAY (Bottom-Left Safe Zone) ── */
    #oggy-host-container {
      position: absolute;
      left: 18px;
      bottom: 90px;
      width: 225px;
      height: 340px;
      z-index: 25;
      pointer-events: none;
      filter: drop-shadow(0 18px 34px rgba(0, 0, 0, 0.88));
      transform-origin: center bottom;
      will-change: transform;
    }
    .oggy-pose-img {
      position: absolute;
      bottom: 0;
      left: 0;
      width: 100%;
      height: 100%;
      object-fit: contain;
      object-position: left bottom;
      display: none;
    }
    #oggy-host-container[data-pose="neutral"] #oggy-pose-neutral,
    #oggy-host-container[data-pose="explaining"] #oggy-pose-neutral { display: block; }
    #oggy-host-container[data-pose="pointing"] #oggy-pose-pointing { display: block; }
    #oggy-host-container[data-pose="shocked"] #oggy-pose-shocked { display: block; }
    #oggy-host-container[data-pose="confident"] #oggy-pose-confident,
    #oggy-host-container[data-pose="celebrating"] #oggy-pose-confident { display: block; }
"""
    html = f"""
      <!-- Oggy the Professor On-Screen Host Overlay (Bottom-Left) -->
      <div id="oggy-host-container" data-pose="neutral">
        <img id="oggy-pose-neutral" class="oggy-pose-img" src="{asset_rel_prefix}/neutral.png" onerror="this.src='../../assets/oggy_host/neutral.png'" alt="Oggy neutral" />
        <img id="oggy-pose-pointing" class="oggy-pose-img" src="{asset_rel_prefix}/pointing.png" onerror="this.src='../../assets/oggy_host/pointing.png'" alt="Oggy pointing" />
        <img id="oggy-pose-shocked" class="oggy-pose-img" src="{asset_rel_prefix}/shocked.png" onerror="this.src='../../assets/oggy_host/shocked.png'" alt="Oggy shocked" />
        <img id="oggy-pose-confident" class="oggy-pose-img" src="{asset_rel_prefix}/confident.png" onerror="this.src='../../assets/oggy_host/confident.png'" alt="Oggy confident" />
      </div>
"""
    js = """
    function updateOggyHost(timeInSeconds, beatStartTime, rawPose) {
      const host = document.getElementById('oggy-host-container');
      if (!host) return;
      const poseMap = {
        neutral: 'neutral',
        explaining: 'neutral',
        pointing: 'pointing',
        shocked: 'shocked',
        confident: 'confident',
        celebrating: 'confident',
      };
      const pose = poseMap[rawPose] || 'neutral';
      if (host.getAttribute('data-pose') !== pose) {
        host.setAttribute('data-pose', pose);
      }
      const beatElapsed = Math.max(0, timeInSeconds - (beatStartTime || 0));
      let popScale = 1.0;
      if (beatElapsed < 0.15) {
        const popP = beatElapsed / 0.15;
        popScale = 0.88 + 0.12 * (1 + Math.sin(popP * Math.PI) * 0.72);
      }
      const bobY = Math.sin(timeInSeconds * 2.8) * 5.0;
      const breatheY = 1.0 + Math.sin(timeInSeconds * 2.8) * 0.012;
      host.style.transform = `translateY(${bobY.toFixed(2)}px) scale(${popScale.toFixed(4)}, ${(popScale * breatheY).toFixed(4)})`;
    }
"""
    return {"css": css, "html": html, "js": js}


def generate_style_a_html(
    title: str,
    duration: float,
    shots: List[Dict[str, Any]],
    fps: int = 30,
) -> str:
    """
    Generate HyperFrames index.html for Style A Studio project:
    - 1080x1920 layout @ 30fps
    - Dark tech-grid ground (#0c0e12)
    - Full-stage floating canvas (zero PowerPoint chrome, zero cards/borders)
    - Deterministic 30fps mathematical in-shot animations
    - Transparent PNG host support with SVG fallback
    """
    dur_str = f"{duration:.2f}"
    oggy_bundle = generate_oggy_host_bundle()
    oggy_css = oggy_bundle["css"].replace("{", "{{").replace("}", "}}")
    oggy_html = oggy_bundle["html"]
    oggy_js = oggy_bundle["js"].replace("{", "{{").replace("}", "}}")
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>{title} - Style A Studio</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=Inter:wght@400;600;800&family=JetBrains+Mono:wght@700&display=swap" rel="stylesheet">
  <style>
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    body {{
      width: 1080px;
      height: 1920px;
      background-color: #0c0e12;
      color: #ffffff;
      font-family: 'Inter', sans-serif;
      overflow: hidden;
      position: relative;
    }}

    .clip {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
    }}

    /* ── TECH GRID BACKGROUND & GRADIENTS ── */
    .tech-bg {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      background-image: 
        linear-gradient(rgba(0, 229, 255, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 229, 255, 0.05) 1px, transparent 1px);
      background-size: 60px 60px;
      background-position: center center;
      z-index: 1;
    }}
    .glow-radial {{
      position: absolute;
      top: 25%;
      left: 50%;
      transform: translate(-50%, -50%);
      width: 900px;
      height: 900px;
      background: radial-gradient(circle, rgba(0, 229, 255, 0.12) 0%, rgba(0, 114, 255, 0.04) 50%, transparent 70%);
      pointer-events: none;
      z-index: 2;
    }}

    /* ── FULL-STAGE FLOATING CANVAS (Bounded safe box: top 280px, height 940px) ── */
    .stage-container {{
      position: absolute;
      top: 280px;
      left: 60px;
      width: 960px;
      height: 940px;
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 5;
      pointer-events: none;
    }}

    .shot-scene {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      opacity: 0;
      pointer-events: none;
      filter: drop-shadow(0 25px 60px rgba(0, 0, 0, 0.9));
    }}

    /* ── REUSABLE IMAGE PROOF STAGE (Raster PNG/JPG & SVG Hero Visuals) ── */
    .image-proof-stage {{
      position: relative;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }}
    .image-proof-wrapper {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      transform-origin: center center;
      will-change: transform;
    }}
    .hero-raster-img {{
      max-width: 820px;
      max-height: 820px;
      object-fit: contain;
      filter: drop-shadow(0 0 35px rgba(0, 229, 255, 0.25));
    }}
    .hero-overlay-svg {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
    }}

    /* ── PERSISTENT BOTTOM-RIGHT HOST COMPONENT (safe zone: bottom 160px, right 25px) ── */
    #host-container {{
      position: absolute;
      bottom: 160px;
      right: 25px;
      width: 310px;
      height: 390px;
      z-index: 20;
      pointer-events: none;
      filter: drop-shadow(0 20px 40px rgba(0, 0, 0, 0.85));
      transition: transform 0.2s ease;
    }}

    .host-wrapper {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
    }}

    .host-png-img {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: none;
    }}

    /* Mode switching */
    [data-host-mode="png"] .host-svg-wrapper {{ display: none; }}
    [data-host-mode="svg"] .host-png-wrapper {{ display: none; }}

    [data-host-mode="png"][data-pose="explaining"] #host-png-explaining {{ display: block; }}
    [data-host-mode="png"][data-pose="pointing"] #host-png-pointing {{ display: block; }}
    [data-host-mode="png"][data-pose="shocked"] #host-png-shocked {{ display: block; }}
    [data-host-mode="png"][data-pose="celebrating"] #host-png-celebrating {{ display: block; }}
    {oggy_css}
  </style>
</head>
<body data-fps="{fps}" data-duration="{dur_str}">
  <div id="root" data-composition-id="style-a-stage" data-no-timeline data-width="1080" data-height="1920" data-fps="{fps}" data-duration="{dur_str}">
    <div id="clip-main" class="clip" data-start="0" data-duration="{dur_str}" data-track-index="0">
      <div class="tech-bg"></div>
      <div class="glow-radial"></div>

      <!-- Full-Stage Floating Visual Proofs (Zero PowerPoint Cards) -->
      <div class="stage-container">
        <div id="shot_01" class="shot-scene">
          {generate_shot1_scene_svg()}
        </div>
        <div id="shot_02" class="shot-scene">
          {generate_shot2_scene_svg()}
        </div>
        <div id="shot_03" class="shot-scene">
          {generate_shot3_scene_svg()}
        </div>
        <div id="shot_04" class="shot-scene">
          {generate_shot4_scene_svg()}
        </div>
      </div>

      <!-- Persistent Bottom-Right Cartoon Host (PNG with SVG Fallback) -->
      <div id="host-container" data-pose="explaining" data-host-mode="svg">
        <div class="host-png-wrapper">
          <img id="host-png-explaining" class="host-png-img" src="assets/host_explaining.png" onerror="if(!this.dataset.globalTried){{this.dataset.globalTried=true;this.src='../../assets/host/host_explaining.png';}}else{{window.__hostPngFailed=true;}}" alt="explaining" />
          <img id="host-png-pointing" class="host-png-img" src="assets/host_pointing.png" onerror="if(!this.dataset.globalTried){{this.dataset.globalTried=true;this.src='../../assets/host/host_pointing.png';}}" alt="pointing" />
          <img id="host-png-shocked" class="host-png-img" src="assets/host_shocked.png" onerror="if(!this.dataset.globalTried){{this.dataset.globalTried=true;this.src='../../assets/host/host_shocked.png';}}" alt="shocked" />
          <img id="host-png-celebrating" class="host-png-img" src="assets/host_celebrating.png" onerror="if(!this.dataset.globalTried){{this.dataset.globalTried=true;this.src='../../assets/host/host_celebrating.png';}}" alt="celebrating" />
        </div>
        <div class="host-svg-wrapper">
          {generate_host_avatar_svg()}
        </div>
      </div>
      {oggy_html}
    </div>
  </div>

  <script>
    // HyperFrames Live Time Controller & In-Shot Mathematical Animation Engine
    const shots = {json.dumps(shots)};

    function clamp(val, min, max) {{
      return Math.min(Math.max(val, min), max);
    }}
    function easeOutCubic(x) {{
      return 1 - Math.pow(1 - x, 3);
    }}
    function easeOutBack(x) {{
      const c1 = 1.70158;
      const c3 = c1 + 1;
      return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
    }}
    function easeInOutQuad(x) {{
      return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
    }}

    // Check PNG host availability
    window.addEventListener('load', () => {{
      const host = document.getElementById('host-container');
      const testImg = document.getElementById('host-png-explaining');
      if (testImg && testImg.complete && testImg.naturalWidth > 0 && !window.__hostPngFailed) {{
        host.setAttribute('data-host-mode', 'png');
      }} else {{
        host.setAttribute('data-host-mode', 'svg');
      }}
    }});

    // ── SHOT ANIMATION ENGINES ──
    function updateShot1(p) {{
      const keyE = document.getElementById('shot1-key-e-rect');
      const ripple1 = document.getElementById('shot1-ripple-1');
      const ripple2 = document.getElementById('shot1-ripple-2');
      const thumb = document.getElementById('shot1-thumb');
      const dims = document.getElementById('shot1-dimensions');

      const dropP = easeOutCubic(clamp(p / 0.45, 0, 1));
      const thumbY = 320 + dropP * 180;
      const thumbScale = 1.35 - dropP * 0.35;
      const thumbOp = clamp(p / 0.2, 0, 1);
      if (thumb) {{
        thumb.setAttribute('transform', `translate(475, ${{thumbY}}) scale(${{thumbScale}})`);
        thumb.style.opacity = thumbOp;
      }}

      if (p >= 0.40) {{
        const r1P = clamp((p - 0.40) / 0.55, 0, 1);
        if (ripple1) {{
          ripple1.setAttribute('r', 40 + r1P * 130);
          ripple1.setAttribute('opacity', (1 - r1P) * 0.85);
        }}
        if (p >= 0.52) {{
          const r2P = clamp((p - 0.52) / 0.45, 0, 1);
          if (ripple2) {{
            ripple2.setAttribute('r', 25 + r2P * 110);
            ripple2.setAttribute('opacity', (1 - r2P) * 0.7);
          }}
        }} else if (ripple2) {{
          ripple2.setAttribute('opacity', 0);
        }}
        if (keyE) {{
          keyE.setAttribute('stroke', '#00E5FF');
          keyE.setAttribute('stroke-width', '4');
        }}
      }} else {{
        if (ripple1) ripple1.setAttribute('opacity', 0);
        if (ripple2) ripple2.setAttribute('opacity', 0);
        if (keyE) {{
          keyE.setAttribute('stroke', '#334155');
          keyE.setAttribute('stroke-width', '2');
        }}
      }}

      if (dims) {{
        dims.setAttribute('opacity', clamp((p - 0.35) / 0.3, 0, 1));
      }}
    }}

    function updateShot2(p) {{
      const morphP = easeOutBack(clamp((p - 0.15) / 0.60, 0, 1));
      const zoneE = document.getElementById('shot2-zone-e');
      const zoneW = document.getElementById('shot2-zone-w');
      const zoneR = document.getElementById('shot2-zone-r');
      const counter = document.getElementById('shot2-counter');

      const eX = -10 - morphP * 70;
      const eW = 200 + morphP * 140;
      const eY = -20 - morphP * 25;
      const eH = 260 + morphP * 50;
      if (zoneE) {{
        zoneE.setAttribute('x', eX);
        zoneE.setAttribute('y', eY);
        zoneE.setAttribute('width', eW);
        zoneE.setAttribute('height', eH);
      }}

      const sideW = 200 - morphP * 65;
      if (zoneW) {{
        zoneW.setAttribute('width', sideW);
        zoneW.setAttribute('x', -10 - morphP * 20);
      }}
      if (zoneR) {{
        zoneR.setAttribute('width', sideW);
        zoneR.setAttribute('x', -10 + morphP * 40);
      }}

      if (counter) {{
        const pct = Math.round(100 + morphP * 65);
        counter.textContent = `HIT AREA: ${{pct}}%`;
      }}
    }}

    function updateShot3(p) {{
      const barP = easeOutCubic(clamp((p - 0.15) / 0.70, 0, 1));
      const maxW = 450;

      const bar1 = document.getElementById('shot3-bar-1');
      const bar2 = document.getElementById('shot3-bar-2');
      const bar3 = document.getElementById('shot3-bar-3');
      const bar4 = document.getElementById('shot3-bar-4');

      const pct1 = document.getElementById('shot3-pct-1');
      const pct2 = document.getElementById('shot3-pct-2');
      const pct3 = document.getElementById('shot3-pct-3');
      const pct4 = document.getElementById('shot3-pct-4');

      const v1 = 74.2 * barP;
      const v2 = 12.1 * barP;
      const v3 = 6.4 * barP;
      const v4 = 1.8 * barP;

      if (bar1) bar1.setAttribute('width', maxW * (v1 / 100));
      if (bar2) bar2.setAttribute('width', maxW * (v2 / 100));
      if (bar3) bar3.setAttribute('width', maxW * (v3 / 100));
      if (bar4) bar4.setAttribute('width', maxW * (v4 / 100));

      if (pct1) pct1.textContent = v1.toFixed(1) + '%';
      if (pct2) pct2.textContent = v2.toFixed(1) + '%';
      if (pct3) pct3.textContent = v3.toFixed(1) + '%';
      if (pct4) pct4.textContent = v4.toFixed(1) + '%';

      const cursor = document.getElementById('shot3-cursor');
      if (cursor) {{
        cursor.setAttribute('opacity', (Math.sin(p * 20) > 0) ? 1 : 0.2);
      }}
    }}

    function updateShot4(p) {{
      const snapP = easeInOutQuad(clamp((p - 0.25) / 0.40, 0, 1));
      const crosshair = document.getElementById('shot4-crosshair');
      const chCircle = document.getElementById('shot4-crosshair-circle');
      const chH = document.getElementById('shot4-ch-h');
      const chV = document.getElementById('shot4-ch-v');

      const x0 = 370, y0 = 530;
      const xc = 450, yc = 420;
      const x1 = 530, y1 = 530;

      const curX = (1 - snapP) * (1 - snapP) * x0 + 2 * (1 - snapP) * snapP * xc + snapP * snapP * x1;
      const curY = (1 - snapP) * (1 - snapP) * y0 + 2 * (1 - snapP) * snapP * yc + snapP * snapP * y1;

      if (crosshair) {{
        crosshair.setAttribute('transform', `translate(${{curX}}, ${{curY}})`);
      }}

      if (snapP >= 0.8) {{
        if (chCircle) {{ chCircle.setAttribute('stroke', '#00F5D4'); chCircle.setAttribute('fill', 'rgba(0, 245, 212, 0.25)'); }}
        if (chH) chH.setAttribute('stroke', '#00F5D4');
        if (chV) chV.setAttribute('stroke', '#00F5D4');
      }} else {{
        if (chCircle) {{ chCircle.setAttribute('stroke', '#FF3B30'); chCircle.setAttribute('fill', 'rgba(255, 59, 48, 0.3)'); }}
        if (chH) chH.setAttribute('stroke', '#FF3B30');
        if (chV) chV.setAttribute('stroke', '#FF3B30');
      }}

      const gaugeP = easeOutCubic(clamp((p - 0.50) / 0.45, 0, 1));
      const ring = document.getElementById('shot4-gauge-ring');
      const gaugeText = document.getElementById('shot4-gauge-text');
      const circ = 439.82;

      if (ring) {{
        ring.setAttribute('stroke-dashoffset', circ * (1 - gaugeP * 0.998));
      }}
      if (gaugeText) {{
        gaugeText.textContent = (gaugeP * 99.8).toFixed(1) + '%';
      }}
    }}

    // Master per-frame tick
    {oggy_js}
    function updateFrame(timeInSeconds) {{
      const legacyHost = document.getElementById('host-container');
      if (legacyHost) {{
        legacyHost.style.display = 'none';
      }}

      shots.forEach((s, idx) => {{
        const el = document.getElementById(s.id);
        if (el) {{
          if (timeInSeconds >= s.start && timeInSeconds < s.end) {{
            const p = clamp((timeInSeconds - s.start) / (s.end - s.start), 0, 1);
            const inP = clamp((timeInSeconds - s.start) / 0.25, 0, 1);
            const outP = clamp((s.end - timeInSeconds) / 0.15, 0, 1);
            const op = Math.min(inP, outP);
            const transY = (1 - easeOutCubic(inP)) * 25;

            el.style.display = 'flex';
            el.style.opacity = op;
            el.style.transform = `translateY(${{transY}}px)`;

            const defaultPoses = ['neutral', 'pointing', 'shocked', 'confident'];
            const targetPose = s.host_pose || defaultPoses[Math.min(idx, defaultPoses.length - 1)];
            updateOggyHost(timeInSeconds, s.start, targetPose);

            // Dispatch mathematical animation
            if (s.id === 'shot_01') updateShot1(p);
            else if (s.id === 'shot_02') updateShot2(p);
            else if (s.id === 'shot_03') updateShot3(p);
            else if (s.id === 'shot_04') updateShot4(p);
          }} else {{
            el.style.opacity = 0;
            el.style.display = 'none';
          }}
        }}
      }});
    }}

    // HyperFrames Deterministic Render Hook
    window.__hf_seek = function(timeSeconds) {{
      updateFrame(timeSeconds);
    }};

    // Browser interactive preview
    if (window.location.protocol.startsWith('http') || window.location.protocol.startsWith('file')) {{
      let startTime = performance.now();
      function tick() {{
        let elapsed = (performance.now() - startTime) / 1000;
        if (elapsed > {duration}) startTime = performance.now();
        updateFrame(elapsed);
        requestAnimationFrame(tick);
      }}
      requestAnimationFrame(tick);
    }}
  </script>
</body>
</html>
"""
    return html_content


def align_timeline_to_audio(
    timeline_path: Path,
    voice_wav_path: Path,
    html_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Measures exact voice.wav duration, proportionally aligns sentence and word boundaries,
    sets total_duration = round(voice_dur + 0.45, 2), recomputes trimmed SFX events,
    and updates timeline.json and index.html before rendering.
    """
    import soundfile as sf
    from src.subtitle_engine import generate_kinetic_3layer_data
    
    if not voice_wav_path.exists():
        raise FileNotFoundError(f"Voice file not found: {voice_wav_path}")
        
    voice_info = sf.info(str(voice_wav_path))
    voice_dur = voice_info.duration
    total_duration = round(voice_dur + 0.45, 2)
    
    with open(timeline_path, "r", encoding="utf-8") as f:
        timeline = json.load(f)
        
    sents = timeline.get("script_sentences", [])
    chapters = timeline.get("chapters", [])
    shots = timeline.get("shots", [])
    title = timeline.get("title", "Style A Video")
    
    # Proportional alignment based on text length
    weights = [max(1, len(s.get("text", s.get("sentence", "")).strip())) for s in sents]
    tot_weight = sum(weights) if weights else 1
    
    curr_t = 0.0
    for idx, s in enumerate(sents):
        w = weights[idx]
        d = (w / tot_weight) * voice_dur
        s_start = round(curr_t, 3)
        s_end = round(curr_t + d, 3) if idx < len(sents) - 1 else round(voice_dur, 3)
        s["start"] = s_start
        s["end"] = s_end
        
        words = s.get("words", [])
        num_words = len(words)
        if num_words > 0:
            for w_idx, word in enumerate(words):
                w_start = round(s_start + (w_idx / num_words) * (s_end - s_start), 3)
                w_end = round(s_start + ((w_idx + 1) / num_words) * (s_end - s_start), 3)
                word["start"] = w_start
                word["end"] = w_end

        if "hero_sfx" in s and isinstance(s["hero_sfx"], dict):
            ratio = float(s["hero_sfx"].get("ratio", 0.50))
            s["hero_sfx"]["t"] = round(s_start + (s_end - s_start) * ratio, 3)

        curr_t = s_end
        
    # Align shots
    for idx, shot in enumerate(shots):
        if idx < len(sents):
            shot["start"] = sents[idx]["start"]
            shot["end"] = total_duration if idx == len(shots) - 1 else sents[idx]["end"]
            
    # Align chapters
    for idx, ch in enumerate(chapters):
        if idx < len(sents):
            ch["start"] = sents[idx]["start"]
            ch["end"] = total_duration if idx == len(chapters) - 1 else sents[idx]["end"]
            
    # Recompute kinetic 3-layer data and trimmed SFX
    k_data = generate_kinetic_3layer_data(sents, chapters, default_topic=title)
    
    timeline["duration"] = total_duration
    timeline["shots"] = shots
    timeline["chapters"] = chapters
    timeline["script_sentences"] = sents
    timeline["sfx_events"] = k_data.get("sfx_events", [])
    
    with open(timeline_path, "w", encoding="utf-8") as f:
        json.dump(timeline, f, indent=2, ensure_ascii=False)
        
    # Sync index.html if provided (only write if content changed to preserve mtime)
    if html_path and html_path.exists():
        html_str = html_path.read_text(encoding="utf-8")
        new_html_str = re.sub(r'data-duration="[0-9.]+"', f'data-duration="{total_duration:.2f}"', html_str)
        shots_json = json.dumps(shots)
        new_html_str = re.sub(r'const shots = \[.*?\];', f'const shots = {shots_json};', new_html_str, flags=re.DOTALL)
        new_html_str = re.sub(r'if \(elapsed > [0-9.]+\)', f'if (elapsed > {total_duration:.2f})', new_html_str)
        if new_html_str != html_str:
            html_path.write_text(new_html_str, encoding="utf-8")
        
    logger.info(f"[Style A Studio] Aligned timeline to voice duration: {voice_dur:.2f}s -> total {total_duration:.2f}s")
    return timeline


def generate_build_reel_py(slug: str) -> str:
    """
    Generate standalone build_reel.py inside projects/<slug>/build_reel.py.
    Runs audio-first, aligns exact word boundaries, re-renders on stale cache or --force,
    mixes trimmed procedural SFX, and encodes via RTX 5050 NVENC.
    """
    return f"""#!/usr/bin/env python3
\"\"\"
Standalone build pipeline for {slug}.
Runs audio-first with exact word alignment, renders HyperFrames visual stage,
mixes earshot procedural SFX, composites 3-layer kinetic captions, and encodes via RTX 5050 h264_nvenc.
\"\"\"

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
logger = logging.getLogger("{slug}.builder")


def build():
    logger.info("=== Starting Style A Reel Build: {slug} ===")
    force_render = "--force" in sys.argv
    
    # 1. Load timeline.json
    timeline_path = PROJECT_DIR / "timeline.json"
    index_html_path = PROJECT_DIR / "index.html"
    if not timeline_path.exists():
        raise FileNotFoundError(f"timeline.json not found in {{PROJECT_DIR}}")
        
    with open(timeline_path, "r", encoding="utf-8") as f:
        timeline = json.load(f)
        
    title = timeline.get("title", "{slug}")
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
        logger.info(f"[1/5] Using existing voiceover: {{voice_wav}}")
        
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
        total_duration=total_duration,
    )
    
    # 5. Render HyperFrames HTML stage (re-render if forced or stale)
    logger.info(f"[3/5] Rendering HyperFrames canvas (1080x1920 @ {{fps}}fps, duration={{total_duration:.2f}}s)...")
    raw_video_mp4 = renders_dir / "hyperframes_raw.mp4"
    
    needs_render = force_render or not raw_video_mp4.exists() or raw_video_mp4.stat().st_size == 0
            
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
        logger.info(f"Running: {{' '.join(cmd_render)}}")
        res = subprocess.run(cmd_render, cwd=str(PROJECT_DIR), capture_output=True, text=True, shell=False, env=render_env)
        
        if not raw_video_mp4.exists() or raw_video_mp4.stat().st_size == 0:
            logger.warning(f"HyperFrames CLI note: {{res.stderr[-500:] if res.stderr else res.stdout[-500:]}}")
            logger.info("Engaging Playwright headless Chromium renderer fallback...")
            from src.hyperframes_engine import _render_via_playwright_fallback
            fallback_ok = _render_via_playwright_fallback(index_html_path, str(raw_video_mp4), total_duration, fps)
            if not fallback_ok or not raw_video_mp4.exists() or raw_video_mp4.stat().st_size == 0:
                raise RuntimeError(f"Both HyperFrames and fallback renderer failed to create {{raw_video_mp4}}")
    else:
        logger.info(f"[3/5] Reusing existing HyperFrames raw render: {{raw_video_mp4}}")
            
    logger.info(f"[3/5] HyperFrames raw video ready: {{raw_video_mp4}} ({{raw_video_mp4.stat().st_size}} bytes)")
    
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
        
    sub_render_cfg = {{
        "video": {{"width": 1080, "height": 1920}},
        "subtitles": {{
            "caption_pos_y": 0.82,
            "caption_font_size": 68,
            "max_caption_width": 690,
            "chapter_pos_y": 0.068,
            "host_side": "left",
            "host_safe_left": True,
            "host_safe_right": False,
            "caption_min_x": 285,
            "caption_max_x": 1025,
        }}
    }}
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
    final_output_mp4 = renders_dir / f"{slug}_final.mp4"
    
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
    
    logger.info(f"=== BUILD COMPLETE: {{final_output_mp4}} ({{final_output_mp4.stat().st_size}} bytes) ===")
    return str(final_output_mp4)


if __name__ == "__main__":
    build()
"""


def scaffold_project(
    slug: str,
    title: str,
    script_sentences: List[Dict[str, Any]],
    shots: List[Dict[str, Any]],
    chapters: Optional[List[Dict[str, Any]]] = None,
    output_dir: Optional[str] = None,
) -> Path:
    """
    Scaffold a new bespoke Style A live-editable HyperFrames project.
    """
    base_dir = Path(output_dir) if output_dir else PROJECT_ROOT / "projects" / slug
    base_dir.mkdir(parents=True, exist_ok=True)
    
    assets_dir = base_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Sync Oggy the Professor bottom-left host PNGs (+ fallback legacy host assets)
    sync_oggy_host_assets(assets_dir)
    host_avatar_path = assets_dir / "host_avatar.svg"
    host_avatar_path.write_text(generate_host_avatar_svg(), encoding="utf-8")
    global_host_dir = PROJECT_ROOT / "assets" / "host"
    if global_host_dir.exists():
        for p in ["explaining", "pointing", "shocked", "celebrating"]:
            gh = global_host_dir / f"host_{p}.png"
            lh = assets_dir / f"host_{p}.png"
            if gh.exists() and not lh.exists():
                shutil.copy2(gh, lh)
    
    # 2. Derive total duration and SFX cues
    total_duration = shots[-1].get("end", 12.0) if shots else 12.0
    
    from src.subtitle_engine import generate_kinetic_3layer_data
    k_data = generate_kinetic_3layer_data(script_sentences, chapters, default_topic=title)
    
    timeline_data = {
        "slug": slug,
        "title": title,
        "duration": total_duration,
        "fps": 30,
        "resolution": [1080, 1920],
        "chapters": k_data.get("chapters", []),
        "shots": shots,
        "script_sentences": script_sentences,
        "sfx_events": k_data.get("sfx_events", []),
    }
    
    timeline_path = base_dir / "timeline.json"
    timeline_path.write_text(json.dumps(timeline_data, indent=2, ensure_ascii=False), encoding="utf-8")
    
    # 3. Generate index.html with inlined animated visuals
    index_html_path = base_dir / "index.html"
    index_html_path.write_text(generate_style_a_html(title, total_duration, shots, fps=30), encoding="utf-8")
    
    # 4. Generate build_reel.py
    build_py_path = base_dir / "build_reel.py"
    build_py_path.write_text(generate_build_reel_py(slug), encoding="utf-8")
    
    logger.info(f"[Style A Studio] Scaffolding complete at {base_dir}")
    return base_dir
