"""
src/blender_assemblies/hydraulic_cylinder.py
============================================
Procedural 3D industrial hydraulic / pneumatic actuator cutaway:
  - Removable steel barrel cover
  - Heavy cutaway cylinder tube with fluid ports A and B
  - Sliding mirror-chrome piston rod
  - Piston head with high-pressure dynamic seals
  - Dual dynamic fluid volume chambers shifting emissive color
    (low pressure cyan 1.2 vs high pressure orange/red 5.5) on extension/retraction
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
)


def build_hydraulic_cylinder(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. CUTAWAY CYLINDER BARREL ──
    barrel = create_cutaway_cylinder(
        name="HydraulicBarrel",
        radius=0.90,
        depth=3.0,
        cut_angle_deg=100.0,
        location=(0.0, 0.0, 0.0),
        wall_thickness=0.15,
        material=mats["alu"],
        cut_face_material=mats["cut_face"],
    )

    # Base cap and rod gland cap
    bpy.ops.mesh.primitive_cylinder_add(radius=1.05, depth=0.25, vertices=32, location=(0.0, 0.0, -1.55))
    base_cap = bpy.context.active_object
    base_cap.name = "HydraulicBaseCap"
    base_cap.data.materials.append(mats["alu"])

    bpy.ops.mesh.primitive_cylinder_add(radius=1.05, depth=0.25, vertices=32, location=(0.0, 0.0, 1.55))
    rod_gland = bpy.context.active_object
    rod_gland.name = "HydraulicRodGland"
    rod_gland.data.materials.append(mats["alu"])

    # Fluid ports (Port A bottom, Port B top)
    for p_name, pz in [("PortA_Extension", -1.25), ("PortB_Retraction", 1.25)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.45, vertices=16, location=(0.0, 0.95, pz))
        port = bpy.context.active_object
        port.rotation_euler.x = math.radians(90.0)
        port.name = p_name
        port.data.materials.append(mats["steel"])

    # ── 2. REMOVABLE CYLINDER SLEEVE COVER (Curved flush shell -> slides out at 22%) ──
    front_cover = create_curved_cover(
        name="Hydraulic_FrontCover",
        radius=0.90,
        depth=3.0,
        cut_angle_deg=100.0,
        location=(0.0, 0.0, 0.0),
        wall_thickness=0.15,
        material=mats["casing_cover"],
        cut_face_material=mats["cut_face"],
    )

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("Hydraulic_FrontCover", front_cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. RECIPROCATING PISTON & CHROME ROD ──
    piston_pivot = bpy.data.objects.new("PistonRodPivot", None)
    piston_pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(piston_pivot)
    piston_pivot.location = (0.0, 0.0, 0.0)

    # Piston Head (Internal seal)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.74, depth=0.40, vertices=32, location=(0.0, 0.0, 0.0))
    piston_head = bpy.context.active_object
    piston_head.name = "PistonHead"
    piston_head.data.materials.append(mats["steel"])
    piston_head.parent = piston_pivot

    # Chrome Piston Rod extending out the top
    bpy.ops.mesh.primitive_cylinder_add(radius=0.32, depth=3.2, vertices=28, location=(0.0, 0.0, 1.6))
    rod = bpy.context.active_object
    rod.name = "ChromePistonRod"
    rod.data.materials.append(mats["chrome"])
    rod.parent = piston_pivot

    # Rod Clevis Eyelet at top tip
    bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=0.25, vertices=24, location=(0.0, 0.0, 3.3))
    eyelet = bpy.context.active_object
    eyelet.rotation_euler.y = math.radians(90.0)
    eyelet.name = "RodClevis"
    eyelet.data.materials.append(mats["steel"])
    eyelet.parent = piston_pivot

    # ── 4. DUAL DYNAMIC FLUID CHAMBERS (Cap End vs Rod End) ──
    # Cap-End Fluid Chamber (Expands when extending)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.72, depth=1.0, vertices=28, location=(0.0, 0.0, -0.75))
    fluid_cap = bpy.context.active_object
    fluid_cap.name = "Fluid_CapEnd"
    fluid_cap.data.materials.append(mats["fluid_orange"])

    # Rod-End Fluid Chamber
    bpy.ops.mesh.primitive_cylinder_add(radius=0.72, depth=1.0, vertices=28, location=(0.0, 0.0, 0.75))
    fluid_rod = bpy.context.active_object
    fluid_rod.name = "Fluid_RodEnd"
    fluid_rod.data.materials.append(mats["fluid_cyan"])

    # ── 5. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_barr = create_callout_badge("Barrel", "CYLINDER BARREL", (-0.68, -1.05, -0.30), (-0.85, 0.0, -0.30), (0.75, 0.85, 0.95), unhide_frame=unhide_f)
    c_rod = create_callout_badge("Rod", "CHROME PISTON ROD", (0.68, -1.05, 0.45), (0.32, 0.0, 0.70), (0.0, 0.85, 1.0), unhide_frame=unhide_f)
    c_head = create_callout_badge("Head", "PISTON HEAD", (-0.68, -1.05, 0.15), (-0.40, 0.0, 0.0), (1.0, 0.75, 0.20), unhide_frame=unhide_f)
    c_pres = create_callout_badge("Pres", "HYDRAULIC PRESSURE", (0.68, -1.05, -0.55), (0.20, 0.0, -0.60), (1.0, 0.35, 0.0), unhide_frame=unhide_f)

    # ── 6. EXTEND / RETRACT STROKE KEYFRAMING ──
    stroke_length = 0.85
    piston_pivot.location.z = -stroke_length
    piston_pivot.keyframe_insert(data_path="location", frame=1)

    cycles = max(2, len(beats))
    for i in range(cycles):
        f_mid = int((i + 0.5) * (total_frames / cycles))
        f_end = int((i + 1.0) * (total_frames / cycles))

        # Full extend
        piston_pivot.location.z = stroke_length
        piston_pivot.keyframe_insert(data_path="location", frame=f_mid)

        # Full retract
        piston_pivot.location.z = -stroke_length
        piston_pivot.keyframe_insert(data_path="location", frame=f_end)

    set_bezier_interpolation(piston_pivot)
