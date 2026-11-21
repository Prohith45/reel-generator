"""
src/blender_assemblies/semiconductor_mosfet.py
===============================================
Procedural 3D semiconductor solid-state MOSFET cutaway:
  - Removable epoxy packaging encapsulation cover
  - P-type silicon crystal substrate die
  - Two heavily doped N+ wells (Source and Drain) with metallic electrode pads
  - Thin Silicon Dioxide (SiO2) insulating gate dielectric layer
  - Metal/polysilicon gate electrode
  - Glowing conductive inversion channel forming dynamically when V_GS triggers
  - Flowing electron carrier spheres migrating across channel from Source to Drain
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


def build_semiconductor_mosfet(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> None:
    # ── 1. P-TYPE SILICON CRYSTAL SUBSTRATE BLOCK ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.45))
    substrate = bpy.context.active_object
    substrate.name = "P_SiliconSubstrate"
    substrate.scale = (2.2, 1.4, 1.5)
    substrate.data.materials.append(mats["silicon"])

    # ── 2. N+ DOPED SOURCE & DRAIN WELLS ──
    # Source Well (Left)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.65, 0.0, 0.15))
    source_well = bpy.context.active_object
    source_well.name = "NPlus_SourceWell"
    source_well.scale = (0.55, 1.2, 0.35)
    source_well.data.materials.append(mats["copper_pulse"])

    # Source Metal Electrode Contact Pad
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.65, 0.0, 0.40))
    s_contact = bpy.context.active_object
    s_contact.name = "SourceContactPad"
    s_contact.scale = (0.45, 1.0, 0.15)
    s_contact.data.materials.append(mats["alu"])

    # Drain Well (Right)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.65, 0.0, 0.15))
    drain_well = bpy.context.active_object
    drain_well.name = "NPlus_DrainWell"
    drain_well.scale = (0.55, 1.2, 0.35)
    drain_well.data.materials.append(mats["copper_pulse"])

    # Drain Metal Electrode Contact Pad
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.65, 0.0, 0.40))
    d_contact = bpy.context.active_object
    d_contact.name = "DrainContactPad"
    d_contact.scale = (0.45, 1.0, 0.15)
    d_contact.data.materials.append(mats["alu"])

    # ── 3. SIO2 GATE DIELECTRIC INSULATING LAYER ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.34))
    dielectric = bpy.context.active_object
    dielectric.name = "SiO2_GateDielectric"
    dielectric.scale = (0.65, 1.2, 0.04)
    dielectric.data.materials.append(mats["dielectric"])

    # Metal Gate Electrode
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.45))
    gate_metal = bpy.context.active_object
    gate_metal.name = "GateElectrode"
    gate_metal.scale = (0.65, 1.2, 0.18)
    gate_metal.data.materials.append(mats["gold"])

    # ── 4. GLOWING CONDUCTIVE INVERSION CHANNEL ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.28))
    channel = bpy.context.active_object
    channel.name = "InversionChannel"
    channel.scale = (0.65, 1.15, 0.05)
    channel.data.materials.append(mats["inversion_channel"])

    # ── 5. REMOVABLE EPOXY ENCAPSULATION COVER (Starts closed, slides away at Beat 1) ──
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.75, 0.0))
    front_cover = bpy.context.active_object
    front_cover.name = "MOSFET_FrontCover"
    front_cover.scale = (2.3, 0.12, 2.4)
    front_cover.data.materials.append(mats["ic_black"])

    cover_start = max(5, int(total_frames * 0.15))
    cover_end = max(cover_start + 6, int(total_frames * 0.22))
    create_removable_cover("MOSFET_FrontCover", front_cover, cover_start, cover_end, slide_delta=(0.0, -2.2, -0.5))

    # ── 6. ANIMATED FLOWING ELECTRON CARRIER SPHERES ──
    electrons = []
    num_e = 8
    for i in range(num_e):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(0.0, 0.0, 0.28))
        e_obj = bpy.context.active_object
        e_obj.name = f"Electron_{i}"
        e_obj.data.materials.append(mats["inversion_channel"])
        electrons.append(e_obj)

    # Keyframe carrier drift (Source -> Drain) when channel is active
    for f in range(1, total_frames + 1, 3):
        t = (f - 1) / total_frames
        # Channel activates during beats > cover_end
        is_on = f >= cover_end
        c_strength = 6.0 if is_on else 0.2
        bsdf = mats["inversion_channel"].node_tree.nodes.get("Principled BSDF")
        if bsdf and "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = c_strength
            bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=f)

        for i, e in enumerate(electrons):
            e.hide_render = not is_on
            e.hide_viewport = not is_on
            e.keyframe_insert(data_path="hide_render", frame=f)
            e.keyframe_insert(data_path="hide_viewport", frame=f)

            phase = i / num_e
            prog = (t * 8.0 + phase) % 1.0  # Drift from -0.65 to +0.65
            ex = -0.65 + prog * 1.30
            ey = -0.4 + (i % 3) * 0.4
            e.location = (ex, ey, 0.28)
            e.keyframe_insert(data_path="location", frame=f)

    # ── 7. 3D CALLOUT BADGES ──
    unhide_f = cover_end
    c_gate = create_callout_badge("Gate", "GATE DIELECTRIC (SiO2)", (0.0, -1.15, 0.55), (0.0, 0.0, 0.45), (1.0, 0.80, 0.20), unhide_frame=unhide_f)
    c_wells = create_callout_badge("Wells", "SOURCE & DRAIN WELLS", (-0.65, -1.15, 0.20), (-0.65, 0.0, 0.35), (1.0, 0.50, 0.15), unhide_frame=unhide_f)
    c_chan = create_callout_badge("Chan", "INVERSION CHANNEL", (0.0, -1.15, -0.20), (0.0, 0.0, 0.28), (0.0, 0.95, 1.0), unhide_frame=unhide_f)
    c_flow = create_callout_badge("Flow", "ELECTRON CARRIER DRIFT", (0.65, -1.15, 0.20), (0.45, 0.0, 0.28), (0.0, 1.0, 0.60), unhide_frame=unhide_f)
