"""
src/blender_assemblies/piston_engine.py
========================================
Procedural 3D internal combustion engine cylinder cutaway:
  - Removable cylinder wall cover
  - Reciprocating aluminum piston with compression rings
  - Articulated connecting rod on wrist pin
  - Rotating forged steel crankshaft with counterweight
  - Overhead poppet valves (intake / exhaust)
  - Synchronized spark ignition flash on power stroke beats
  - Callout badges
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
    apply_smooth_shading,
)


def build_piston_engine(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. CUTAWAY CYLINDER BLOCK (Front -Y opening with crimson cut faces) ──
    block = create_cutaway_cylinder(
        name="EngineCylinderBlock",
        radius=0.95,
        depth=2.8,
        cut_angle_deg=100.0,
        location=(0.0, 0.0, 0.20),
        wall_thickness=0.18,
        material=mats["alu"],
        cut_face_material=mats["cut_face"],
    )

    # Cylinder head at top
    bpy.ops.mesh.primitive_cylinder_add(radius=1.1, depth=0.35, vertices=32, location=(0.0, 0.0, 1.70))
    cyl_head = bpy.context.active_object
    cyl_head.name = "CylinderHead"
    cyl_head.data.materials.append(mats["alu"])
    apply_smooth_shading(cyl_head)

    # Overhead poppet valves
    for vx, vz_rot in [(-0.35, 12.0), (0.35, -12.0)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.08, vertices=20, location=(vx, 0.0, 1.48))
        v_head = bpy.context.active_object
        v_head.name = "ValveHead"
        v_head.data.materials.append(mats["steel"])
        apply_smooth_shading(v_head)

        bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.65, vertices=12, location=(vx, 0.0, 1.75))
        v_stem = bpy.context.active_object
        v_stem.name = "ValveStem"
        v_stem.data.materials.append(mats["steel"])
        apply_smooth_shading(v_stem)

    # Spark Plug center top
    bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.55, vertices=16, location=(0.0, 0.0, 1.75))
    spark_plug = bpy.context.active_object
    spark_plug.name = "SparkPlug"
    spark_plug.data.materials.append(mats["steel"])
    apply_smooth_shading(spark_plug)

    # Emissive Spark Ignition Sphere inside chamber
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0.0, 0.0, 1.35))
    spark_sphere = bpy.context.active_object
    spark_sphere.name = "SparkIgnitionFlash"
    spark_sphere.data.materials.append(mats["spark"])
    apply_smooth_shading(spark_sphere)

    # Emissive Combustion Flash Volume/Disc right under spark plug (#FF6A00 / #FFB300)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.70, depth=0.22, vertices=32, location=(0.0, 0.0, 1.35))
    flash_disc = bpy.context.active_object
    flash_disc.name = "CombustionFlashDisc"
    apply_smooth_shading(flash_disc)

    flash_mat = bpy.data.materials.new(name="CombustionFlashMat")
    flash_mat.use_nodes = True
    b_flash = flash_mat.node_tree.nodes.get("Principled BSDF")
    if b_flash:
        # Base Color #FF6A00 (1.0, 0.416, 0.0, 1.0), Emission Color #FFB300 (1.0, 0.702, 0.0, 1.0)
        flash_base = (1.0, 0.416, 0.0, 1.0)
        flash_emit = (1.0, 0.702, 0.0, 1.0)
        b_flash.inputs["Base Color"].default_value = flash_base
        if "Emission Color" in b_flash.inputs:
            b_flash.inputs["Emission Color"].default_value = flash_emit
        elif "Emission" in b_flash.inputs:
            b_flash.inputs["Emission"].default_value = flash_emit
        if "Emission Strength" in b_flash.inputs:
            b_flash.inputs["Emission Strength"].default_value = 0.0
    flash_disc.data.materials.append(flash_mat)

    # ── 2. REMOVABLE CYLINDER FRONT COVER (Flush curved shell -> slides out at 22%) ──
    front_cover = create_curved_cover(
        name="Engine_FrontCover",
        radius=0.95,
        depth=2.8,
        cut_angle_deg=100.0,
        location=(0.0, 0.0, 0.20),
        wall_thickness=0.18,
        material=mats["casing_cover"],
        cut_face_material=mats["cut_face"],
    )

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("Engine_FrontCover", front_cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. CRANKSHAFT PIVOT AT BOTTOM ──
    crank_pivot = bpy.data.objects.new("CrankshaftPivot", None)
    crank_pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(crank_pivot)
    crank_pivot.location = (0.0, 0.0, -1.0)

    # Crankshaft main journal
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=1.4, vertices=20, location=(0.0, 0.0, 0.0))
    crank_journal = bpy.context.active_object
    crank_journal.rotation_euler.x = math.radians(90.0)
    crank_journal.name = "CrankshaftMain"
    crank_journal.data.materials.append(mats["steel"])
    apply_smooth_shading(crank_journal)
    crank_journal.parent = crank_pivot

    # Counterweight
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.32))
    counterweight = bpy.context.active_object
    counterweight.scale = (0.55, 0.22, 0.35)
    counterweight.name = "CrankCounterweight"
    counterweight.data.materials.append(mats["steel"])
    counterweight.parent = crank_pivot

    # Crank pin (offset by throw r=0.45)
    crank_throw = 0.45
    bpy.ops.mesh.primitive_cylinder_add(radius=0.10, depth=0.45, vertices=16, location=(0.0, 0.0, crank_throw))
    crank_pin = bpy.context.active_object
    crank_pin.rotation_euler.x = math.radians(90.0)
    crank_pin.name = "CrankPin"
    crank_pin.data.materials.append(mats["steel"])
    apply_smooth_shading(crank_pin)
    crank_pin.parent = crank_pivot

    # ── 4. RECIPROCATING PISTON (Z-axis motion) ──
    piston_obj = bpy.data.objects.new("PistonAssembly", None)
    piston_obj.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(piston_obj)
    piston_obj.location = (0.0, 0.0, 0.65)

    # Piston crown cylinder
    bpy.ops.mesh.primitive_cylinder_add(radius=0.74, depth=0.75, vertices=32, location=(0.0, 0.0, 0.0))
    piston_body = bpy.context.active_object
    piston_body.name = "PistonCrown"
    piston_body.data.materials.append(mats["chrome"])
    apply_smooth_shading(piston_body)
    piston_body.parent = piston_obj

    # Piston rings (dark steel grooves)
    for ring_z in [0.20, 0.10, 0.0]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.75, depth=0.03, vertices=32, location=(0.0, 0.0, ring_z))
        ring = bpy.context.active_object
        ring.name = "PistonRing"
        ring.data.materials.append(mats["steel"])
        apply_smooth_shading(ring)
        ring.parent = piston_obj

    # ── 5. CONNECTING ROD ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=1.2, vertices=16, location=(0.0, 0.0, 0.05))
    con_rod = bpy.context.active_object
    con_rod.name = "ConnectingRod"
    con_rod.data.materials.append(mats["steel"])
    apply_smooth_shading(con_rod)

    # ── 6. 3D CALLOUT BADGES (Clamped strictly within X: [-0.65, +0.65]) ──
    unhide_f = cover_end
    c_comb = create_callout_badge("Chamber", "CYLINDER HEAD", (0.55, -0.95, 0.50), (0.25, 0.0, 1.15), (1.0, 0.45, 0.10), unhide_frame=unhide_f)
    c_pist = create_callout_badge("Piston", "PISTON CROWN", (-0.55, -0.95, 0.15), (-0.35, 0.0, 0.15), (0.0, 0.85, 1.0), unhide_frame=unhide_f)
    c_rod = create_callout_badge("Rod", "CONNECTING ROD", (0.55, -0.95, -0.25), (0.05, 0.0, -0.35), (1.0, 0.75, 0.20), unhide_frame=unhide_f)
    c_crank = create_callout_badge("Crank", "CRANKSHAFT", (-0.55, -0.95, -0.65), (0.0, 0.0, -0.85), (0.0, 0.90, 0.45), unhide_frame=unhide_f)

    # ── 7. KINEMATIC CYCLE & SPARK FLASH KEYFRAMING ──
    crank_pivot.rotation_mode = "XYZ"
    rod_length = 1.2
    rpm_cycles = 12.0  # complete 4-stroke cycles

    # Identify power stroke beats ("ignites", "explosion", "spark", "combust")
    power_beats = []
    for b in beats:
        s_lower = b.get("sentence", "").lower()
        if any(w in s_lower for w in ["ignit", "explos", "power stroke", "combust", "spark"]):
            power_beats.append(b)
    if not power_beats and beats:
        power_beats = [beats[len(beats) // 2]]

    for f in range(1, total_frames + 1, 2):
        t = (f - 1) / total_frames
        theta = t * rpm_cycles * 2.0 * math.pi

        # Rotate crankshaft
        crank_pivot.rotation_euler.y = theta
        crank_pivot.keyframe_insert(data_path="rotation_euler", frame=f)

        # Kinematic piston displacement: z = -1.0 + r*cos(theta) + sqrt(l^2 - (r*sin(theta))^2)
        pz = -1.0 + crank_throw * math.cos(theta) + math.sqrt(rod_length**2 - (crank_throw * math.sin(theta))**2)
        piston_obj.location.z = pz
        piston_obj.keyframe_insert(data_path="location", frame=f)

        # Connecting rod position and tilt
        pin_x = crank_throw * math.sin(theta)
        pin_z = -1.0 + crank_throw * math.cos(theta)
        con_rod.location.x = pin_x / 2.0
        con_rod.location.z = (pin_z + pz) / 2.0
        con_rod.rotation_euler.y = math.asin(-pin_x / rod_length)
        con_rod.keyframe_insert(data_path="location", frame=f)
        con_rod.keyframe_insert(data_path="rotation_euler", frame=f)

        # Spark and combustion chamber flash keyframing
        cycle_phase = (theta % (4.0 * math.pi))
        
        # Check if current frame is within a power stroke beat
        in_power_beat = False
        beat_spark_factor = 0.0
        for pb in power_beats:
            b_st = pb.get("start_frame", 1)
            b_en = pb.get("end_frame", total_frames)
            if b_st <= f <= b_en:
                in_power_beat = True
                mid_b = (b_st + b_en) / 2.0
                half_b = max(6.0, (b_en - b_st) / 3.0)
                dist = abs(f - mid_b)
                if dist <= half_b:
                    beat_spark_factor = math.cos((dist / half_b) * (math.pi / 2.0))
                break

        # Kinematic flash ignition: at Top Dead Center of power stroke (cycle_phase < 0.85)
        is_tdc_ignition = cycle_phase < 0.85
        
        flash_strength = 0.0
        flash_scale = 0.001
        
        if in_power_beat:
            if is_tdc_ignition:
                # Spike 0.0 -> 18.0 -> 0.0 during kinematic power stroke
                phase_progress = cycle_phase / 0.85
                flash_strength = 18.0 * (math.sin(phase_progress * math.pi) ** 0.8)
                flash_scale = max(0.001, math.sin(phase_progress * math.pi) ** 0.6)
            elif beat_spark_factor > 0:
                # Ensure ignition flash is prominently visible during the power beat
                flash_strength = 18.0 * (beat_spark_factor ** 1.2)
                flash_scale = max(0.001, beat_spark_factor ** 0.8)
        elif is_tdc_ignition:
            # Faint background pulse during other cycles
            flash_strength = 1.5 * math.sin((cycle_phase / 0.85) * math.pi)
            flash_scale = max(0.001, 0.4 * math.sin((cycle_phase / 0.85) * math.pi))

        # Keyframe combustion flash disc
        if b_flash and "Emission Strength" in b_flash.inputs:
            b_flash.inputs["Emission Strength"].default_value = flash_strength
            b_flash.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=f)
        flash_disc.scale = (flash_scale, flash_scale, flash_scale)
        flash_disc.keyframe_insert(data_path="scale", frame=f)

        # Synchronize spark sphere electrode
        bsdf_spark = mats["spark"].node_tree.nodes.get("Principled BSDF")
        if bsdf_spark and "Emission Strength" in bsdf_spark.inputs:
            spark_val = 18.0 if (in_power_beat and (is_tdc_ignition or beat_spark_factor > 0.5)) else (6.0 if is_tdc_ignition else 0.1)
            bsdf_spark.inputs["Emission Strength"].default_value = spark_val
            bsdf_spark.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=f)

    set_bezier_interpolation(crank_pivot)
    set_bezier_interpolation(piston_obj)
    set_bezier_interpolation(con_rod)
    set_bezier_interpolation(flash_disc)
