"""
src/blender_assemblies/brushless_motor.py
=========================================
Procedural 3D Drone Outrunner Brushless DC (BLDC) Motor with smooth animated cutaway:
  - Exterior outer bell + ventilated top hub + propeller adapter spinning from Frame 1
  - Smooth animated curved front cutaway cover gliding smoothly out of view (10% -> 24%)
  - 14 alternating North/South NdFeB permanent magnets orbiting on inner rotor skirt
  - 12 stationary laminated iron stator poles with copper coils pulsing in 3-phase ESC sequence (U, V, W)
  - Rotating magnetic flux arcs + 3 ESC phase leads + carbon-fiber arm base
  - Clamped 3D callout badges that reveal as the cutaway opens cleanly
"""

import math
from typing import Dict, Any, List

import bpy
from .cad_helpers import (
    create_mat,
    create_cutaway_cylinder,
    create_curved_cover,
    create_removable_cover,
    create_callout_badge,
    set_bezier_interpolation,
)


def _animate_phase_material(mat: bpy.types.Material, phase_idx: int, total_frames: int) -> None:
    """Animate cyclical 3-phase ESC magnetic pulse emission on a coil material."""
    if not mat or not mat.use_nodes:
        return
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf or "Emission Strength" not in bsdf.inputs:
        return

    em_input = bsdf.inputs["Emission Strength"]
    cycle_len = 18  # Smooth 0.6s 3-phase cycle at 30fps
    step = cycle_len // 3  # 6 frames per phase
    phase_offset = phase_idx * step

    # Before cutaway: gentle standby hum; during active rotation: crisp alternating phase pulses
    for f in range(1, total_frames + 1, 3):
        rel = (f - phase_offset) % cycle_len
        # Peak smoothly around rel == 0 using raised cosine lobe
        if rel <= step:
            val = 1.0 + 7.5 * (0.5 * (1.0 + math.cos(math.pi * rel / max(1, step))))
        elif rel >= cycle_len - step:
            val = 1.0 + 7.5 * (0.5 * (1.0 + math.cos(math.pi * (cycle_len - rel) / max(1, step))))
        else:
            val = 0.8
        em_input.default_value = val
        em_input.keyframe_insert(data_path="default_value", frame=f)


