"""
src/blender_assemblies/transformer.py
======================================
Procedural 3D electrical power transformer cutaway:
  - Removable outer protective shield / transformer case
  - Laminated silicon steel core (E-I geometry)
  - Primary copper winding coil (thick turns, low voltage / input)
  - Secondary copper winding coil (thin multi-turns, high voltage / output)
  - Animated pulsing magnetic flux circulation rings circulating in core
  - Step-up / step-down callout badges
"""

import math
from typing import Dict, Any, List

import bpy
from .cad_helpers import (
    create_coil_winding,
    create_removable_cover,
    create_callout_badge,
    set_bezier_interpolation,
)


def build_transformer(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. LAMINATED SILICON STEEL CORE (Rectangular loop with center limb) ──
    # Left vertical limb (Primary leg)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.75, 0.0, 0.0))
    limb_l = bpy.context.active_object
    limb_l.name = "Core_LeftLimb"
    limb_l.scale = (0.35, 0.70, 2.6)
    limb_l.data.materials.append(mats["laminated"])

    # Right vertical limb (Secondary leg)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.75, 0.0, 0.0))
    limb_r = bpy.context.active_object
    limb_r.name = "Core_RightLimb"
    limb_r.scale = (0.35, 0.70, 2.6)
    limb_r.data.materials.append(mats["laminated"])

    # Top horizontal yoke
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.15))
    yoke_t = bpy.context.active_object
    yoke_t.name = "Core_TopYoke"
    yoke_t.scale = (1.85, 0.70, 0.35)
    yoke_t.data.materials.append(mats["laminated"])

    # Bottom horizontal yoke
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -1.15))
    yoke_b = bpy.context.active_object
    yoke_b.name = "Core_BottomYoke"
    yoke_b.scale = (1.85, 0.70, 0.35)
    yoke_b.data.materials.append(mats["laminated"])

    # Core clamping brackets (Steel bolts & angle irons)
    for bz in [-1.25, 1.25]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.45, bz))
        brk = bpy.context.active_object
        brk.scale = (2.1, 0.12, 0.18)
        brk.data.materials.append(mats["steel"])

    # ── 2. REMOVABLE PROTECTIVE CASING COVER (Starts closed, slides away at Beat 1) ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.65, 0.0))
    front_cover = bpy.context.active_object
    front_cover.name = "Transformer_FrontCover"
    front_cover.scale = (2.2, 0.14, 2.9)
    front_cover.data.materials.append(mats["casing_cover"])

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("Transformer_FrontCover", front_cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 3. PRIMARY & SECONDARY COPPER WINDINGS ──
    # Primary Coil (Left limb, heavy wire, fewer turns)
    create_coil_winding(
        name="PrimaryWinding",
        radius=0.42,
        height=1.5,
        turns=14,
        wire_radius=0.045,
        location=(-0.75, 0.0, 0.0),
        material=mats["copper"],
    )

    # Bobbin former left
    bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=1.55, vertices=24, location=(-0.75, 0.0, 0.0))
    bob_l = bpy.context.active_object
    bob_l.name = "Bobbin_Left"
    bob_l.data.materials.append(mats["casing_inner"])

    # Secondary Coil (Right limb, multi-layer fine wire)
    create_coil_winding(
        name="SecondaryWinding",
        radius=0.42,
        height=1.5,
        turns=24,
        wire_radius=0.028,
        location=(0.75, 0.0, 0.0),
        material=mats["copper_pulse"],
    )

    # Bobbin former right
    bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=1.55, vertices=24, location=(0.75, 0.0, 0.0))
    bob_r = bpy.context.active_object
    bob_r.name = "Bobbin_Right"
    bob_r.data.materials.append(mats["casing_inner"])

    # ── 4. ANIMATED MAGNETIC FLUX CIRCULATION (Pulsing closed loop) ──
    flux_curve = bpy.data.curves.new("MagneticFluxLoop", type="CURVE")
    flux_curve.dimensions = "3D"
    flux_curve.bevel_depth = 0.035
    flux_curve.bevel_resolution = 4
    sp = flux_curve.splines.new("POLY")
    sp.points.add(4)
    # Loop around the core
    pts = [
        (-0.75, 0.0, -1.15, 1.0),
        (0.75, 0.0, -1.15, 1.0),
        (0.75, 0.0, 1.15, 1.0),
        (-0.75, 0.0, 1.15, 1.0),
        (-0.75, 0.0, -1.15, 1.0),
    ]
    for idx, pt in enumerate(pts):
        sp.points[idx].co = pt
    flux_obj = bpy.data.objects.new("MagneticFluxLoop", flux_curve)
    scene.collection.objects.link(flux_obj)
    flux_obj.data.materials.append(mats["inversion_channel"])

    # Keyframe pulsing emission on AC cycle
    for f in range(1, total_frames + 1, 3):
        t = (f - 1) / total_frames
        ac_val = 1.0 + 4.5 * abs(math.sin(t * 12.0 * math.pi))
        bsdf = mats["inversion_channel"].node_tree.nodes.get("Principled BSDF")
        if bsdf and "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = ac_val
            bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=f)

    # ── 5. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_core = create_callout_badge("Core", "LAMINATED CORE", (0.0, -1.15, 0.55), (0.0, 0.0, 1.15), (0.75, 0.85, 0.95), unhide_frame=unhide_f)
    c_prim = create_callout_badge("Prim", "PRIMARY COIL (INPUT)", (-0.65, -1.15, 0.0), (-0.75, 0.0, 0.0), (1.0, 0.50, 0.15), unhide_frame=unhide_f)
    c_sec = create_callout_badge("Sec", "SECONDARY COIL (OUTPUT)", (0.65, -1.15, 0.0), (0.75, 0.0, 0.0), (0.0, 0.85, 1.0), unhide_frame=unhide_f)
    c_flux = create_callout_badge("Flux", "MAGNETIC FLUX LOOP", (0.0, -1.15, -0.65), (0.0, 0.0, -1.15), (0.0, 0.95, 1.0), unhide_frame=unhide_f)
