#!/usr/bin/env python3
"""
HyperFrames Electronics Component Animation Test-Bench.
========================================================
Generates and renders standalone 3-second 1080x1920 HyperFrames MP4 clips
for all critical and complex electronic components to verify working-principle
animations (electron flow, depletion modulation, inversion channels, state switching).

Usage:
    python test_all_hyperframes_components.py --component n_channel_mosfet
    python test_all_hyperframes_components.py --all
    python test_all_hyperframes_components.py (runs all components by default)
"""

import os
import sys
import re
import time
import argparse
import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

# Ensure UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_ROOT = Path(__file__).parent.resolve()
sys.path.insert(0, str(PROJECT_ROOT))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("test_bench")

from main import load_config
from src.hyperframes_engine import (
    generate_hyperframes_html,
    render_hyperframes_clip,
    render_full_component_html,
)
from src.physical_animations import COMPONENT_MAP

# ─────────────────────────────────────────────────────────────────────────────
# 8 Critical Electronic Components Specification
# ─────────────────────────────────────────────────────────────────────────────
COMPONENTS_TEST_CONFIG = [
    {
        "key": "n_channel_mosfet",
        "name": "N-Channel MOSFET",
        "topic": "How an N-Channel MOSFET Works: Inversion Layer and Electron Conduction",
        "sentence": "A positive gate voltage creates an electric field that forms an inversion channel, allowing high-density electrons to stream from source to drain.",
        "duration": 3.0,
    },
    {
        "key": "pnp_bjt_transistor",
        "name": "PNP BJT Transistor",
        "topic": "How a PNP BJT Transistor Works: Hole Injection and Current Gain",
        "sentence": "A small base current collapses the base-emitter depletion barrier, triggering a massive amplified surge of hole current to the collector.",
        "duration": 3.0,
    },
    {
        "key": "npn_bjt_transistor",
        "name": "NPN BJT Transistor",
        "topic": "How an NPN BJT Transistor Works: Electron Flow and Beta Gain",
        "sentence": "Applying forward bias across the base-emitter junction injects electrons across the thin base, producing a large collector current.",
        "duration": 3.0,
    },
    {
        "key": "pn_junction_diode",
        "name": "P-N Junction Diode",
        "topic": "How a P-N Junction Diode Works: Depletion Collapse",
        "sentence": "Forward bias above 0.7 volts eliminates the central depletion layer, allowing charge carriers to cross freely and conduct current.",
        "duration": 3.0,
    },
    {
        "key": "electromechanical_relay",
        "name": "Electromechanical Relay",
        "topic": "How an Electromechanical Relay Works: Magnetic Armature Snap",
        "sentence": "Energizing the electromagnetic coil attracts the movable armature, closing the normally open contacts to power the secondary load.",
        "duration": 3.0,
    },
    {
        "key": "opamp_inverting_amplifier",
        "name": "Inverting Op-Amp",
        "topic": "How an Inverting Operational Amplifier Works: Virtual Ground",
        "sentence": "Negative feedback maintains the inverting terminal at virtual ground, generating an amplified output signal inverted in phase.",
        "duration": 3.0,
    },
    {
        "key": "transformer_step_down",
        "name": "Step-Down Transformer",
        "topic": "How a Step-Down Transformer Works: Core Magnetic Flux Coupling",
        "sentence": "Alternating current in the primary winding produces dynamic magnetic flux in the core, inducing a stepped-down voltage on the secondary.",
        "duration": 3.0,
    },
    {
        "key": "capacitor_charging",
        "name": "Capacitor Electrostatics",
        "topic": "How a Capacitor Charges: Electric Field and Charge Accumulation",
        "sentence": "Electric charges accumulate along the parallel plates, creating an intensifying dielectric electric field as voltage rises.",
        "duration": 3.0,
    },
]


def _probe_video_file(mp4_path: Path) -> Tuple[bool, float, str]:
    """Inspect the output mp4 duration and resolution using FFmpeg."""
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        ffmpeg_exe = get_ffmpeg_exe()
        res = subprocess.run([ffmpeg_exe, "-i", str(mp4_path)], capture_output=True, text=True)
        stderr = res.stderr

        duration = 0.0
        dur_match = re.search(r"Duration:\s*(\d+):(\d+):([\d\.]+)", stderr)
        if dur_match:
            hours, mins, secs = dur_match.groups()
            duration = int(hours) * 3600 + int(mins) * 60 + float(secs)

        res_match = re.search(r"(\d{3,4})x(\d{3,4})", stderr)
        resolution = f"{res_match.group(1)}x{res_match.group(2)}" if res_match else "unknown"

        is_valid = duration >= 2.8 and resolution == "1080x1920"
        return is_valid, duration, resolution
    except Exception as e:
        logger.warning(f"Failed to probe {mp4_path}: {e}")
        return False, 0.0, "error"