def build_brushless_motor(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── Dedicated PBR materials for BLDC drone motor ──
    mat_bell = create_mat("BLDC_GunmetalBell", (0.14, 0.17, 0.22, 1.0), metallic=0.82, roughness=0.28)
    mat_carbon = create_mat("BLDC_CarbonMount", (0.07, 0.08, 0.10, 1.0), metallic=0.15, roughness=0.42)
    mat_mag_n = create_mat(
        "BLDC_MagnetN", (0.08, 0.55, 0.98, 1.0), metallic=0.75, roughness=0.22,
        emission=(0.05, 0.65, 1.0, 1.0), emission_strength=1.4,
    )
    mat_mag_s = create_mat(
        "BLDC_MagnetS", (0.92, 0.24, 0.16, 1.0), metallic=0.75, roughness=0.22,
        emission=(1.0, 0.30, 0.12, 1.0), emission_strength=1.2,
    )
    mat_phase_u = create_mat(
        "BLDC_PhaseU", (0.88, 0.42, 0.14, 1.0), metallic=0.72, roughness=0.25,
        emission=(1.0, 0.45, 0.08, 1.0), emission_strength=2.5,
    )
    mat_phase_v = create_mat(
        "BLDC_PhaseV", (0.85, 0.44, 0.15, 1.0), metallic=0.72, roughness=0.25,
        emission=(0.0, 0.85, 1.0, 1.0), emission_strength=2.5,
    )
    mat_phase_w = create_mat(
        "BLDC_PhaseW", (0.90, 0.46, 0.16, 1.0), metallic=0.72, roughness=0.25,
        emission=(1.0, 0.78, 0.15, 1.0), emission_strength=2.5,
    )
    phase_mats = [mat_phase_u, mat_phase_v, mat_phase_w]
    for p_idx, p_mat in enumerate(phase_mats):
        _animate_phase_material(p_mat, p_idx, total_frames)

    # ── 1. CARBON-FIBER DRONE ARM MOUNT & STATIONARY STATOR BASE ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -1.28))
    arm_mount = bpy.context.active_object
    arm_mount.name = "BLDC_DroneArmBase"
    arm_mount.scale = (2.1, 1.8, 0.15)
    arm_mount.data.materials.append(mat_carbon)

    bpy.ops.mesh.primitive_cylinder_add(radius=1.18, depth=0.20, vertices=48, location=(0.0, 0.0, -1.08))
    stator_base = bpy.context.active_object
    stator_base.name = "BLDC_StatorBase"
    stator_base.data.materials.append(mats["alu"])

    # 4 brushed stainless hex mounting screws
    for b_idx in range(4):
        ang = math.radians(45 + b_idx * 90)
        bx, by = 0.88 * math.cos(ang), 0.88 * math.sin(ang)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.14, vertices=6, location=(bx, by, -1.16))
        bolt = bpy.context.active_object
        bolt.name = f"BLDC_MountBolt_{b_idx}"
        bolt.data.materials.append(mats["chrome"])

    # 3 glowing ESC phase wires feeding the bottom of the stator
    wire_colors = [mat_phase_u, mat_phase_v, mat_phase_w]
    for w_idx in range(3):
        offset_y = (w_idx - 1) * 0.18
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.045, depth=0.75, vertices=12,
            location=(-1.05, offset_y, -1.12),
            rotation=(0.0, math.radians(90.0), 0.0),
        )
        wire = bpy.context.active_object
        wire.name = f"BLDC_ESCWire_{w_idx}"
        wire.data.materials.append(wire_colors[w_idx])

    # Stationary central hollow stator post + dual ball bearings
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.75, vertices=28, location=(0.0, 0.0, -0.15))
    stator_post = bpy.context.active_object
    stator_post.name = "BLDC_StatorPost"
    stator_post.data.materials.append(mats["laminated"])

    for z_b, b_name in [(-0.88, "BearingLower"), (0.58, "BearingUpper")]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.33, depth=0.14, vertices=32, location=(0.0, 0.0, z_b))
        brg = bpy.context.active_object
        brg.name = f"BLDC_{b_name}"
        brg.data.materials.append(mats["chrome"])

    # ── 2. 12-POLE STATIONARY LAMINATED STATOR & 3-PHASE COPPER COILS ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.52, depth=1.10, vertices=36, location=(0.0, 0.0, -0.15))
    stator_ring = bpy.context.active_object
    stator_ring.name = "BLDC_StatorCore"
    stator_ring.data.materials.append(mats["laminated"])

    num_stator_poles = 12
    for pole_idx in range(num_stator_poles):
        ang = (2.0 * math.pi / num_stator_poles) * pole_idx
        px, py = 0.68 * math.cos(ang), 0.68 * math.sin(ang)

        # Laminated stator tooth + T-shoe head facing air-gap magnets
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(px, py, -0.15))
        tooth = bpy.context.active_object
        tooth.name = f"BLDC_StatorTooth_{pole_idx}"
        tooth.scale = (0.34, 0.14, 1.06)
        tooth.rotation_euler.z = ang
        tooth.data.materials.append(mats["laminated"])

        tx, ty = 0.87 * math.cos(ang), 0.87 * math.sin(ang)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(tx, ty, -0.15))
        shoe = bpy.context.active_object
        shoe.name = f"BLDC_StatorShoe_{pole_idx}"
        shoe.scale = (0.06, 0.30, 1.08)
        shoe.rotation_euler.z = ang
        shoe.data.materials.append(mats["steel"])

        # Wound copper stator coil around each tooth (3-phase alternating U/V/W)
        cx, cy = 0.68 * math.cos(ang), 0.68 * math.sin(ang)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, -0.15))
        coil = bpy.context.active_object
        coil.name = f"BLDC_CopperCoil_{pole_idx}"
        coil.scale = (0.26, 0.24, 1.00)
        coil.rotation_euler.z = ang
        bev = coil.modifiers.new("CoilBevel", "BEVEL")
        bev.width = 0.035
        bev.segments = 2
        coil.data.materials.append(phase_mats[pole_idx % 3])

    # ── 3. OUTER BELL SHROUD WITH SMOOTH ANIMATED FRONT CUTAWAY ──
    bell_cutaway = create_cutaway_cylinder(
        name="BLDC_OuterBell_Cutaway",
        radius=1.22,
        depth=1.42,
        cut_angle_deg=115.0,
        location=(0.0, 0.0, -0.12),
        wall_thickness=0.10,
        material=mat_bell,
        cut_face_material=mats["cut_face"],
    )

    front_cover = create_curved_cover(
        name="BLDC_OuterBell_FrontCover",
        radius=1.22,
        depth=1.42,
        cut_angle_deg=115.0,
        location=(0.0, 0.0, -0.12),
        wall_thickness=0.10,
        material=mat_bell,
        cut_face_material=mats["cut_face"],
    )

    # Smooth cutaway slide transition (10% -> 24% of reel, not an instant snap)
    cover_start = max(12, int(total_frames * 0.10))
    cover_end = max(cover_start + 18, int(total_frames * 0.24))
    create_removable_cover(
        "BLDC_OuterBell_FrontCover",
        front_cover,
        cover_start,
        cover_end,
        slide_delta=(0.85, -2.15, 0.35),
    )

    # ── 4. SPINNING ROTOR PIVOT (14 MAGNETS + VENTED TOP HUB + PROP SPINNER) ──
    rotor_pivot = bpy.data.objects.new("BLDC_RotorSpinPivot", None)
    rotor_pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(rotor_pivot)
    rotor_pivot.location = (0.0, 0.0, 0.0)

    # Lower rotor skirt rim connecting magnets smoothly around the base
    sk = bpy.ops.mesh.primitive_cylinder_add(radius=1.22, depth=0.16, vertices=48, location=(0.0, 0.0, -0.82))
    skirt_ring = bpy.context.active_object
    skirt_ring.name = "BLDC_RotorLowerRim"
    skirt_ring.data.materials.append(mats["steel"])
    skirt_ring.parent = rotor_pivot

    # 14 alternating North/South NdFeB curved bar magnets orbiting just inside the bell
    num_magnets = 14
    for m_idx in range(num_magnets):
        ang = (2.0 * math.pi / num_magnets) * m_idx
        mx, my = 1.04 * math.cos(ang), 1.04 * math.sin(ang)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mx, my, -0.14))
        mag = bpy.context.active_object
        mag.name = f"BLDC_Magnet_{m_idx}"
        mag.scale = (0.11, 0.34, 1.04)
        mag.rotation_euler.z = ang
        mag.data.materials.append(mat_mag_n if (m_idx % 2 == 0) else mat_mag_s)
        mag.parent = rotor_pivot

    # Vented upper rotor bell crown cap with cooling spokes
    bpy.ops.mesh.primitive_cylinder_add(radius=1.23, depth=0.16, vertices=48, location=(0.0, 0.0, 0.64))
    crown_rim = bpy.context.active_object
    crown_rim.name = "BLDC_RotorCrownRim"
    crown_rim.data.materials.append(mat_bell)
    crown_rim.parent = rotor_pivot

    for sp_idx in range(6):
        ang = (2.0 * math.pi / 6) * sp_idx
        sx, sy = 0.68 * math.cos(ang), 0.68 * math.sin(ang)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, 0.69))
        spoke = bpy.context.active_object
        spoke.name = f"BLDC_CoolingSpoke_{sp_idx}"
        spoke.scale = (0.85, 0.14, 0.10)
        spoke.rotation_euler.z = ang
        spoke.data.materials.append(mats["alu"])
        spoke.parent = rotor_pivot

    # Central stainless motor shaft + CNC prop hub + 2 short swept drone rotor blades
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=2.10, vertices=24, location=(0.0, 0.0, 0.25))
    shaft = bpy.context.active_object
    shaft.name = "BLDC_MotorShaft"
    shaft.data.materials.append(mats["chrome"])
    shaft.parent = rotor_pivot

    bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=0.28, vertices=24, location=(0.0, 0.0, 0.86))
    prop_hub = bpy.context.active_object
    prop_hub.name = "BLDC_PropHub"
    prop_hub.data.materials.append(mats["brass"])
    prop_hub.parent = rotor_pivot

    # Conical M5 prop spinner locknut
    bpy.ops.mesh.primitive_cone_add(radius1=0.22, radius2=0.05, depth=0.28, vertices=20, location=(0.0, 0.0, 1.14))
    spinner_nut = bpy.context.active_object
    spinner_nut.name = "BLDC_SpinnerNut"
    spinner_nut.data.materials.append(mats["chrome"])
    spinner_nut.parent = rotor_pivot

    # Twin compact carbon-fiber drone blade stubs (stay inside 1080px horizontal safe width)
    for b_side in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(b_side * 0.72, 0.0, 0.90))
        blade = bpy.context.active_object
        blade.name = f"BLDC_PropBlade_{b_side}"
        blade.scale = (1.15, 0.22, 0.035)
        blade.rotation_euler.x = math.radians(b_side * 14.0)
        blade.data.materials.append(mat_carbon)
        blade.parent = rotor_pivot

    # ── 5. 3D CALLOUT BADGES (Appear smoothly right after cutaway reveal) ──
    unhide_f = cover_end + 2
    create_callout_badge(
        "Magnets",
        "OUTER MAGNET ROTOR",
        (0.62, -1.10, 0.35),
        (0.95, -0.25, 0.15),
        (0.0, 0.85, 1.0),
        unhide_frame=unhide_f,
    )
    create_callout_badge(
        "Coils",
        "COPPER STATOR COILS",
        (-0.62, -1.10, 0.18),
        (-0.55, -0.45, -0.15),
        (1.0, 0.50, 0.12),
        unhide_frame=unhide_f,
    )
    create_callout_badge(
        "ESCFlux",
        "ESC PHASE FLUX",
        (-0.62, -1.10, -0.42),
        (-0.65, -0.60, -0.45),
        (1.0, 0.80, 0.18),
        unhide_frame=unhide_f,
    )
    create_callout_badge(
        "NoBrush",
        "ZERO BRUSHES",
        (0.62, -1.10, -0.55),
        (0.42, -0.82, -0.35),
        (0.15, 0.95, 0.55),
        unhide_frame=unhide_f,
    )

    # ── 6. ACCELERATING BLDC ROTATION KEYFRAMES ──
    rotor_pivot.rotation_mode = "XYZ"
    rotor_pivot.rotation_euler.z = 0.0
    rotor_pivot.keyframe_insert(data_path="rotation_euler", frame=1)

    # Smooth ramp-up from hook into high-speed spin (multiple crisp visible turns over 25s)
    mid_f = max(cover_end, int(total_frames * 0.25))
    rotor_pivot.rotation_euler.z = math.pi * 2.5
    rotor_pivot.keyframe_insert(data_path="rotation_euler", frame=mid_f)

    rotor_pivot.rotation_euler.z = math.pi * 28.0
    rotor_pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)
    set_bezier_interpolation(rotor_pivot)
