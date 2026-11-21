"""
src/blender_assemblies/servo_motor.py
======================================
High-precision 3D cutaway servo motor assembly (SG90/MG996R architecture) with:
  - Removable front cover plate (starts closed, slides away to reveal cutaway)
  - Hollow dark anodized housing with interior cavity
  - 3-wire ribbon cable (GND, VCC, PWM)
  - Bottom control PCB with SMD driver IC and glowing PWM trace
  - High-speed DC core motor
  - 4-stage compound bmesh toothed gear train on visible steel axle pins
  - Rotary potentiometer feedback sensor with wiper
  - Sweeping external servo horn with mounting screw and pushrod holes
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


def build_servo_motor(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. HOLLOW HOUSING ──
    # Back wall
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 1.74, 0.0))
    bw = bpy.context.active_object
    bw.name = "Casing_BackWall"
    bw.scale = (2.2, 0.12, 3.0)
    bw.data.materials.append(mats["alu"])

    # Left wall
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-1.04, 0.65, 0.0))
    lw = bpy.context.active_object
    lw.name = "Casing_LeftWall"
    lw.scale = (0.12, 2.3, 3.0)
    lw.data.materials.append(mats["alu"])

    # Right wall
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.04, 0.65, 0.0))
    rw = bpy.context.active_object
    rw.name = "Casing_RightWall"
    rw.scale = (0.12, 2.3, 3.0)
    rw.data.materials.append(mats["alu"])

    # Bottom floor
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.65, -1.5))
    bot = bpy.context.active_object
    bot.name = "Casing_BottomFloor"
    bot.scale = (2.2, 2.3, 0.12)
    bot.data.materials.append(mats["alu"])

    # Top cap with collar for output shaft
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.95, 1.35))
    top_c = bpy.context.active_object
    top_c.name = "Casing_TopCap"
    top_c.scale = (2.2, 1.7, 0.12)
    top_c.data.materials.append(mats["alu"])

    # Bearing tower collar
    bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.35, vertices=28, location=(0.25, 0.75, 1.52))
    tower = bpy.context.active_object
    tower.name = "Casing_BearingTower"
    tower.data.materials.append(mats["alu"])

    # Side Mounting Flanges
    for side_x in [-1.35, 1.35]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(side_x, 0.65, 0.7))
        fl = bpy.context.active_object
        fl.name = f"MountFlange_{side_x}"
        fl.scale = (0.5, 2.3, 0.18)
        fl.data.materials.append(mats["alu"])

        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.25, vertices=16, location=(side_x, 0.65, 0.7))
        hole = bpy.context.active_object
        hole.name = f"MountHole_{side_x}"
        hole.data.materials.append(mats["casing_inner"])

    # ── 2. REMOVABLE FRONT COVER (Intact exterior product -> slides away at Beat 1) ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.45, 0.0))
    front_cover = bpy.context.active_object
    front_cover.name = "Servo_FrontCover"
    front_cover.scale = (2.2, 0.12, 3.0)
    front_cover.data.materials.append(mats["casing_cover"])

    # Keyframe cover slide & fade
    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("Servo_FrontCover", front_cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. 3-WIRE RIBBON CABLE ──
    wire_colors = [
        ("WireGND", mats["wire_brown"], -0.35),
        ("WireVCC", mats["wire_red"], 0.0),
        ("WirePWM", mats["wire_orange"], 0.35),
    ]
    for w_name, w_mat, x_pos in wire_colors:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=2.0, location=(x_pos, -1.8, -1.35))
        wire = bpy.context.active_object
        wire.rotation_euler.x = math.radians(90.0)
        wire.name = w_name
        wire.data.materials.append(w_mat)

    # ── 4. CONTROL PCB & DRIVER IC ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.5, -1.35))
    pcb = bpy.context.active_object
    pcb.name = "ServoPCB"
    pcb.scale = (1.8, 2.1, 0.08)
    pcb.data.materials.append(mats["pcb"])

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.35, -1.25))
    ic = bpy.context.active_object
    ic.name = "ServoDriverIC"
    ic.scale = (0.7, 0.9, 0.12)
    ic.data.materials.append(mats["ic_black"])

    # Glowing PWM trace
    curve_data = bpy.data.curves.new("PWMTrace", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.035
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new("POLY")
    spline.points.add(2)
    spline.points[0].co = (0.35, -1.5, -1.24, 1.0)
    spline.points[1].co = (0.35, -0.2, -1.24, 1.0)
    spline.points[2].co = (0.1, 0.25, -1.24, 1.0)
    pwm_trace = bpy.data.objects.new("GlowingPWMTrace", curve_data)
    scene.collection.objects.link(pwm_trace)
    pwm_trace.data.materials.append(mats["wire_orange"])

    # ── 5. DC MOTOR & ROTATING PINION (Strict local center) ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.48, depth=1.55, vertices=32, location=(-0.45, -0.25, -0.4))
    dc_motor = bpy.context.active_object
    dc_motor.name = "DCCoreMotor"
    dc_motor.data.materials.append(mats["steel"])

    motor_shaft = bpy.data.objects.new("DCMotorShaft", None)
    motor_shaft.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(motor_shaft)
    motor_shaft.location = (-0.45, -0.25, 0.0)

    bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=1.6, vertices=16, location=(0.0, 0.0, 0.35))
    m_cyl = bpy.context.active_object
    m_cyl.data.materials.append(mats["steel"])
    m_cyl.parent = motor_shaft

    gear_pinion = create_toothed_gear(
        "GearPinion_Stage1",
        teeth=12,
        radius=0.26,
        thickness=0.22,
        location=(0.0, 0.0, 0.55),
        bore_radius=0.085,
        material=mats["brass"],
    )
    gear_pinion.parent = motor_shaft

    # ── 6. VISIBLE VERTICAL STEEL AXLE PINS ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.065, depth=2.4, vertices=16, location=(-0.45, 0.40, 0.25))
    axle_s2 = bpy.context.active_object
    axle_s2.name = "AxlePin_Stage2"
    axle_s2.data.materials.append(mats["steel"])

    bpy.ops.mesh.primitive_cylinder_add(radius=0.065, depth=2.4, vertices=16, location=(0.25, 0.15, 0.25))
    axle_s3 = bpy.context.active_object
    axle_s3.name = "AxlePin_Stage3"
    axle_s3.data.materials.append(mats["steel"])

    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=2.6, vertices=20, location=(0.25, 0.75, 0.45))
    axle_s4 = bpy.context.active_object
    axle_s4.name = "AxlePin_Stage4_Output"
    axle_s4.data.materials.append(mats["steel"])

    # ── 7. COMPOUND GEAR TRAIN ──
    # Stage 2
    gear_stage2 = bpy.data.objects.new("GearStage2_Rot", None)
    gear_stage2.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(gear_stage2)
    gear_stage2.location = (-0.45, 0.40, 0.0)

    gear_stage2_lg = create_toothed_gear("GearStage2_Lg", teeth=28, radius=0.52, thickness=0.18, location=(0.0, 0.0, 0.55), bore_radius=0.075, material=mats["nylon"])
    gear_stage2_lg.parent = gear_stage2

    gear_stage2_sm = create_toothed_gear("GearStage2_Sm", teeth=12, radius=0.24, thickness=0.20, location=(0.0, 0.0, 0.75), bore_radius=0.075, material=mats["nylon"])
    gear_stage2_sm.parent = gear_stage2

    # Stage 3
    gear_stage3 = bpy.data.objects.new("GearStage3_Rot", None)
    gear_stage3.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(gear_stage3)
    gear_stage3.location = (0.25, 0.15, 0.0)

    gear_stage3_lg = create_toothed_gear("GearStage3_Lg", teeth=32, radius=0.55, thickness=0.18, location=(0.0, 0.0, 0.75), bore_radius=0.075, material=mats["nylon"])
    gear_stage3_lg.parent = gear_stage3

    gear_stage3_sm = create_toothed_gear("GearStage3_Sm", teeth=14, radius=0.26, thickness=0.20, location=(0.0, 0.0, 0.95), bore_radius=0.075, material=mats["nylon"])
    gear_stage3_sm.parent = gear_stage3

    # Stage 4: Output Shaft Pivot
    output_shaft = bpy.data.objects.new("OutputSplineShaft", None)
    output_shaft.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(output_shaft)
    output_shaft.location = (0.25, 0.75, 0.0)

    output_gear = create_toothed_gear("OutputSectorGear", teeth=36, radius=0.78, thickness=0.26, location=(0.0, 0.0, 0.95), bore_radius=0.15, material=mats["brass"])
    output_gear.parent = output_shaft

    bpy.ops.mesh.primitive_cylinder_add(radius=0.20, depth=1.0, vertices=24, location=(0.0, 0.0, 1.45))
    spline_s = bpy.context.active_object
    spline_s.name = "SplineDriveShaft"
    spline_s.data.materials.append(mats["steel"])
    spline_s.parent = output_shaft

    # Spline teeth
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        sx = 0.21 * math.cos(rad)
        sy = 0.21 * math.sin(rad)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, sy, 1.72))
        rib = bpy.context.active_object
        rib.scale = (0.02, 0.02, 0.16)
        rib.data.materials.append(mats["steel"])
        rib.parent = output_shaft

    # ── 8. POTENTIOMETER FEEDBACK SENSOR ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.6, vertices=28, location=(0.25, 0.75, -0.4))
    potentiometer = bpy.context.active_object
    potentiometer.name = "PotentiometerHousing"
    potentiometer.data.materials.append(mats["steel"])

    bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=0.08, vertices=28, location=(0.0, 0.0, 0.05))
    pot_wiper = bpy.context.active_object
    pot_wiper.name = "PotentiometerWiper"
    pot_wiper.data.materials.append(mats["inversion_channel"])
    pot_wiper.parent = output_shaft

    # ── 9. EXTERNAL SERVO HORN ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=0.22, vertices=28, location=(0.0, 0.0, 1.85))
    horn_hub = bpy.context.active_object
    horn_hub.name = "ServoHornHub"
    horn_hub.data.materials.append(mats["horn_white"])
    horn_hub.parent = output_shaft

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.85))
    servo_horn = bpy.context.active_object
    servo_horn.name = "ServoHornArm"
    servo_horn.scale = (0.34, 2.4, 0.14)
    servo_horn.data.materials.append(mats["horn_white"])
    servo_horn.parent = output_shaft

    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.06, vertices=16, location=(0.0, 0.0, 1.98))
    screw = bpy.context.active_object
    screw.name = "HornMountingScrew"
    screw.data.materials.append(mats["steel"])
    screw.parent = output_shaft

    for hole_y in [-0.9, -0.55, 0.55, 0.9]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=0.18, vertices=12, location=(0.0, hole_y, 1.85))
        h_cyl = bpy.context.active_object
        h_cyl.name = f"HornHole_{hole_y}"
        h_cyl.data.materials.append(mats["steel"])
        h_cyl.parent = output_shaft

    # ── 10. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_pwm = create_callout_badge("PWM", "PWM SIGNAL", (0.68, -1.05, -0.65), (0.35, -0.40, -1.15), (1.0, 0.48, 0.0), unhide_frame=unhide_f)
    c_mot = create_callout_badge("Motor", "DC MOTOR", (-0.68, -1.05, -0.25), (-0.45, -0.25, -0.30), (0.0, 0.90, 1.0), unhide_frame=unhide_f)
    c_gea = create_callout_badge("Gears", "REDUCTION GEARS", (-0.68, -1.05, 0.45), (-0.45, 0.35, 0.55), (1.0, 0.70, 0.0), unhide_frame=unhide_f)
    c_pot = create_callout_badge("Pot", "POTENTIOMETER", (0.68, -1.05, 0.15), (0.25, 0.60, -0.10), (0.0, 0.90, 0.46), unhide_frame=unhide_f)

    # ── 11. MECHANICAL KEYFRAMING (Synchronized rotation) ──
    output_shaft.rotation_mode = "XYZ"
    motor_shaft.rotation_mode = "XYZ"
    gear_stage2.rotation_mode = "XYZ"
    gear_stage3.rotation_mode = "XYZ"

    target_angles = [0.0, 90.0, 180.0, 45.0, 0.0, 135.0, 90.0]
    current_angle = 0.0
    motor_acc = 0.0

    output_shaft.rotation_euler.z = 0.0
    output_shaft.keyframe_insert(data_path="rotation_euler", frame=1)
    motor_shaft.rotation_euler.z = 0.0
    motor_shaft.keyframe_insert(data_path="rotation_euler", frame=1)
    gear_stage2.rotation_euler.z = 0.0
    gear_stage2.keyframe_insert(data_path="rotation_euler", frame=1)
    gear_stage3.rotation_euler.z = 0.0
    gear_stage3.keyframe_insert(data_path="rotation_euler", frame=1)

    for b_idx, beat in enumerate(beats):
        sf = beat["start_frame"]
        ef = beat["end_frame"]
        target_deg = target_angles[b_idx % len(target_angles)]
        target_rad = math.radians(target_deg)

        move_start = sf + max(2, int((ef - sf) * 0.15))
        move_end = sf + max(8, int((ef - sf) * 0.75))

        # Hold up to move_start
        output_shaft.rotation_euler.z = current_angle
        output_shaft.keyframe_insert(data_path="rotation_euler", frame=move_start)
        motor_shaft.rotation_euler.z = motor_acc
        motor_shaft.keyframe_insert(data_path="rotation_euler", frame=move_start)
        gear_stage2.rotation_euler.z = current_angle * 6.85
        gear_stage2.keyframe_insert(data_path="rotation_euler", frame=move_start)
        gear_stage3.rotation_euler.z = -current_angle * 2.57
        gear_stage3.keyframe_insert(data_path="rotation_euler", frame=move_start)

        delta = target_rad - current_angle
        motor_acc += delta * 70.0

        # Rotate to target
        output_shaft.rotation_euler.z = target_rad
        output_shaft.keyframe_insert(data_path="rotation_euler", frame=move_end)
        motor_shaft.rotation_euler.z = motor_acc
        motor_shaft.keyframe_insert(data_path="rotation_euler", frame=move_end)
        gear_stage2.rotation_euler.z = target_rad * 6.85
        gear_stage2.keyframe_insert(data_path="rotation_euler", frame=move_end)
        gear_stage3.rotation_euler.z = -target_rad * 2.57
        gear_stage3.keyframe_insert(data_path="rotation_euler", frame=move_end)

        # Hold to end of beat
        output_shaft.rotation_euler.z = target_rad
        output_shaft.keyframe_insert(data_path="rotation_euler", frame=ef)
        motor_shaft.rotation_euler.z = motor_acc
        motor_shaft.keyframe_insert(data_path="rotation_euler", frame=ef)
        gear_stage2.rotation_euler.z = target_rad * 6.85
        gear_stage2.keyframe_insert(data_path="rotation_euler", frame=ef)
        gear_stage3.rotation_euler.z = -target_rad * 2.57
        gear_stage3.keyframe_insert(data_path="rotation_euler", frame=ef)

        current_angle = target_rad

    set_bezier_interpolation(output_shaft)
    set_bezier_interpolation(motor_shaft)
    set_bezier_interpolation(gear_stage2)
    set_bezier_interpolation(gear_stage3)