def run_component_test(
    comp_config: Dict[str, Any],
    output_dir: Path,
    config: dict,
    use_procedural: bool = False,
) -> Dict[str, Any]:
    """Generate and render a single test component clip."""
    key = comp_config["key"]
    name = comp_config["name"]
    topic = comp_config["topic"]
    sentence = comp_config["sentence"]
    duration = comp_config["duration"]

    output_mp4 = output_dir / f"{key}.mp4"
    if output_mp4.exists():
        output_mp4.unlink()

    print(f"\n======================================================================")
    print(f"🎬 TEST: {name} ({key})")
    print(f"   Topic:    {topic}")
    print(f"   Duration: {duration}s @ 30fps (1080x1920)")
    print(f"======================================================================")

    t0 = time.time()
    if use_procedural:
        html = render_full_component_html(key, topic=topic, sentence_text=sentence, duration=duration)
    else:
        html = generate_hyperframes_html(topic, sentence, duration, "hook", config)

    html_time = time.time() - t0
    print(f"   [HTML] Generated composition ({len(html)} chars) in {html_time:.2f}s")

    t1 = time.time()
    rendered_path = render_hyperframes_clip(html, str(output_mp4), duration=duration, fps=30)
    render_time = time.time() - t1

    exists = output_mp4.exists() and output_mp4.stat().st_size > 0
    size_bytes = output_mp4.stat().st_size if exists else 0
    size_kb = size_bytes / 1024.0

    valid_media, actual_dur, resolution = _probe_video_file(output_mp4) if exists else (False, 0.0, "none")

    status = "PASS" if (exists and valid_media) else "FAIL"

    print(f"   [RENDER] Result: {status} in {render_time:.2f}s ({size_kb:.1f} KB, {actual_dur:.2f}s, {resolution})")

    return {
        "key": key,
        "name": name,
        "status": status,
        "size_kb": f"{size_kb:.1f} KB",
        "duration": f"{actual_dur:.2f}s",
        "resolution": resolution,
        "render_time": f"{render_time:.1f}s",
        "path": str(output_mp4),
    }


def main():
    parser = argparse.ArgumentParser(description="HyperFrames Electronics Animation Test Bench")
    parser.add_argument(
        "--component",
        type=str,
        default=None,
        help="Specify single component key to test (e.g. n_channel_mosfet, pnp_bjt_transistor, etc.)"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Test all 8 components (default if --component is omitted)"
    )
    parser.add_argument(
        "--procedural",
        action="store_true",
        help="Force direct procedural physical template generation without calling LLM API"
    )
    args = parser.parse_args()

    config = load_config()

    output_dir = PROJECT_ROOT / "outputs/test_components"
    output_dir.mkdir(parents=True, exist_ok=True)

    targets = []
    if args.component:
        matched = [c for c in COMPONENTS_TEST_CONFIG if c["key"] == args.component.strip().lower()]
        if not matched:
            print(f"Error: Unknown component '{args.component}'. Available components:")
            for c in COMPONENTS_TEST_CONFIG:
                print(f"  - {c['key']}")
            sys.exit(1)
        targets = matched
    else:
        targets = COMPONENTS_TEST_CONFIG

    print("\n" + "#" * 70)
    print("⚡ HYPERFRAMES ELECTRONICS COMPONENT TEST BENCH")
    print(f"   Components to test: {len(targets)}")
    print(f"   Output Directory:   {output_dir}")
    print("#" * 70)

    results = []
    for comp in targets:
        res = run_component_test(comp, output_dir, config, use_procedural=args.procedural)
        results.append(res)

    # ─────────────────────────────────────────────────────────────────────────
    # Summary Table
    # ─────────────────────────────────────────────────────────────────────────
    print("\n" + "=" * 90)
    print("📊 OPERATIONAL SUMMARY TABLE")
    print("=" * 90)
    print(f"{'Component':<26} | {'Status':<6} | {'Duration':<9} | {'Resolution':<10} | {'Size':<10} | {'Render':<7}")
    print("-" * 90)
    for r in results:
        print(f"{r['name']:<26} | {r['status']:<6} | {r['duration']:<9} | {r['resolution']:<10} | {r['size_kb']:<10} | {r['render_time']:<7}")
    print("=" * 90)
    print("\nGenerated Artifacts:")
    for r in results:
        print(f"  [{r['status']}] {r['key']}: {r['path']}")

    failures = [r for r in results if r["status"] != "PASS"]
    if failures:
        print(f"\n❌ {len(failures)} component(s) failed verification.")
        sys.exit(1)
    else:
        print(f"\n✅ All {len(results)} component animation(s) PASSED verification successfully!")
        sys.exit(0)


if __name__ == "__main__":
    main()
