"""
src/blender_assemblies/custom_model.py
======================================
Local 3D CAD Model Loader (.glb, .gltf, .obj, .stl) for Blender 5.3+:
  - Imports external CAD files
  - Calculates combined world-space bounding box
  - Centers assembly at (0, 0, 0.1)
  - Uniformly scales assembly to fit 9:16 safe vertical bounds (max dimension = 3.0 units)
  - Auto-assigns studio PBR materials to untextured geometry (e.g. raw STL files)
  - Places 3D callout badges around model perimeter
"""

import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import bpy
from mathutils import Vector
from .cad_helpers import (
    create_callout_badge,
    set_bezier_interpolation,
)


def load_custom_3d_model(
    filepath: str,
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    callouts: List[Dict[str, Any]],
    beats: List[Dict[str, Any]],
    total_frames: int,
) -> Optional[bpy.types.Object]:
    """
    Import and auto-frame a custom 3D model from assets/3d_models/.
    """
    p = Path(filepath).resolve()
    if not p.exists():
        print(f"[Blender3D] Error: 3D model file not found: {p}")
        return None

    ext = p.suffix.lower()
    imported_objs_before = set(bpy.data.objects)

    print(f"[Blender3D] Importing {ext.upper()} model: {p.name}")

    if ext in [".glb", ".gltf"]:
        bpy.ops.import_scene.gltf(filepath=str(p))
    elif ext == ".obj":
        # Blender 4.0+ uses wm.obj_import; fallback to import_scene.obj
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=str(p))
        elif hasattr(bpy.ops.import_scene, "obj"):
            bpy.ops.import_scene.obj(filepath=str(p))
        else:
            print("[Blender3D] Error: No OBJ importer found in Blender.")
            return None
    elif ext == ".stl":
        # Blender 4.0+ uses wm.stl_import; fallback to import_mesh.stl
        if hasattr(bpy.ops.wm, "stl_import"):
            bpy.ops.wm.stl_import(filepath=str(p))
        elif hasattr(bpy.ops.import_mesh, "stl"):
            bpy.ops.import_mesh.stl(filepath=str(p))
        else:
            print("[Blender3D] Error: No STL importer found in Blender.")
            return None
    else:
        print(f"[Blender3D] Error: Unsupported 3D format '{ext}'. Use .glb, .gltf, .obj, or .stl")
        return None

    new_objs = [obj for obj in bpy.data.objects if obj not in imported_objs_before and obj.type == "MESH"]
    if not new_objs:
        print(f"[Blender3D] Warning: No mesh objects found in imported file: {p.name}")
        return None

    # Calculate combined bounding box
    min_co = Vector((float("inf"), float("inf"), float("inf")))
    max_co = Vector((float("-inf"), float("-inf"), float("-inf")))

    for obj in new_objs:
        # Assign default brushed anodized material if object has no material
        if not obj.data.materials or len(obj.data.materials) == 0:
            obj.data.materials.append(mats["alu"])
        for corner in obj.bound_box:
            world_corner = obj.matrix_world @ Vector(corner)
            for axis in range(3):
                min_co[axis] = min(min_co[axis], world_corner[axis])
                max_co[axis] = max(max_co[axis], world_corner[axis])

    center = (min_co + max_co) / 2.0
    dims = max_co - min_co
    max_dim = max(dims.x, dims.y, dims.z, 0.001)

    # Create root pivot empty
    pivot = bpy.data.objects.new("ModelPivot", None)
    pivot.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(pivot)
    pivot.location = (0.0, 0.0, 0.1)

    target_scale = 3.0 / max_dim

    for obj in new_objs:
        # Center mesh relative to model bounds
        obj.location -= center
        obj.parent = pivot

    pivot.scale = (target_scale, target_scale, target_scale)

    # Slow turntable hero rotation
    pivot.rotation_mode = "XYZ"
    pivot.rotation_euler.z = 0.0
    pivot.keyframe_insert(data_path="rotation_euler", frame=1)
    pivot.rotation_euler.z = math.radians(120.0)
    pivot.keyframe_insert(data_path="rotation_euler", frame=total_frames)
    set_bezier_interpolation(pivot)

    # Spawn 3D callout badges if provided
    badge_colors = [(1.0, 0.48, 0.0), (0.0, 0.85, 1.0), (1.0, 0.75, 0.20), (0.0, 0.90, 0.45)]
    default_locs = [
        (-0.70, -1.15, 0.50),
        (0.70, -1.15, 0.40),
        (-0.65, -1.15, -0.50),
        (0.65, -1.15, -0.65),
    ]

    for idx, c in enumerate(callouts[:4]):
        c_text = c.get("text", f"FEATURE {idx+1}").upper()
        loc = default_locs[idx % len(default_locs)]
        tgt = (loc[0] * 0.4, 0.0, loc[2] * 0.4)
        col = badge_colors[idx % len(badge_colors)]
        create_callout_badge(f"Custom_{idx}", c_text, loc, tgt, col, unhide_frame=1)

    print(f"[Blender3D] Custom model successfully loaded & framed (scale={target_scale:.3f})")
    return pivot
