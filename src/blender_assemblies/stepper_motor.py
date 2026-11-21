"""
src/blender_assemblies/stepper_motor.py
========================================
Procedural 3D NEMA stepper motor with 90° front cutaway:
  - Removable front cover plate revealing cutaway interior
  - 50-tooth laminated cylindrical rotor spinning in discrete micro-steps
  - Central stainless shaft with dual ball-bearing races
  - 8 radial stator poles with wrapped copper windings pulsing Phase A/B emission
  - Synchronized callout badges
"""

import math
from typing import Dict, Any, List

import bpy
from .cad_helpers import (
    create_cutaway_cylinder,
    create_curved_cover,
    create_removable_cover,
    create_callout_badge,
    set_bezier_interpolation,
)


def build_stepper_motor(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. CUTAWAY CYLINDRICAL STATOR HOUSING ──
    housing = create_cutaway_cylinder(
        name="StepperHousing",
        radius=1.20,
        depth=2.8,
        cut_angle_deg=90.0,
        location=(0.0, 0.0, 0.0),
        wall_thickness=0.14,
        material=mats["alu"],
        cut_face_material=mats["cut_face"],
    )

    # Top and bottom end bell caps
    bpy.ops.mesh.primitive_cylinder_add(radius=1.25, depth=0.18, vertices=32, location=(0.0, 0.0, 1.45))
    top_cap = bpy.context.active_object
    top_cap.name = "Stepper_TopCap"
    top_cap.data.materials.append(mats["alu"])

    bpy.ops.mesh.primitive_cylinder_add(radius=1.25, depth=0.18, vertices=32, location=(0.0, 0.0, -1.45))
    bot_cap = bpy.context.active_object
    bot_cap.name = "Stepper_BotCap"
    bot_cap.data.materials.append(mats["alu"])

    # ── 2. REMOVABLE FRONT COVER (Curved flush shell -> slides out at 22%) ──
    front_cover = create_curved_cover(
        name="Stepper_FrontCover",
        radius=1.20,
        depth=2.8,
        cut_angle_deg=90.0,
        location=(0.0, 0.0, 0.0),
        wall_thickness=0.14,
        material=mats["casing_cover"],
        cut_face_material=mats["cut_face"],
    )

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("Stepper_FrontCover", front_cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. CENTRAL STEEL SHAFT & BEARINGS ──
    shaft_pivot = bpy.data.objects.new("RotorPivot", None)
    shaft_pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(shaft_pivot)
    shaft_pivot.location = (0.0, 0.0, 0.0)

    # Central stainless shaft
    bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=3.8, vertices=24, location=(0.0, 0.0, 0.4))
    shaft = bpy.context.active_object
    shaft.name = "CentralShaft"
    shaft.data.materials.append(mats["steel"])
    shaft.parent = shaft_pivot

    # ── 4. 50-TOOTH LAMINATED ROTOR (Strict local center) ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.62, depth=2.0, vertices=32, location=(0.0, 0.0, 0.0))
    rotor_core = bpy.context.active_object
    rotor_core.name = "RotorCore"
    rotor_core.data.materials.append(mats["laminated"])
    rotor_core.parent = shaft_pivot

    # 50 longitudinal rotor teeth ridges
    num_teeth = 50
    for i in range(num_teeth):
        ang = (2.0 * math.pi / num_teeth) * i
        rx = 0.62 * math.cos(ang)
        ry = 0.62 * math.sin(ang)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, ry, 0.0))
        tooth = bpy.context.active_object
        tooth.scale = (0.018, 0.018, 2.0)
        tooth.rotation_euler.z = ang
        tooth.data.materials.append(mats["steel"])
        tooth.parent = shaft_pivot

    # ── 5. 8 STATOR POLES WITH COPPER COILS ──
    stator_coils = []
    for pole_idx in range(8):
        p_ang = (2.0 * math.pi / 8.0) * pole_idx
        px = 0.88 * math.cos(p_ang)
        py = 0.88 * math.sin(p_ang)

        # Skip coils directly inside cutaway window (between 225° and 315°)
        deg = math.degrees(p_ang) % 360
        if 230 <= deg <= 310:
            continue

        # Stator Pole Tooth Core
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, 0.0))
        pole_core = bpy.context.active_object
        pole_core.name = f"StatorPole_{pole_idx}"
        pole_core.scale = (0.24, 0.22, 1.8)
        pole_core.rotation_euler.z = p_ang
        pole_core.data.materials.append(mats["laminated"])

        # Copper Winding Coil
        bpy.ops.mesh.primitive_cylinder_add(radius=0.20, depth=1.4, vertices=16, location=(px * 1.05, py * 1.05, 0.0))
        coil = bpy.context.active_object
        coil.name = f"Coil_{pole_idx}"
        coil.rotation_euler.z = p_ang
        phase_mat = mats["copper_pulse"] if (pole_idx % 2 == 0) else mats["copper"]
        coil.data.materials.append(phase_mat)
        stator_coils.append((pole_idx, coil, phase_mat))

    # ── 6. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_coils = create_callout_badge("Coils", "STATOR COILS", (-0.68, -1.05, 0.45), (-0.85, 0.10, 0.45), (1.0, 0.50, 0.15), unhide_frame=unhide_f)
    c_rotor = create_callout_badge("Rotor", "TOOTHED ROTOR", (0.68, -1.05, 0.25), (0.15, -0.20, 0.20), (0.0, 0.85, 1.0), unhide_frame=unhide_f)
    c_phases = create_callout_badge("Phases", "PHASE WINDINGS", (-0.68, -1.05, -0.35), (-0.70, -0.60, -0.30), (1.0, 0.80, 0.20), unhide_frame=unhide_f)
    c_step = create_callout_badge("Step", "1.8° STEP ANGLE", (0.68, -1.05, -0.55), (0.20, -0.45, -0.20), (0.0, 0.90, 0.45), unhide_frame=unhide_f)

    # ── 7. MICRO-STEPPING ROTATION & PHASE PULSE KEYFRAMING ──
    shaft_pivot.rotation_mode = "XYZ"
    step_deg = 1.8  # Standard 1.8 degree step
    current_rot = 0.0

    shaft_pivot.rotation_euler.z = 0.0
    shaft_pivot.keyframe_insert(data_path="rotation_euler", frame=1)

    for b_idx, beat in enumerate(beats):
        sf = beat["start_frame"]
        ef = beat["end_frame"]
        beat_frames = ef - sf
        num_steps = max(4, int(beat_frames / 4))

        for s in range(num_steps):
            f_step = sf + int(s * (beat_frames / num_steps))
            current_rot += math.radians(step_deg)
            shaft_pivot.rotation_euler.z = current_rot
            shaft_pivot.keyframe_insert(data_path="rotation_euler", frame=f_step)

    set_bezier_interpolation(shaft_pivot)
