"""
src/blender_assemblies/battery_cell.py
======================================
Procedural 3D cylindrical lithium-ion battery cell cutaway (21700/18650 format):
  - Removable nickel-plated steel can cover
  - Multi-layer spiral jellyroll cutaway showing:
      * Cathode (lithium metal oxide, dark blue/violet)
      * Porous ceramic separator
      * Anode (graphite carbon, matte charcoal)
  - Central copper safety mandrel / core pin
  - Top positive terminal button with PTC pressure relief vent
  - Animated glowing lithium-ion spheres migrating across layers during charge beats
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


def build_battery_cell(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. CUTAWAY OUTER NICKEL STEEL CAN ──
    can = create_cutaway_cylinder(
        name="BatterySteelCan",
        radius=1.05,
        depth=3.2,
        cut_angle_deg=100.0,
        location=(0.0, 0.0, 0.0),
        wall_thickness=0.08,
        material=mats["steel"],
        cut_face_material=mats["cut_face"],
    )

    # Bottom negative terminal plate
    bpy.ops.mesh.primitive_cylinder_add(radius=1.05, depth=0.10, vertices=32, location=(0.0, 0.0, -1.60))
    neg_terminal = bpy.context.active_object
    neg_terminal.name = "NegativeTerminal"
    neg_terminal.data.materials.append(mats["steel"])

    # Top positive terminal cap with crimp insulator ring
    bpy.ops.mesh.primitive_cylinder_add(radius=1.05, depth=0.12, vertices=32, location=(0.0, 0.0, 1.60))
    crimp_ring = bpy.context.active_object
    crimp_ring.name = "InsulatorCrimpRing"
    crimp_ring.data.materials.append(mats["alu"])

    bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.15, vertices=24, location=(0.0, 0.0, 1.72))
    pos_button = bpy.context.active_object
    pos_button.name = "PositiveTerminalButton"
    pos_button.data.materials.append(mats["steel"])

    # ── 2. REMOVABLE CAN COVER (Curved flush shell -> slides out at 22%) ──
    front_cover = create_curved_cover(
        name="Battery_FrontCover",
        radius=1.05,
        depth=3.2,
        cut_angle_deg=100.0,
        location=(0.0, 0.0, 0.0),
        wall_thickness=0.08,
        material=mats["casing_cover"],
        cut_face_material=mats["cut_face"],
    )

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("Battery_FrontCover", front_cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. CENTRAL SAFETY MANDREL PIN ──
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=3.0, vertices=20, location=(0.0, 0.0, 0.0))
    mandrel = bpy.context.active_object
    mandrel.name = "CenterMandrel"
    mandrel.data.materials.append(mats["copper"])

    # ── 4. CONCENTRIC SPIRAL JELLYROLL CUTAWAY LAYERS ──
    # Concentric cylindrical shells representing the wound layers
    layers = [
        ("Layer_Anode_Inner", 0.35, mats["casing_inner"]),
        ("Layer_Separator_Inner", 0.48, mats["dielectric"]),
        ("Layer_Cathode_Mid", 0.62, mats["wire_brown"]),
        ("Layer_Separator_Mid", 0.75, mats["dielectric"]),
        ("Layer_Anode_Outer", 0.88, mats["casing_inner"]),
    ]
    for l_name, r, l_mat in layers:
        create_cutaway_cylinder(
            name=l_name,
            radius=r,
            depth=2.9,
            cut_angle_deg=100.0,
            location=(0.0, 0.0, 0.0),
            wall_thickness=0.06,
            material=l_mat,
        )

    # ── 5. ANIMATED GLOWING LITHIUM-ION SPHERES (Migrating across layers) ──
    ion_spheres = []
    num_ions = 8
    for i in range(num_ions):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0.0, 0.0, 0.0))
        ion = bpy.context.active_object
        ion.name = f"LiIon_{i}"
        ion.data.materials.append(mats["li_ion"])
        ion_spheres.append(ion)

    # Keyframe ion radial migration (anode <-> cathode)
    for f in range(1, total_frames + 1, 4):
        t = (f - 1) / total_frames
        wave = math.sin(t * 8.0 * math.pi)  # oscillation back and forth
        for i, ion in enumerate(ion_spheres):
            phase = (i / num_ions) * 2.0 * math.pi
            r_ion = 0.45 + 0.35 * (0.5 + 0.5 * math.sin(t * 6.0 * math.pi + phase))
            ang = 0.2 + (i / num_ions) * (math.pi * 1.3)
            ix = r_ion * math.cos(ang)
            iy = r_ion * math.sin(ang)
            iz = -1.0 + (i / num_ions) * 2.0
            ion.location = (ix, iy, iz)
            ion.keyframe_insert(data_path="location", frame=f)

    # ── 6. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_can = create_callout_badge("Can", "STEEL CASING CAN", (-0.68, -1.05, -0.65), (-0.95, 0.0, -0.65), (0.75, 0.85, 0.95), unhide_frame=unhide_f)
    c_jelly = create_callout_badge("Jelly", "WOUND JELLYROLL", (0.68, -1.05, 0.45), (0.45, 0.0, 0.50), (1.0, 0.75, 0.20), unhide_frame=unhide_f)
    c_sep = create_callout_badge("Sep", "POROUS SEPARATOR", (-0.68, -1.05, 0.15), (-0.48, 0.0, 0.20), (0.0, 0.85, 1.0), unhide_frame=unhide_f)
    c_mig = create_callout_badge("Ion", "LI-ION MIGRATION", (0.68, -1.05, -0.25), (0.25, 0.0, -0.30), (0.0, 1.0, 0.55), unhide_frame=unhide_f)
