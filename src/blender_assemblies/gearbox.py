"""
src/blender_assemblies/gearbox.py
==================================
Procedural 3D industrial reduction gearbox with:
  - Removable front casing cover
  - 3-stage compound reduction gear train (Involute spur gears)
  - Driver pinion (brass, 12t)
  - Compound intermediate gear (nylon, 36t / 14t)
  - Heavy output gear (polished steel, 42t)
  - Strict local-origin rotation on steel shafts
  - Torque vector callouts
"""

import math
from typing import Dict, Any, List

import bpy
from .cad_helpers import (
    create_toothed_gear,
    create_removable_cover,
    create_callout_badge,
    set_bezier_interpolation,
)


def build_gearbox(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. GEARBOX CASING ──
    # Back plate
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.9, 0.0))
    bp = bpy.context.active_object
    bp.name = "Gearbox_BackPlate"
    bp.scale = (2.6, 0.14, 2.8)
    bp.data.materials.append(mats["alu"])

    # Perimeter walls (Left, Right, Top, Bottom)
    walls = [
        ("Wall_Left", (-1.25, 0.35, 0.0), (0.14, 1.2, 2.8)),
        ("Wall_Right", (1.25, 0.35, 0.0), (0.14, 1.2, 2.8)),
        ("Wall_Top", (0.0, 0.35, 1.35), (2.6, 1.2, 0.14)),
        ("Wall_Bottom", (0.0, 0.35, -1.35), (2.6, 1.2, 0.14)),
    ]
    for w_name, w_loc, w_scale in walls:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=w_loc)
        w_obj = bpy.context.active_object
        w_obj.name = w_name
        w_obj.scale = w_scale
        w_obj.data.materials.append(mats["alu"])

    # ── 2. REMOVABLE FRONT CASING COVER ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.25, 0.0))
    cover = bpy.context.active_object
    cover.name = "Gearbox_FrontCover"
    cover.scale = (2.6, 0.14, 2.8)
    cover.data.materials.append(mats["casing_cover"])

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("Gearbox_FrontCover", cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. SHAFTS & BEARING HUBS ──
    # Input shaft (left, high speed) at (-0.65, 0.0)
    input_pivot = bpy.data.objects.new("InputShaftPivot", None)
    input_pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(input_pivot)
    input_pivot.location = (-0.65, 0.35, -0.45)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.10, depth=1.8, vertices=16, location=(0.0, 0.0, 0.0))
    in_shaft = bpy.context.active_object
    in_shaft.name = "InputShaft"
    in_shaft.data.materials.append(mats["steel"])
    in_shaft.parent = input_pivot

    # Intermediate shaft (center) at (0.05, 0.0)
    mid_pivot = bpy.data.objects.new("MidShaftPivot", None)
    mid_pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(mid_pivot)
    mid_pivot.location = (0.05, 0.35, 0.15)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.10, depth=1.8, vertices=16, location=(0.0, 0.0, 0.0))
    mid_shaft = bpy.context.active_object
    mid_shaft.name = "MidShaft"
    mid_shaft.data.materials.append(mats["steel"])
    mid_shaft.parent = mid_pivot

    # Output shaft (right, high torque) at (0.68, 0.0)
    out_pivot = bpy.data.objects.new("OutputShaftPivot", None)
    out_pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(out_pivot)
    out_pivot.location = (0.68, 0.35, 0.75)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=2.2, vertices=20, location=(0.0, 0.0, 0.2))
    out_shaft = bpy.context.active_object
    out_shaft.name = "OutputShaft"
    out_shaft.data.materials.append(mats["steel"])
    out_shaft.parent = out_pivot

    # ── 4. BMESH TOOTHED GEAR TRAIN (Strict local (0,0,0) centers) ──
    # Stage 1: Input Brass Pinion (12t, r=0.28)
    gear_in = create_toothed_gear("Gear_InputPinion", teeth=12, radius=0.28, thickness=0.24, location=(0.0, 0.0, -0.15), bore_radius=0.09, material=mats["brass"])
    gear_in.parent = input_pivot

    # Stage 2: Intermediate Compound Gear (36t large, 14t small)
    gear_mid_lg = create_toothed_gear("Gear_MidLarge", teeth=36, radius=0.68, thickness=0.20, location=(0.0, 0.0, -0.15), bore_radius=0.09, material=mats["nylon"])
    gear_mid_lg.parent = mid_pivot

    gear_mid_sm = create_toothed_gear("Gear_MidSmall", teeth=14, radius=0.32, thickness=0.24, location=(0.0, 0.0, 0.18), bore_radius=0.09, material=mats["nylon"])
    gear_mid_sm.parent = mid_pivot

    # Stage 3: Heavy Output Spur Gear (42t, r=0.82)
    gear_out = create_toothed_gear("Gear_OutputSpur", teeth=42, radius=0.82, thickness=0.28, location=(0.0, 0.0, 0.18), bore_radius=0.16, material=mats["steel"])
    gear_out.parent = out_pivot

    # ── 5. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_in = create_callout_badge("Input", "INPUT PINION", (-0.68, -1.05, -0.55), (-0.65, 0.10, -0.45), (1.0, 0.75, 0.20), unhide_frame=unhide_f)
    c_red = create_callout_badge("Stage", "REDUCTION GEARS", (0.0, -1.05, -0.20), (0.05, 0.10, 0.15), (0.0, 0.85, 1.0), unhide_frame=unhide_f)
    c_out = create_callout_badge("Output", "OUTPUT SHAFT", (0.68, -1.05, 0.45), (0.68, 0.10, 0.50), (0.0, 0.90, 0.45), unhide_frame=unhide_f)
    c_torq = create_callout_badge("Torque", "TORQUE MULTIPLIER", (0.68, -1.05, 0.15), (0.68, -0.20, 0.35), (1.0, 0.35, 0.10), unhide_frame=unhide_f)

    # ── 6. GEAR RATIO ROTATION KEYFRAMING ──
    input_pivot.rotation_mode = "XYZ"
    mid_pivot.rotation_mode = "XYZ"
    out_pivot.rotation_mode = "XYZ"

    # Input spins fast, mid spins slower (3x reduction), output spins slowest (9x total)
    input_pivot.rotation_euler.z = 0.0
    input_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    mid_pivot.rotation_euler.z = 0.0
    mid_pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    out_pivot.rotation_euler.z = 0.0
    out_pivot.keyframe_insert(data_path="rotation_euler", frame=1)

    total_in_rot = total_frames * 0.45  # high angular speed
    input_pivot.rotation_euler.z = total_in_rot
    input_pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    # mid rotates opposite direction, ratio = 12 / 36 = 1/3
    mid_pivot.rotation_euler.z = -total_in_rot * (12.0 / 36.0)
    mid_pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    # out rotates same direction as input, ratio = (12/36) * (14/42) = 1/3 * 1/3 = 1/9
    out_pivot.rotation_euler.z = total_in_rot * (12.0 / 36.0) * (14.0 / 42.0)
    out_pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)

    set_bezier_interpolation(input_pivot)
    set_bezier_interpolation(mid_pivot)
    set_bezier_interpolation(out_pivot)
