import sys
import os
import argparse
from pathlib import Path

# Add project root to path
PROJECT_ROOT = str(Path(__file__).resolve().parents[2])
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

import bpy
import bmesh
import math

from src import blender_cinematic_kit as kit

# Configuration & Constants
TOTAL_FRAMES = 1103
FPS = 30
ACT_FRAMES = [(1, 177), (178, 359), (360, 913), (914, 1103)]
PALETTE = {
    "world": "#0D0A14",
    "key": "#38BDF8",
    "rim": "#818CF8",
    "accent": "#F59E0B",
    "danger": "#EF4444"
}

def create_smartphone_assembly():
    """Creates the phone housing, internal battery, separator, dendrites, and volumetric smoke."""
    # 1. Slate Surface (Desk)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.6))
    slate = bpy.context.active_object
    slate.name = "Desk_Slate"
    slate.scale = (4.0, 4.0, 0.4)
    slate_mat = kit.make_pbr_material("SlateMat", base_color="#121218", metallic=0.2, roughness=0.7)
    slate.data.materials.append(slate_mat)

    # 2. Smartphone Outer Housing (Shell)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.15))
    housing = bpy.context.active_object
    housing.name = "Phone_Housing"
    housing.scale = (0.9, 1.8, 0.18)
    housing_mat = kit.make_pbr_material("HousingMat", base_color="#22252A", metallic=0.85, roughness=0.2)
    housing.data.materials.append(housing_mat)

    # 3. Glass Screen / Back
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.05))
    glass = bpy.context.active_object
    glass.name = "Phone_Glass"
    glass.scale = (0.86, 1.76, 0.02)
    glass_mat = kit.make_pbr_material("GlassMat", base_color="#08080C", metallic=0.1, roughness=0.05, alpha=0.3, transmission=0.9, ior=1.5)
    glass.data.materials.append(glass_mat)

    # 4. Battery Pouch (Internal Cell)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.16))
    battery = bpy.context.active_object
    battery.name = "Battery_Pouch"
    battery.scale = (0.7, 1.4, 0.08)
    bat_mat = kit.make_pbr_material("BatteryMat", base_color="#8892B0", metallic=0.7, roughness=0.3)
    battery.data.materials.append(bat_mat)

    # 5. Internal Separator & Electrolyte Core
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.16))
    core = bpy.context.active_object
    core.name = "Battery_Core"
    core.scale = (0.6, 1.3, 0.04)
    core_mat = kit.make_pbr_material("CoreMat", base_color=PALETTE["accent"], metallic=0.1, roughness=0.4, emission_color=PALETTE["accent"], emission_strength=1.0)
    core.data.materials.append(core_mat)

    # 6. Dendrites (Spikes piercing separator)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.12, location=(0.1, 0.2, -0.13))
    dendrite = bpy.context.active_object
    dendrite.name = "Lithium_Dendrite"
    dend_mat = kit.make_pbr_material("DendriteMat", base_color=PALETTE["danger"], metallic=0.9, roughness=0.1, emission_color=PALETTE["danger"], emission_strength=4.0)
    dendrite.data.materials.append(dend_mat)

    # 7. Volumetric Smoke/Fire FX for Act 4 Climax
    vol_fx = kit.make_volumetric_fx(
        name="Thermal_Venting",
        base_hex=PALETTE["danger"],
        location=(0, 0, -0.1),
        scale=(1.2, 1.8, 0.8),
        density=0.0,  # starts invisible
        emission_strength=0.0,
        start_f=ACT_FRAMES[3][0],
        end_f=TOTAL_FRAMES
    )

    return {
        "housing": housing,
        "glass": glass,
        "battery": battery,
        "core": core,
        "dendrite": dendrite,
        "core_mat": core_mat,
        "vol_fx": vol_fx
    }

