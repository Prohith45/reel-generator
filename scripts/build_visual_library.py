"""
scripts/build_visual_library.py
===============================
Builds the deterministic Multi-Domain Visual Asset Library for 2.5D Motion Graphics.
Extracts official cloud/networking icons from the installed `diagrams` package resources,
and generates crisp, dark-mode neon-stroked vector SVGs for electronics/embedded,
AI/ML, and CS/operating systems.
Produces `assets/visual_library/manifest.json`.
"""

import os
import sys
import json
import shutil
from pathlib import Path
from typing import Dict, Any, List

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LIBRARY_DIR = PROJECT_ROOT / "assets" / "visual_library"

DOMAINS = [
    "networking_cloud",
    "electronics_embedded",
    "ai_ml",
    "cs_systems",
]


def ensure_directories():
    """Create visual library directories."""
    for d in DOMAINS:
        (LIBRARY_DIR / d).mkdir(parents=True, exist_ok=True)


# ============================================================================
# 1. NETWORKING & CLOUD (Extract from diagrams package + SVGs)
# ============================================================================

def build_networking_cloud_assets(manifest: Dict[str, Any]):
    """Extract official icons from diagrams package resources and create SVGs."""
    dest_dir = LIBRARY_DIR / "networking_cloud"
    
    # Locate diagrams resources directory
    resources_dir = None
    import importlib.util
    spec = importlib.util.find_spec("diagrams")
    if spec and spec.origin:
        site_packages = Path(spec.origin).parent.parent
        res_cand = site_packages / "resources"
        if res_cand.exists() and res_cand.is_dir():
            resources_dir = res_cand
        else:
            cand2 = Path(spec.origin).parent / "resources"
            if cand2.exists():
                resources_dir = cand2

    # Map of icon keys to diagrams resource paths and fallback SVG generators
    network_icons = {
        "cisco_router": {
            "title": "Cisco Router",
            "diagrams_path": "onprem/network/cisco-router.png",
            "color": "#00E5FF",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="44" fill="#0F172A" stroke="#00E5FF" stroke-width="3" />
  <ellipse cx="50" cy="50" rx="36" ry="18" fill="#1E293B" stroke="#38BDF8" stroke-width="2" />
  <!-- Crossed Routing Arrows -->
  <path d="M 32 44 L 68 56" stroke="#00E5FF" stroke-width="3" stroke-linecap="round" />
  <polygon points="68,56 60,52 64,60" fill="#00E5FF" />
  <path d="M 68 44 L 32 56" stroke="#00E5FF" stroke-width="3" stroke-linecap="round" />
  <polygon points="32,56 40,52 36,60" fill="#00E5FF" />
  <circle cx="50" cy="50" r="5" fill="#38BDF8" />
</svg>'''
        },
        "cisco_switch": {
            "title": "Cisco L3 Switch",
            "diagrams_path": "onprem/network/cisco-switch-l3.png",
            "color": "#38BDF8",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <rect x="8" y="24" width="84" height="52" rx="8" fill="#0F172A" stroke="#38BDF8" stroke-width="3" />
  <!-- Bidirectional packet arrows -->
  <path d="M 24 42 L 76 42" stroke="#00E5FF" stroke-width="3" stroke-linecap="round" />
  <polygon points="76,42 66,37 66,47" fill="#00E5FF" />
  <path d="M 76 58 L 24 58" stroke="#38BDF8" stroke-width="3" stroke-linecap="round" />
  <polygon points="24,58 34,53 34,63" fill="#38BDF8" />
  <circle cx="20" cy="34" r="3" fill="#10B981" />
  <circle cx="30" cy="34" r="3" fill="#10B981" />
  <circle cx="80" cy="34" r="3" fill="#F59E0B" />
</svg>'''
        },
        "dns_server": {
            "title": "DNS Nameserver (Route 53)",
            "diagrams_path": "aws/network/route-53.png",
            "color": "#818CF8",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="44" fill="#0F172A" stroke="#818CF8" stroke-width="3" />
  <!-- Globe Grid with DNS lookup target -->
  <ellipse cx="50" cy="50" rx="40" ry="18" fill="none" stroke="#6366F1" stroke-width="2" />
  <ellipse cx="50" cy="50" rx="18" ry="40" fill="none" stroke="#6366F1" stroke-width="2" stroke-dasharray="4,3" />
  <line x1="10" y1="50" x2="90" y2="50" stroke="#818CF8" stroke-width="2" />
  <circle cx="50" cy="50" r="14" fill="#1E1B4B" stroke="#A5B4FC" stroke-width="2" />
  <text x="50" y="55" font-family="monospace" font-size="11" font-weight="900" fill="#A5B4FC" text-anchor="middle">DNS</text>
</svg>'''
        },
        "firewall": {
            "title": "Network Firewall / WAF",
            "diagrams_path": "aws/general/generic-firewall.png",
            "color": "#F43F5E",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Security Shield & Brick Wall -->
  <path d="M 50 10 L 84 24 C 84 60 50 88 50 88 C 50 88 16 60 16 24 Z" fill="#1E1B2E" stroke="#F43F5E" stroke-width="3" />
  <line x1="28" y1="36" x2="72" y2="36" stroke="#FB7185" stroke-width="2" />
  <line x1="24" y1="50" x2="76" y2="50" stroke="#FB7185" stroke-width="2" />
  <line x1="32" y1="64" x2="68" y2="64" stroke="#FB7185" stroke-width="2" />
  <circle cx="50" cy="48" r="8" fill="#F43F5E" />
</svg>'''
        },
        "load_balancer": {
            "title": "Elastic Load Balancer (ELB)",
            "diagrams_path": "aws/network/elastic-load-balancing.png",
            "color": "#A855F7",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="44" fill="#0F172A" stroke="#A855F7" stroke-width="3" />
  <!-- 1 to 3 balance distribution lines -->
  <circle cx="26" cy="50" r="7" fill="#C084FC" />
  <path d="M 33 50 L 52 30 M 33 50 L 52 50 M 33 50 L 52 70" stroke="#A855F7" stroke-width="3" stroke-linecap="round" />
  <circle cx="68" cy="30" r="6" fill="#38BDF8" />
  <circle cx="68" cy="50" r="6" fill="#38BDF8" />
  <circle cx="68" cy="70" r="6" fill="#38BDF8" />
</svg>'''
        },
        "server_rack": {
            "title": "Bare-Metal Server Rack",
            "diagrams_path": "generic/compute/rack.png",
            "color": "#34D399",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <rect x="18" y="10" width="64" height="80" rx="6" fill="#0F172A" stroke="#34D399" stroke-width="3" />
  <!-- 3 Blade Units -->
  <rect x="24" y="18" width="52" height="18" rx="3" fill="#1E293B" stroke="#10B981" stroke-width="1.5" />
  <circle cx="32" cy="27" r="2.5" fill="#10B981" />
  <circle cx="40" cy="27" r="2.5" fill="#00E5FF" />
  <rect x="24" y="42" width="52" height="18" rx="3" fill="#1E293B" stroke="#10B981" stroke-width="1.5" />
  <circle cx="32" cy="51" r="2.5" fill="#10B981" />
  <circle cx="40" cy="51" r="2.5" fill="#F59E0B" />
  <rect x="24" y="66" width="52" height="18" rx="3" fill="#1E293B" stroke="#10B981" stroke-width="1.5" />
  <circle cx="32" cy="75" r="2.5" fill="#10B981" />
  <circle cx="40" cy="75" r="2.5" fill="#EF4444" />
</svg>'''
        },
        "kubernetes_cluster": {
            "title": "Kubernetes Cluster (K8s)",
            "diagrams_path": "k8s/k8s.png",
            "color": "#3B82F6",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- K8s 7-spoke Helm Wheel -->
  <circle cx="50" cy="50" r="42" fill="#0F172A" stroke="#3B82F6" stroke-width="3" />
  <circle cx="50" cy="50" r="16" fill="#1E3A8A" stroke="#60A5FA" stroke-width="2" />
  <circle cx="50" cy="50" r="6" fill="#93C5FD" />
  <path d="M 50 14 L 50 34 M 50 66 L 50 86 M 18 36 L 36 44 M 64 56 L 82 64 M 18 64 L 36 56 M 64 44 L 82 36" stroke="#60A5FA" stroke-width="3" stroke-linecap="round" />
</svg>'''
        },
        "api_gateway": {
            "title": "API Gateway & Router",
            "diagrams_path": "aws/network/api-gateway.png",
            "color": "#F59E0B",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <polygon points="50,10 88,32 88,76 50,96 12,76 12,32" fill="#0F172A" stroke="#F59E0B" stroke-width="3" />
  <path d="M 30 40 L 50 52 L 70 40 M 50 52 L 50 78" stroke="#FBBF24" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
  <circle cx="50" cy="52" r="5" fill="#F59E0B" />
</svg>'''
        },
        "cloud_provider": {
            "title": "Cloud Infrastructure (AWS/GCP)",
            "diagrams_path": "aws/general/general.png",
            "color": "#0284C7",
            "svg_builder": lambda: '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <path d="M 32 68 L 74 68 C 84 68 90 60 90 52 C 90 44 84 38 76 38 C 74 26 64 18 50 18 C 38 18 28 26 26 38 C 18 40 12 46 12 54 C 12 62 18 68 32 68 Z" fill="#0F172A" stroke="#38BDF8" stroke-width="3" />
  <circle cx="42" cy="46" r="3" fill="#38BDF8" />
  <circle cx="58" cy="46" r="3" fill="#38BDF8" />
</svg>'''
        },
    }

    for key, info in network_icons.items():
        # Check if diagram png is extractable
        png_path = None
        if resources_dir:
            cand = resources_dir / info["diagrams_path"]
            if cand.exists():
                out_png = dest_dir / f"{key}.png"
                shutil.copyfile(cand, out_png)
                png_path = out_png

        # Always write SVG version as master transparent vector
        svg_code = info["svg_builder"]()
        svg_file = dest_dir / f"{key}.svg"
        svg_file.write_text(svg_code, encoding="utf-8")

        manifest[key] = {
            "key": key,
            "domain": "networking_cloud",
            "title": info["title"],
            "svg_path": f"assets/visual_library/networking_cloud/{key}.svg",
            "png_path": f"assets/visual_library/networking_cloud/{key}.png" if png_path else None,
            "accent_color": info["color"],
        }


# ============================================================================
# 2. ELECTRONICS & EMBEDDED SYSTEMS (Schematics & Hardware SVGs)
# ============================================================================

def build_electronics_embedded_assets(manifest: Dict[str, Any]):
    """Generate clean dark-mode neon-stroked SVGs for electronics & microcontrollers."""
    dest_dir = LIBRARY_DIR / "electronics_embedded"

    electronics_icons = {
        "microcontroller_mcu": {
            "title": "Microcontroller (MCU / SoC)",
            "color": "#00E5FF",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- QFP / BGA Chip Body -->
  <rect x="22" y="22" width="56" height="56" rx="6" fill="#0F172A" stroke="#00E5FF" stroke-width="3" />
  <!-- Silicon Die Core -->
  <rect x="36" y="36" width="28" height="28" rx="3" fill="#1E293B" stroke="#38BDF8" stroke-width="2" />
  <circle cx="50" cy="50" r="6" fill="#00E5FF" />
  <!-- Pin 1 Dot -->
  <circle cx="29" cy="29" r="2.5" fill="#F59E0B" />
  <!-- Gold Pins (Top/Bottom/Left/Right) -->
  <path d="M 32 10 L 32 22 M 44 10 L 44 22 M 56 10 L 56 22 M 68 10 L 68 22" stroke="#F59E0B" stroke-width="2.5" stroke-linecap="round" />
  <path d="M 32 78 L 32 90 M 44 78 L 44 90 M 56 78 L 56 90 M 68 78 L 68 90" stroke="#F59E0B" stroke-width="2.5" stroke-linecap="round" />
  <path d="M 10 32 L 22 32 M 10 44 L 22 44 M 10 56 L 22 56 M 10 68 L 22 68" stroke="#F59E0B" stroke-width="2.5" stroke-linecap="round" />
  <path d="M 78 32 L 90 32 M 78 44 L 90 44 M 78 56 L 90 56 M 78 68 L 90 68" stroke="#F59E0B" stroke-width="2.5" stroke-linecap="round" />
</svg>'''
        },
        "mosfet_transistor": {
            "title": "N-Channel MOSFET",
            "color": "#10B981",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Gate, Drain, Source standard schematic -->
  <!-- Gate lead & plate -->
  <line x1="10" y1="50" x2="34" y2="50" stroke="#10B981" stroke-width="3" stroke-linecap="round" />
  <line x1="34" y1="28" x2="34" y2="72" stroke="#10B981" stroke-width="3.5" />
  <!-- Dielectric Gap -->
  <!-- Channel plates -->
  <line x1="42" y1="28" x2="42" y2="40" stroke="#34D399" stroke-width="3.5" />
  <line x1="42" y1="46" x2="42" y2="54" stroke="#34D399" stroke-width="3.5" />
  <line x1="42" y1="60" x2="42" y2="72" stroke="#34D399" stroke-width="3.5" />
  <!-- Drain lead -->
  <path d="M 42 34 L 70 34 L 70 10" stroke="#10B981" stroke-width="3" stroke-linecap="round" fill="none" />
  <!-- Source lead with substrate connection -->
  <path d="M 42 66 L 70 66 L 70 90" stroke="#10B981" stroke-width="3" stroke-linecap="round" fill="none" />
  <path d="M 42 50 L 70 50 L 70 66" stroke="#10B981" stroke-width="2.5" fill="none" />
  <!-- Substrate Arrow (pointing in for N-channel) -->
  <polygon points="46,50 56,45 56,55" fill="#34D399" />
  <text x="78" y="24" font-family="monospace" font-size="12" font-weight="900" fill="#34D399">D</text>
  <text x="78" y="86" font-family="monospace" font-size="12" font-weight="900" fill="#34D399">S</text>
  <text x="14" y="44" font-family="monospace" font-size="12" font-weight="900" fill="#34D399">G</text>
</svg>'''
        },
        "op_amp": {
            "title": "Operational Amplifier (Op-Amp)",
            "color": "#F43F5E",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Triangle Amplifier -->
  <polygon points="24,14 84,50 24,86" fill="#0F172A" stroke="#F43F5E" stroke-width="3" stroke-linejoin="round" />
  <!-- Inverting (-) Input -->
  <line x1="6" y1="32" x2="24" y2="32" stroke="#F43F5E" stroke-width="3" stroke-linecap="round" />
  <text x="32" y="37" font-family="monospace" font-size="16" font-weight="900" fill="#FB7185">−</text>
  <!-- Non-inverting (+) Input -->
  <line x1="6" y1="68" x2="24" y2="68" stroke="#F43F5E" stroke-width="3" stroke-linecap="round" />
  <text x="31" y="73" font-family="monospace" font-size="16" font-weight="900" fill="#FB7185">+</text>
  <!-- Output Lead -->
  <line x1="84" y1="50" x2="96" y2="50" stroke="#F43F5E" stroke-width="3" stroke-linecap="round" />
  <!-- Power rails -->
  <line x1="54" y1="32" x2="54" y2="12" stroke="#F43F5E" stroke-width="2" />
  <line x1="54" y1="68" x2="54" y2="88" stroke="#F43F5E" stroke-width="2" />
</svg>'''
        },
        "pwm_generator": {
            "title": "PWM Square Wave Generator",
            "color": "#F59E0B",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <rect x="8" y="16" width="84" height="68" rx="8" fill="#0F172A" stroke="#F59E0B" stroke-width="3" />
  <!-- Clean PWM Square Wave Trace with 75% duty cycle -->
  <path d="M 16 64 L 32 64 L 32 36 L 68 36 L 68 64 L 84 64" fill="none" stroke="#FBBF24" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" />
  <!-- Pulse Width Measurement markers -->
  <line x1="32" y1="28" x2="68" y2="28" stroke="#38BDF8" stroke-width="1.5" stroke-dasharray="3,3" />
  <text x="50" y="24" font-family="monospace" font-size="9" font-weight="900" fill="#38BDF8" text-anchor="middle">DUTY: 75%</text>
  <circle cx="50" cy="50" r="3" fill="#F59E0B" />
</svg>'''
        },
        "i2c_spi_bus": {
            "title": "I2C / SPI Communication Bus",
            "color": "#38BDF8",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Dual Clock & Data lines -->
  <rect x="10" y="20" width="80" height="60" rx="8" fill="#0F172A" stroke="#38BDF8" stroke-width="3" />
  <!-- SCL Clock Wave -->
  <path d="M 18 38 L 28 38 L 28 30 L 38 30 L 38 38 L 48 38 L 48 30 L 58 30 L 58 38 L 82 38" fill="none" stroke="#00E5FF" stroke-width="2.5" />
  <text x="82" y="32" font-family="monospace" font-size="8" font-weight="900" fill="#00E5FF">SCL</text>
  <!-- SDA Data Packets -->
  <path d="M 18 62 L 32 62 L 40 54 L 56 54 L 64 62 L 82 62" fill="none" stroke="#38BDF8" stroke-width="2.5" />
  <text x="82" y="68" font-family="monospace" font-size="8" font-weight="900" fill="#38BDF8">SDA</text>
  <!-- Pullup resistor hints -->
  <circle cx="28" cy="46" r="3" fill="#F59E0B" />
  <circle cx="48" cy="46" r="3" fill="#F59E0B" />
</svg>'''
        },
        "motor_driver": {
            "title": "H-Bridge Motor Driver",
            "color": "#EC4899",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Driver Module Enclosure -->
  <rect x="12" y="14" width="76" height="72" rx="8" fill="#0F172A" stroke="#EC4899" stroke-width="3" />
  <!-- Central Motor Circle (M) -->
  <circle cx="50" cy="50" r="18" fill="#1E293B" stroke="#F472B6" stroke-width="2.5" />
  <text x="50" y="56" font-family="monospace" font-size="16" font-weight="900" fill="#F472B6" text-anchor="middle">M</text>
  <!-- 4 Transistor Switch Quadrants (H-Bridge) -->
  <circle cx="26" cy="30" r="4" fill="#10B981" />
  <circle cx="74" cy="30" r="4" fill="#EF4444" />
  <circle cx="26" cy="70" r="4" fill="#EF4444" />
  <circle cx="74" cy="70" r="4" fill="#10B981" />
  <path d="M 30 30 L 40 40 M 70 30 L 60 40 M 30 70 L 40 60 M 70 70 L 60 60" stroke="#EC4899" stroke-width="2" />
</svg>'''
        },
        "sensor_node": {
            "title": "Analog / Digital Sensor Node",
            "color": "#14B8A6",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="42" fill="#0F172A" stroke="#14B8A6" stroke-width="3" />
  <!-- Acoustic/Wave Sensor Concentric Arcs -->
  <path d="M 40 28 A 24 24 0 0 1 60 28" fill="none" stroke="#2DD4BF" stroke-width="3" stroke-linecap="round" />
  <path d="M 32 20 A 36 36 0 0 1 68 20" fill="none" stroke="#2DD4BF" stroke-width="3" stroke-linecap="round" />
  <!-- Transducer Crystal Core -->
  <rect x="36" y="38" width="28" height="24" rx="4" fill="#1E293B" stroke="#14B8A6" stroke-width="2" />
  <path d="M 42 70 L 42 86 M 58 70 L 58 86" stroke="#14B8A6" stroke-width="3" stroke-linecap="round" />
</svg>'''
        },
        "battery_supply": {
            "title": "Lithium Battery Power Rail",
            "color": "#EAB308",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Battery Cell Terminal -->
  <rect x="42" y="12" width="16" height="8" rx="2" fill="#CA8A04" />
  <!-- Cell Cylinder Body -->
  <rect x="24" y="20" width="52" height="68" rx="8" fill="#0F172A" stroke="#EAB308" stroke-width="3" />
  <!-- Energy Gauge Bars -->
  <rect x="32" y="64" width="36" height="12" rx="3" fill="#10B981" />
  <rect x="32" y="48" width="36" height="12" rx="3" fill="#10B981" />
  <rect x="32" y="32" width="36" height="12" rx="3" fill="#EAB308" />
  <!-- Voltage bolt -->
  <polygon points="52,36 44,48 48,48 46,58 56,46 51,46" fill="#FDE047" />
</svg>'''
        },
        "adc_converter": {
            "title": "ADC Analog-to-Digital Converter",
            "color": "#6366F1",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <rect x="12" y="18" width="76" height="64" rx="8" fill="#0F172A" stroke="#6366F1" stroke-width="3" />
  <!-- Sine wave input left -->
  <path d="M 18 50 Q 24 34 30 50 T 42 50" fill="none" stroke="#A5B4FC" stroke-width="2.5" />
  <!-- Divider Line -->
  <line x1="50" y1="26" x2="50" y2="74" stroke="#4F46E5" stroke-width="2" stroke-dasharray="3,3" />
  <!-- Binary 0101 output right -->
  <text x="68" y="42" font-family="monospace" font-size="11" font-weight="900" fill="#38BDF8" text-anchor="middle">101</text>
  <text x="68" y="62" font-family="monospace" font-size="11" font-weight="900" fill="#38BDF8" text-anchor="middle">011</text>
</svg>'''
        },
    }

    for key, info in electronics_icons.items():
        svg_file = dest_dir / f"{key}.svg"
        svg_file.write_text(info["svg"], encoding="utf-8")
        manifest[key] = {
            "key": key,
            "domain": "electronics_embedded",
            "title": info["title"],
            "svg_path": f"assets/visual_library/electronics_embedded/{key}.svg",
            "png_path": None,
            "accent_color": info["color"],
        }


