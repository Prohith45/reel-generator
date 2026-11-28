"""
src/blender_assemblies/__init__.py
===================================
Registry of verified procedural 3D CAD engineering assemblies, procedural data stages, and loaders.
"""

from typing import Dict, Any, List, Optional
import bpy

from .cad_helpers import (
    set_bezier_interpolation,
    create_mat,
    create_materials_suite,
    create_toothed_gear,
    create_cutaway_cylinder,
    create_curved_cover,
    create_coil_winding,
    create_removable_cover,
    create_callout_badge,
)
from .camera_rig import setup_5_shot_camera, setup_data_stage_camera
from .brushless_motor import build_brushless_motor
from .servo_motor import build_servo_motor
from .stepper_motor import build_stepper_motor
from .gearbox import build_gearbox
from .pcb_board import build_pcb_board
from .piston_engine import build_piston_engine
from .hydraulic_cylinder import build_hydraulic_cylinder
from .battery_cell import build_battery_cell
from .transformer import build_transformer
from .semiconductor_mosfet import build_semiconductor_mosfet
from .procedural_data_stage import build_procedural_data_stage
from .custom_model import load_custom_3d_model

ASSEMBLY_BUILDERS = {
    "brushless_motor": build_brushless_motor,
    "servo_motor": build_servo_motor,
    "stepper_motor": build_stepper_motor,
    "gearbox": build_gearbox,
    "pcb_board": build_pcb_board,
    "piston_engine": build_piston_engine,
    "hydraulic_cylinder": build_hydraulic_cylinder,
    "battery_cell": build_battery_cell,
    "transformer": build_transformer,
    "semiconductor_mosfet": build_semiconductor_mosfet,
    "procedural_data_stage": build_procedural_data_stage,
}


def build_assembly(
    assembly_type: str,
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
    custom_model_path: Optional[str] = None,
    callouts: Optional[List[Dict[str, Any]]] = None,
    topic: str = "",
) -> None:
    """Dispatch to the requested assembly builder, procedural data stage, or custom model loader."""
    if custom_model_path:
        load_custom_3d_model(
            filepath=custom_model_path,
            scene=scene,
            mats=mats,
            callouts=callouts or [],
            beats=beats,
            total_frames=total_frames,
        )
        return

    # Normalize key (strip _3d if present)
    clean_type = assembly_type.replace("_3d", "").replace("_board", "")
    builder = ASSEMBLY_BUILDERS.get(clean_type)

    if not builder:
        # Fallback mappings
        if "procedural" in clean_type or "data" in clean_type or "stage" in clean_type:
            builder = build_procedural_data_stage
        elif "brushless" in clean_type or "bldc" in clean_type:
            builder = build_brushless_motor
        elif "servo" in clean_type or "motor" in clean_type:
            builder = build_servo_motor
        elif "stepper" in clean_type:
            builder = build_stepper_motor
        elif "gear" in clean_type:
            builder = build_gearbox
        elif "pcb" in clean_type or "circuit" in clean_type:
            builder = build_pcb_board
        elif "engine" in clean_type or "piston" in clean_type:
            builder = build_piston_engine
        elif "hydraul" in clean_type or "cylinder" in clean_type:
            builder = build_hydraulic_cylinder
        elif "batter" in clean_type or "cell" in clean_type:
            builder = build_battery_cell
        elif "transform" in clean_type:
            builder = build_transformer
        elif "mosfet" in clean_type or "transistor" in clean_type or "semi" in clean_type:
            builder = build_semiconductor_mosfet
        else:
            builder = build_procedural_data_stage

    if builder == build_procedural_data_stage:
        build_procedural_data_stage(scene=scene, mats=mats, beats=beats, total_frames=total_frames, topic=topic)
    else:
        builder(scene=scene, mats=mats, beats=beats, total_frames=total_frames)