def animate_scene_elements(elements):
    """Sets keyframes for swelling, X-ray fade, and thermal runaway."""
    housing = elements["housing"]
    glass = elements["glass"]
    battery = elements["battery"]
    core = elements["core"]
    core_mat = elements["core_mat"]
    vol_fx = elements["vol_fx"]

    act1_end = ACT_FRAMES[0][1]
    act2_start, act2_end = ACT_FRAMES[1]
    act3_start, act3_end = ACT_FRAMES[2]
    act4_start, act4_end = ACT_FRAMES[3]

    # Act 2: X-Ray fade of outer housing and glass
    kit.animate_xray_fade(housing, act2_start, act2_end, min_alpha=0.08, hide_at_end=False)
    kit.animate_xray_fade(glass, act2_start, act2_end, min_alpha=0.05, hide_at_end=False)

    # Act 3: Swelling and pulsing core
    # Battery and core expand outwards on Z axis (swelling)
    battery.scale = (0.7, 1.4, 0.08)
    battery.keyframe_insert(data_path="scale", frame=act3_start)
    battery.scale = (0.85, 1.55, 0.22) # heavily swollen
    battery.keyframe_insert(data_path="scale", frame=act3_end)
    kit.set_bezier_interpolation(battery)

    core.scale = (0.6, 1.3, 0.04)
    core.keyframe_insert(data_path="scale", frame=act3_start)
    core.scale = (0.75, 1.45, 0.15)
    core.keyframe_insert(data_path="scale", frame=act3_end)
    kit.set_bezier_interpolation(core)

    # Pulse core emission during Act 3
    kit.animate_pulse_emission(core_mat, act3_start, act3_end, low=2.0, high=12.0, period_frames=12)

    # Act 4: Thermal Runaway & Venting Smoke Explosion
    # Sudden expansion
    battery.scale = (0.85, 1.55, 0.22)
    battery.keyframe_insert(data_path="scale", frame=act4_start)
    battery.scale = (0.9, 1.6, 0.3)
    battery.keyframe_insert(data_path="scale", frame=act4_start + 30)
    kit.set_bezier_interpolation(battery)

    # Animate Volumetric Smoke Density & Emission in Act 4
    # Access principled volume nodes securely
    vol_mat = vol_fx.data.materials[0]
    vol_nodes = vol_mat.node_tree.nodes
    princ_vol = vol_nodes.get("Principled Volume")
    if princ_vol:
        density_input = princ_vol.inputs.get("Density")
        if density_input:
            density_input.default_value = 0.0
            density_input.keyframe_insert(data_path="default_value", frame=act4_start)
            density_input.default_value = 2.5
            density_input.keyframe_insert(data_path="default_value", frame=act4_start + 20)
            density_input.default_value = 4.0
            density_input.keyframe_insert(data_path="default_value", frame=act4_end)

        emission_input = princ_vol.inputs.get("Emission Strength")
        if emission_input:
            emission_input.default_value = 0.0
            emission_input.keyframe_insert(data_path="default_value", frame=act4_start)
            emission_input.default_value = 15.0
            emission_input.keyframe_insert(data_path="default_value", frame=act4_start + 25)
            emission_input.default_value = 8.0
            emission_input.keyframe_insert(data_path="default_value", frame=act4_end)

def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--validate-only', action='store_true')
    parser.add_argument('--validation-dir', default='validation_frames')
    parser.add_argument('--output', default='render.mp4')
    parser.add_argument('--samples', type=int, default=24)
    args, _ = parser.parse_known_args(argv)

    # Reset factory settings safely
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES

    # Setup Cycles OptiX renderer via Cinematic Kit
    kit.setup_cycles_optix(
        scene,
        samples=args.samples,
        width=1080,
        height=1920,
        fps=FPS,
        output_path=args.output,
        validate_only=args.validate_only
    )

    # Apply topic color palette
    pal = kit.apply_topic_palette(
        scene,
        world_hex=PALETTE["world"],
        key_hex=PALETTE["key"],
        rim_hex=PALETTE["rim"],
        accent_hex=PALETTE["accent"],
        danger_hex=PALETTE["danger"]
    )

    # Setup Multi-Camera Rig across 4 acts with accurate focus targets
    focal_targets = [
        (0, 0, -0.15),  # Act 1: Macro phone surface
        (0, 0, -0.16),  # Act 2: Dive-in to battery cell
        (0, 0, -0.16),  # Act 3: Micro core / dendrites
        (0, 0, -0.10)   # Act 4: Climax venting smoking device
    ]
    rig = kit.setup_multi_camera_rig(scene, ACT_FRAMES, focal_targets=focal_targets)

    # Add camera shake during Act 4 climax
    act4_start, act4_end = ACT_FRAMES[3]
    kit.add_camera_shake(rig["cameras"][3], act4_start + 5, min(act4_end - 2, act4_start + 50), intensity=0.06)

    # Build bespoke 3D Scene Assembly
    elements = create_smartphone_assembly()

    # Animate transformations and properties across acts
    animate_scene_elements(elements)

    # Execute validation or full animation render
    if args.validate_only:
        kit.validate_scene_and_render_test_frames(scene, args.validation_dir, ACT_FRAMES)
    else:
        bpy.ops.render.render(animation=True)

if __name__ == "__main__":
    main()