# ============================================================================
# 3. ARTIFICIAL INTELLIGENCE & MACHINE LEARNING (Vector SVGs)
# ============================================================================

def build_ai_ml_assets(manifest: Dict[str, Any]):
    """Generate crisp vector SVGs for modern AI/ML architectures."""
    dest_dir = LIBRARY_DIR / "ai_ml"

    ai_icons = {
        "transformer_attention": {
            "title": "Transformer Self-Attention Block",
            "color": "#8B5CF6",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Multi-Head Attention Matrix Structure -->
  <rect x="10" y="12" width="80" height="76" rx="8" fill="#0F172A" stroke="#8B5CF6" stroke-width="3" />
  <!-- Q, K, V Input Nodes -->
  <circle cx="28" cy="28" r="8" fill="#38BDF8" />
  <text x="28" y="32" font-family="monospace" font-size="10" font-weight="900" fill="#0F172A" text-anchor="middle">Q</text>
  <circle cx="50" cy="28" r="8" fill="#818CF8" />
  <text x="50" y="32" font-family="monospace" font-size="10" font-weight="900" fill="#0F172A" text-anchor="middle">K</text>
  <circle cx="72" cy="28" r="8" fill="#C084FC" />
  <text x="72" y="32" font-family="monospace" font-size="10" font-weight="900" fill="#0F172A" text-anchor="middle">V</text>
  <!-- Scaled Dot-Product Core -->
  <rect x="22" y="46" width="56" height="18" rx="4" fill="#1E1B4B" stroke="#A78BFA" stroke-width="2" />
  <text x="50" y="58" font-family="monospace" font-size="9" font-weight="900" fill="#C4B5FD" text-anchor="middle">Q·Kᵀ / √d</text>
  <!-- Softmax Distribution Output -->
  <path d="M 30 76 L 40 68 L 50 78 L 60 64 L 70 76" fill="none" stroke="#F43F5E" stroke-width="2.5" stroke-linecap="round" />
</svg>'''
        },
        "neural_network": {
            "title": "Deep Neural Network (MLP)",
            "color": "#EC4899",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Synaptic Synapses Connections -->
  <line x1="22" y1="28" x2="50" y2="20" stroke="#F472B6" stroke-width="1.5" opacity="0.6" />
  <line x1="22" y1="28" x2="50" y2="50" stroke="#F472B6" stroke-width="1.5" opacity="0.6" />
  <line x1="22" y1="50" x2="50" y2="20" stroke="#F472B6" stroke-width="1.5" opacity="0.6" />
  <line x1="22" y1="50" x2="50" y2="80" stroke="#F472B6" stroke-width="1.5" opacity="0.6" />
  <line x1="22" y1="72" x2="50" y2="50" stroke="#F472B6" stroke-width="1.5" opacity="0.6" />
  <line x1="22" y1="72" x2="50" y2="80" stroke="#F472B6" stroke-width="1.5" opacity="0.6" />
  <line x1="50" y1="20" x2="78" y2="38" stroke="#38BDF8" stroke-width="2" />
  <line x1="50" y1="50" x2="78" y2="38" stroke="#38BDF8" stroke-width="2" />
  <line x1="50" y1="50" x2="78" y2="62" stroke="#38BDF8" stroke-width="2" />
  <line x1="50" y1="80" x2="78" y2="62" stroke="#38BDF8" stroke-width="2" />
  <!-- Input Layer Nodes -->
  <circle cx="22" cy="28" r="6" fill="#0F172A" stroke="#EC4899" stroke-width="2.5" />
  <circle cx="22" cy="50" r="6" fill="#0F172A" stroke="#EC4899" stroke-width="2.5" />
  <circle cx="22" cy="72" r="6" fill="#0F172A" stroke="#EC4899" stroke-width="2.5" />
  <!-- Hidden Layer Nodes -->
  <circle cx="50" cy="20" r="7" fill="#1E293B" stroke="#F43F5E" stroke-width="2.5" />
  <circle cx="50" cy="50" r="7" fill="#1E293B" stroke="#F43F5E" stroke-width="2.5" />
  <circle cx="50" cy="80" r="7" fill="#1E293B" stroke="#F43F5E" stroke-width="2.5" />
  <!-- Output Layer Nodes -->
  <circle cx="78" cy="38" r="8" fill="#38BDF8" stroke="#00E5FF" stroke-width="2.5" />
  <circle cx="78" cy="62" r="8" fill="#38BDF8" stroke="#00E5FF" stroke-width="2.5" />
</svg>'''
        },
        "embedding_matrix": {
            "title": "Dense Token Embedding Matrix",
            "color": "#38BDF8",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <rect x="12" y="14" width="76" height="72" rx="6" fill="#0F172A" stroke="#38BDF8" stroke-width="3" />
  <!-- Heatmap Vector Matrix Cells -->
  <rect x="20" y="24" width="14" height="14" rx="2" fill="#0284C7" />
  <rect x="38" y="24" width="14" height="14" rx="2" fill="#00E5FF" />
  <rect x="56" y="24" width="14" height="14" rx="2" fill="#38BDF8" />
  <rect x="74" y="24" width="8" height="14" rx="1" fill="#0369A1" />
  <rect x="20" y="42" width="14" height="14" rx="2" fill="#00E5FF" />
  <rect x="38" y="42" width="14" height="14" rx="2" fill="#F43F5E" />
  <rect x="56" y="42" width="14" height="14" rx="2" fill="#0284C7" />
  <rect x="74" y="42" width="8" height="14" rx="1" fill="#38BDF8" />
  <rect x="20" y="60" width="14" height="14" rx="2" fill="#38BDF8" />
  <rect x="38" y="60" width="14" height="14" rx="2" fill="#0284C7" />
  <rect x="56" y="60" width="14" height="14" rx="2" fill="#10B981" />
  <rect x="74" y="60" width="8" height="14" rx="1" fill="#00E5FF" />
  <text x="50" y="82" font-family="monospace" font-size="8" font-weight="900" fill="#94A3B8" text-anchor="middle">D_MODEL = 768</text>
</svg>'''
        },
        "vector_database": {
            "title": "Vector Database (k-NN Similarity)",
            "color": "#10B981",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Cylindrical Storage Base -->
  <ellipse cx="50" cy="28" rx="38" ry="14" fill="#1E293B" stroke="#10B981" stroke-width="3" />
  <path d="M 12 28 L 12 72 C 12 86 88 86 88 72 L 88 28" fill="#0F172A" stroke="#10B981" stroke-width="3" />
  <ellipse cx="50" cy="50" rx="38" ry="14" fill="none" stroke="#059669" stroke-width="1.5" stroke-dasharray="4,3" />
  <ellipse cx="50" cy="72" rx="38" ry="14" fill="none" stroke="#10B981" stroke-width="2" />
  <!-- Clustered Data Points with Nearest-Neighbor Ray -->
  <circle cx="38" cy="46" r="3.5" fill="#38BDF8" />
  <circle cx="48" cy="54" r="3.5" fill="#38BDF8" />
  <circle cx="62" cy="44" r="4.5" fill="#F43F5E" />
  <line x1="48" y1="54" x2="62" y2="44" stroke="#F59E0B" stroke-width="1.5" stroke-dasharray="2,2" />
</svg>'''
        },
        "tokenizer": {
            "title": "Subword BPE Tokenizer",
            "color": "#F59E0B",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Text to Tokens Processor -->
  <rect x="8" y="20" width="84" height="60" rx="8" fill="#0F172A" stroke="#F59E0B" stroke-width="3" />
  <!-- Raw word slicing into tokens -->
  <rect x="16" y="32" width="28" height="18" rx="4" fill="#1E293B" stroke="#FBBF24" stroke-width="1.5" />
  <text x="30" y="44" font-family="monospace" font-size="10" font-weight="900" fill="#FBBF24" text-anchor="middle">auto</text>
  <rect x="48" y="32" width="36" height="18" rx="4" fill="#1E293B" stroke="#38BDF8" stroke-width="1.5" />
  <text x="66" y="44" font-family="monospace" font-size="10" font-weight="900" fill="#38BDF8" text-anchor="middle">##matic</text>
  <!-- Token IDs -->
  <text x="30" y="66" font-family="monospace" font-size="9" font-weight="900" fill="#10B981" text-anchor="middle">[4821]</text>
  <text x="66" y="66" font-family="monospace" font-size="9" font-weight="900" fill="#10B981" text-anchor="middle">[9104]</text>
</svg>'''
        },
        "gpu_tensor_core": {
            "title": "GPU Tensor Core MMA Accelerator",
            "color": "#10B981",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Nvidia-Green Tensor Core Matrix -->
  <rect x="14" y="14" width="72" height="72" rx="8" fill="#0F172A" stroke="#76B900" stroke-width="3" />
  <!-- 4x4 Systolic Array Points -->
  <g fill="#76B900">
    <circle cx="32" cy="32" r="3" /><circle cx="44" cy="32" r="3" /><circle cx="56" cy="32" r="3" /><circle cx="68" cy="32" r="3" />
    <circle cx="32" cy="44" r="3" /><circle cx="44" cy="44" r="4" fill="#00E5FF" /><circle cx="56" cy="44" r="4" fill="#00E5FF" /><circle cx="68" cy="44" r="3" />
    <circle cx="32" cy="56" r="3" /><circle cx="44" cy="56" r="4" fill="#00E5FF" /><circle cx="56" cy="56" r="4" fill="#00E5FF" /><circle cx="68" cy="56" r="3" />
    <circle cx="32" cy="68" r="3" /><circle cx="44" cy="68" r="3" /><circle cx="56" cy="68" r="3" /><circle cx="68" cy="68" r="3" />
  </g>
  <text x="50" y="80" font-family="monospace" font-size="7" font-weight="900" fill="#76B900" text-anchor="middle">FP16 MMA CORE</text>
</svg>'''
        },
        "llm_agent": {
            "title": "Autonomous LLM Reasoning Agent",
            "color": "#06B6D4",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <circle cx="50" cy="50" r="42" fill="#0F172A" stroke="#06B6D4" stroke-width="3" />
  <!-- Central Brain / Reasoning Core -->
  <circle cx="50" cy="50" r="20" fill="#164E63" stroke="#22D3EE" stroke-width="2" />
  <!-- 3 External Orbiting Tool Dispatchers (Memory, Tools, Reflection) -->
  <circle cx="50" cy="18" r="7" fill="#F59E0B" />
  <circle cx="22" cy="66" r="7" fill="#10B981" />
  <circle cx="78" cy="66" r="7" fill="#8B5CF6" />
  <line x1="50" y1="30" x2="50" y2="25" stroke="#06B6D4" stroke-width="2" />
  <line x1="36" y1="60" x2="28" y2="64" stroke="#06B6D4" stroke-width="2" />
  <line x1="64" y1="60" x2="72" y2="64" stroke="#06B6D4" stroke-width="2" />
</svg>'''
        },
        "gradient_optimizer": {
            "title": "Adam / SGD Gradient Optimizer",
            "color": "#EF4444",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Loss Landscape Contour Rings -->
  <ellipse cx="50" cy="50" rx="42" ry="24" fill="#0F172A" stroke="#EF4444" stroke-width="3" />
  <ellipse cx="50" cy="50" rx="28" ry="16" fill="none" stroke="#F87171" stroke-width="2" />
  <ellipse cx="50" cy="50" rx="14" ry="8" fill="none" stroke="#FCA5A5" stroke-width="1.5" />
  <!-- Descent Momentum Arrow -->
  <path d="M 22 36 Q 36 60 48 50" fill="none" stroke="#00E5FF" stroke-width="3.5" stroke-linecap="round" />
  <polygon points="48,50 40,46 44,55" fill="#00E5FF" />
  <circle cx="50" cy="50" r="3" fill="#10B981" />
</svg>'''
        },
    }

    for key, info in ai_icons.items():
        svg_file = dest_dir / f"{key}.svg"
        svg_file.write_text(info["svg"], encoding="utf-8")
        manifest[key] = {
            "key": key,
            "domain": "ai_ml",
            "title": info["title"],
            "svg_path": f"assets/visual_library/ai_ml/{key}.svg",
            "png_path": None,
            "accent_color": info["color"],
        }


