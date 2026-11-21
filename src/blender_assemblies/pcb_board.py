"""
src/blender_assemblies/pcb_board.py
====================================
Procedural 3D high-density multi-layer electronics PCB assembly:
  - Removable aluminum RF shield cover
  - Matte dark blue/green solder mask substrate
  - Gold plated exposed surface-mount test points and lands
  - QFP-style central microcontroller IC package with gull-wing leads
  - Ceramic MLCC capacitor array with solder fillets
  - Extruded aluminum finned power heatsink
  - Animated pulsing high-frequency signal traces
  - Callout badges
"""

import math
from typing import Dict, Any, List

import bpy
from .cad_helpers import (
    create_removable_cover,
    create_callout_badge,
    set_bezier_interpolation,
)


def build_pcb_board(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. MAIN PCB SUBSTRATE BOARD (1080x1920 portrait framing) ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    pcb = bpy.context.active_object
    pcb.name = "PCB_Substrate"
    pcb.scale = (2.2, 0.10, 3.2)
    pcb.data.materials.append(mats["pcb"])

    # Mounting screw holes in 4 corners
    for hx, hz in [(-0.95, -1.45), (0.95, -1.45), (-0.95, 1.45), (0.95, 1.45)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.15, vertices=16, location=(hx, 0.0, hz))
        hole = bpy.context.active_object
        hole.rotation_euler.x = math.radians(90.0)
        hole.name = "PCBMountHole"
        hole.data.materials.append(mats["gold"])

    # ── 2. REMOVABLE RF METAL SHIELD COVER (Starts closed, slides away at Beat 1) ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.45, 0.0))
    rf_shield = bpy.context.active_object
    rf_shield.name = "PCB_RFShieldCover"
    rf_shield.scale = (2.1, 0.15, 3.1)
    rf_shield.data.materials.append(mats["alu"])

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("PCB_RFShieldCover", rf_shield, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. CENTRAL QFP MICROCONTROLLER IC ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.12, 0.10))
    mcu = bpy.context.active_object
    mcu.name = "MCU_ICPackage"
    mcu.scale = (0.95, 0.14, 0.95)
    mcu.data.materials.append(mats["ic_black"])

    # IC Pins (Gull-wing perimeter leads)
    for side in range(4):
        ang = side * (math.pi / 2.0)
        for p in range(8):
            offset = -0.35 + p * 0.10
            px = offset if (side % 2 == 0) else (0.52 if side == 1 else -0.52)
            pz = (0.52 if side == 0 else -0.52) if (side % 2 == 0) else offset
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, -0.06, pz + 0.10))
            pin = bpy.context.active_object
            pin.scale = (0.04, 0.03, 0.04)
            pin.data.materials.append(mats["gold"])

    # ── 4. CERAMIC MLCC CAPACITOR ARRAY ──
    cap_positions = [
        (-0.70, -0.08, 0.50),
        (-0.70, -0.08, 0.30),
        (-0.70, -0.08, 0.10),
        (-0.70, -0.08, -0.10),
        (0.70, -0.08, 0.50),
        (0.70, -0.08, 0.30),
    ]
    for c_idx, (cx, cy, cz) in enumerate(cap_positions):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
        cap = bpy.context.active_object
        cap.name = f"MLCC_{c_idx}"
        cap.scale = (0.16, 0.08, 0.10)
        cap.data.materials.append(mats["silicon"])

        # End termination silver caps
        for end_z in [-0.04, 0.04]:
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz + end_z))
            end_cap = bpy.context.active_object
            end_cap.scale = (0.17, 0.082, 0.02)
            end_cap.data.materials.append(mats["steel"])

    # ── 5. FINNED ALUMINUM HEATSINK ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.16, -0.95))
    sink_base = bpy.context.active_object
    sink_base.name = "HeatsinkBase"
    sink_base.scale = (1.4, 0.12, 0.80)
    sink_base.data.materials.append(mats["alu"])

    # Cooling fins
    for fin_i in range(7):
        fz = -1.25 + fin_i * 0.10
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.32, fz))
        fin = bpy.context.active_object
        fin.scale = (1.4, 0.22, 0.02)
        fin.data.materials.append(mats["alu"])

    # ── 6. GLOWING BUS TRACES (Curved PCB traces) ──
    trace_coords = [
        [(-0.60, -0.06, 0.50), (-0.35, -0.06, 0.50), (-0.35, -0.06, 0.30)],
        [(0.60, -0.06, 0.50), (0.35, -0.06, 0.50), (0.35, -0.06, 0.30)],
        [(0.0, -0.06, 0.60), (0.0, -0.06, 1.10), (0.50, -0.06, 1.10)],
    ]
    for t_idx, pts in enumerate(trace_coords):
        c_data = bpy.data.curves.new(f"Trace_{t_idx}", type="CURVE")
        c_data.dimensions = "3D"
        c_data.bevel_depth = 0.025
        c_data.bevel_resolution = 3
        sp = c_data.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p_i, pt in enumerate(pts):
            sp.points[p_i].co = (*pt, 1.0)
        trace_obj = bpy.data.objects.new(f"GlowTrace_{t_idx}", c_data)
        scene.collection.objects.link(trace_obj)
        trace_obj.data.materials.append(mats["copper_pulse"])

    # ── 7. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_mcu = create_callout_badge("MCU", "MICROCONTROLLER (MCU)", (0.0, -1.15, 0.40), (0.0, -0.15, 0.10), (0.0, 0.85, 1.0), unhide_frame=unhide_f)
    c_mlcc = create_callout_badge("MLCC", "DECOUPLING CAPACITORS", (-0.65, -1.15, 0.10), (-0.70, -0.08, 0.30), (1.0, 0.75, 0.20), unhide_frame=unhide_f)
    c_sink = create_callout_badge("Sink", "POWER HEATSINK", (0.0, -1.15, -0.65), (0.0, -0.25, -0.95), (0.75, 0.85, 0.95), unhide_frame=unhide_f)
    c_trace = create_callout_badge("Trace", "HIGH-SPEED BUS TRACES", (0.65, -1.15, 0.50), (0.35, -0.06, 0.40), (1.0, 0.45, 0.0), unhide_frame=unhide_f)