# ============================================================================
# 4. COMPUTER SCIENCE & OPERATING SYSTEMS (Vector SVGs)
# ============================================================================

def build_cs_systems_assets(manifest: Dict[str, Any]):
    """Generate crisp vector SVGs for operating systems, memory, and architecture."""
    dest_dir = LIBRARY_DIR / "cs_systems"

    cs_icons = {
        "cpu_alu": {
            "title": "Arithmetic Logic Unit (ALU)",
            "color": "#3B82F6",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Distinctive V-shaped ALU Block -->
  <polygon points="15,15 42,15 50,35 58,15 85,15 72,85 28,85" fill="#0F172A" stroke="#3B82F6" stroke-width="3" stroke-linejoin="round" />
  <!-- Input A & B -->
  <text x="30" y="32" font-family="monospace" font-size="11" font-weight="900" fill="#60A5FA">A</text>
  <text x="65" y="32" font-family="monospace" font-size="11" font-weight="900" fill="#60A5FA">B</text>
  <text x="50" y="60" font-family="monospace" font-size="14" font-weight="900" fill="#00E5FF" text-anchor="middle">ALU</text>
  <!-- Output Lead Bottom -->
  <line x1="50" y1="85" x2="50" y2="95" stroke="#3B82F6" stroke-width="3" stroke-linecap="round" />
</svg>'''
        },
        "l1_l2_cache": {
            "title": "L1/L2 High-Speed CPU Cache",
            "color": "#10B981",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <rect x="12" y="14" width="76" height="72" rx="8" fill="#0F172A" stroke="#10B981" stroke-width="3" />
  <!-- Fast SRAM Cache Blocks -->
  <rect x="20" y="24" width="60" height="20" rx="4" fill="#1E293B" stroke="#34D399" stroke-width="1.5" />
  <text x="32" y="38" font-family="monospace" font-size="10" font-weight="900" fill="#34D399">L1$ (0.5ns)</text>
  <rect x="20" y="52" width="60" height="24" rx="4" fill="#1E293B" stroke="#059669" stroke-width="1.5" />
  <text x="32" y="68" font-family="monospace" font-size="10" font-weight="900" fill="#6EE7B7">L2$ (2.8ns)</text>
</svg>'''
        },
        "ram_memory": {
            "title": "DDR5 System RAM Module",
            "color": "#F59E0B",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- RAM Stick PCB -->
  <rect x="8" y="28" width="84" height="44" rx="4" fill="#064E3B" stroke="#F59E0B" stroke-width="2.5" />
  <!-- DRAM Chips -->
  <rect x="16" y="34" width="14" height="20" rx="2" fill="#0F172A" stroke="#38BDF8" stroke-width="1" />
  <rect x="34" y="34" width="14" height="20" rx="2" fill="#0F172A" stroke="#38BDF8" stroke-width="1" />
  <rect x="52" y="34" width="14" height="20" rx="2" fill="#0F172A" stroke="#38BDF8" stroke-width="1" />
  <rect x="70" y="34" width="14" height="20" rx="2" fill="#0F172A" stroke="#38BDF8" stroke-width="1" />
  <!-- Gold Finger Contacts -->
  <path d="M 14 72 L 14 78 M 22 72 L 22 78 M 30 72 L 30 78 M 38 72 L 38 78 M 46 72 L 46 78 M 54 72 L 54 78 M 62 72 L 62 78 M 70 72 L 70 78 M 78 72 L 78 78 M 86 72 L 86 78" stroke="#FBBF24" stroke-width="2" />
</svg>'''
        },
        "os_kernel": {
            "title": "Operating System Kernel / Ring 0",
            "color": "#8B5CF6",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Privilege Rings 3 (User) to 0 (Kernel) -->
  <circle cx="50" cy="50" r="44" fill="#0F172A" stroke="#8B5CF6" stroke-width="3" />
  <circle cx="50" cy="50" r="30" fill="#1E1B4B" stroke="#A78BFA" stroke-width="2" stroke-dasharray="4,3" />
  <circle cx="50" cy="50" r="16" fill="#4C1D95" stroke="#C4B5FD" stroke-width="2" />
  <text x="50" y="54" font-family="monospace" font-size="8" font-weight="900" fill="#EDE9FE" text-anchor="middle">RING 0</text>
  <text x="50" y="28" font-family="monospace" font-size="6" font-weight="900" fill="#A78BFA" text-anchor="middle">SYSCALL</text>
</svg>'''
        },
        "docker_container": {
            "title": "Docker OCI Container Runtime",
            "color": "#0284C7",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Isometric Shipping Container / Whale -->
  <rect x="14" y="24" width="72" height="52" rx="6" fill="#0F172A" stroke="#0284C7" stroke-width="3" />
  <!-- 3x2 Container Grid Boxes -->
  <rect x="22" y="32" width="14" height="14" rx="2" fill="#0369A1" stroke="#38BDF8" stroke-width="1.5" />
  <rect x="42" y="32" width="14" height="14" rx="2" fill="#0369A1" stroke="#38BDF8" stroke-width="1.5" />
  <rect x="62" y="32" width="14" height="14" rx="2" fill="#0369A1" stroke="#38BDF8" stroke-width="1.5" />
  <rect x="22" y="52" width="14" height="14" rx="2" fill="#0369A1" stroke="#38BDF8" stroke-width="1.5" />
  <rect x="42" y="52" width="14" height="14" rx="2" fill="#0369A1" stroke="#38BDF8" stroke-width="1.5" />
  <rect x="62" y="52" width="14" height="14" rx="2" fill="#0369A1" stroke="#38BDF8" stroke-width="1.5" />
</svg>'''
        },
        "btree_database": {
            "title": "B+ Tree Index Database Engine",
            "color": "#EC4899",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Root Node -->
  <rect x="36" y="14" width="28" height="16" rx="3" fill="#1E293B" stroke="#EC4899" stroke-width="2" />
  <!-- Branch lines -->
  <line x1="42" y1="30" x2="26" y2="48" stroke="#F472B6" stroke-width="2" />
  <line x1="58" y1="30" x2="74" y2="48" stroke="#F472B6" stroke-width="2" />
  <!-- 2 Child Branch Nodes -->
  <rect x="12" y="48" width="28" height="16" rx="3" fill="#1E293B" stroke="#EC4899" stroke-width="2" />
  <rect x="60" y="48" width="28" height="16" rx="3" fill="#1E293B" stroke="#EC4899" stroke-width="2" />
  <!-- Leaf Sequence Nodes -->
  <rect x="6" y="76" width="24" height="14" rx="2" fill="#0F172A" stroke="#10B981" stroke-width="1.5" />
  <rect x="38" y="76" width="24" height="14" rx="2" fill="#0F172A" stroke="#10B981" stroke-width="1.5" />
  <rect x="70" y="76" width="24" height="14" rx="2" fill="#0F172A" stroke="#10B981" stroke-width="1.5" />
</svg>'''
        },
        "api_gateway": {
            "title": "API Gateway & Reverse Proxy",
            "color": "#F59E0B",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <polygon points="50,10 88,32 88,76 50,96 12,76 12,32" fill="#0F172A" stroke="#F59E0B" stroke-width="3" />
  <path d="M 30 40 L 50 52 L 70 40 M 50 52 L 50 78" stroke="#FBBF24" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
  <circle cx="50" cy="52" r="5" fill="#F59E0B" />
</svg>'''
        },
        "web_browser": {
            "title": "Web Browser Engine (DOM/V8)",
            "color": "#38BDF8",
            "svg": '''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
  <!-- Browser Window Frame -->
  <rect x="10" y="18" width="80" height="64" rx="6" fill="#0F172A" stroke="#38BDF8" stroke-width="3" />
  <!-- Tab / Address Bar Header -->
  <path d="M 10 32 L 90 32" stroke="#38BDF8" stroke-width="2" />
  <circle cx="20" cy="25" r="2.5" fill="#EF4444" />
  <circle cx="28" cy="25" r="2.5" fill="#F59E0B" />
  <circle cx="36" cy="25" r="2.5" fill="#10B981" />
  <!-- Address bar pill -->
  <rect x="46" y="22" width="36" height="6" rx="3" fill="#1E293B" />
  <!-- Web Content Layout Grid -->
  <rect x="18" y="40" width="36" height="18" rx="3" fill="#0284C7" opacity="0.4" />
  <rect x="60" y="40" width="22" height="34" rx="3" fill="#1E293B" stroke="#38BDF8" stroke-width="1" />
  <line x1="18" y1="64" x2="48" y2="64" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" />
  <line x1="18" y1="70" x2="40" y2="70" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" />
</svg>'''
        },
    }

    for key, info in cs_icons.items():
        svg_file = dest_dir / f"{key}.svg"
        svg_file.write_text(info["svg"], encoding="utf-8")
        manifest[key] = {
            "key": key,
            "domain": "cs_systems",
            "title": info["title"],
            "svg_path": f"assets/visual_library/cs_systems/{key}.svg",
            "png_path": None,
            "accent_color": info["color"],
        }


# ============================================================================
# 5. MASTER BUILD RUNNER
# ============================================================================

def main():
    print("=================================================================")
    print("🎨 BUILDING MULTI-DOMAIN VISUAL ASSET LIBRARY")
    print(f"   Target: {LIBRARY_DIR}")
    print("=================================================================")
    
    ensure_directories()
    manifest: Dict[str, Any] = {}

    print("\n[1/4] Building networking_cloud assets...")
    build_networking_cloud_assets(manifest)

    print("[2/4] Building electronics_embedded assets...")
    build_electronics_embedded_assets(manifest)

    print("[3/4] Building ai_ml assets...")
    build_ai_ml_assets(manifest)

    print("[4/4] Building cs_systems assets...")
    build_cs_systems_assets(manifest)

    manifest_file = LIBRARY_DIR / "manifest.json"
    manifest_data = {
        "version": "2.0.0",
        "total_assets": len(manifest),
        "domains": {
            d: [k for k, v in manifest.items() if v["domain"] == d]
            for d in DOMAINS
        },
        "assets": manifest,
    }

    manifest_file.write_text(json.dumps(manifest_data, indent=2), encoding="utf-8")
    print(f"\n✓ Master visual manifest created: {manifest_file}")
    print(f"✓ Total assets indexed: {len(manifest)} across {len(DOMAINS)} domains")
    for d, items in manifest_data["domains"].items():
        print(f"   - {d}: {len(items)} assets")
    print("=================================================================")


if __name__ == "__main__":
    main()
