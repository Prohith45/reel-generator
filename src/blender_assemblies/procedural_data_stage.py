"""
src/blender_assemblies/procedural_data_stage.py
===============================================
Procedural 3D Cinematic Data-Flow & System Architecture Stage for Blender 5.3+ (bpy).
Creates a high-end cinematic node graph in true 3D space:
  - Dark glossy 3D glass floor (Roughness: 0.1, Metallic: 0.8) with procedural hex-grid emission.
  - Thick 3D glass/acrylic actor blocks (Z-height: 0.2) with beveled edges and glowing internal cores.
  - Floating 3D neon text curves engraved above each block.
  - 3D glowing particle spheres and curved Bezier conduits (Emission: 20.0) traveling between nodes,
    synchronized to spoken sentence timings.
  - High-contrast 3-point studio lighting with vibrant cyan and magenta rim lights.
"""

import sys
import math
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import bpy
import bmesh
from .cad_helpers import set_bezier_interpolation, create_mat

logger = logging.getLogger("procedural_data_stage")
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def hex_to_rgb(hex_str: str) -> Tuple[float, float, float, float]:
    """Convert hex color '#RRGGBB' to normalized linear RGB tuple with alpha 1.0."""
    hex_str = hex_str.lstrip("#")
    if len(hex_str) != 6:
        return (0.2, 0.75, 1.0, 1.0)
    r = int(hex_str[0:2], 16) / 255.0
    g = int(hex_str[2:4], 16) / 255.0
    b = int(hex_str[4:6], 16) / 255.0
    # Convert sRGB to Blender linear approximate
    r_lin = r ** 2.2
    g_lin = g ** 2.2
    b_lin = b ** 2.2
    return (r_lin, g_lin, b_lin, 1.0)


def load_blueprint_for_topic(topic: str) -> Dict[str, Any]:
    """Match topic against trace_blueprints.json or synthesize a structured 4-node topology."""
    bp_path = PROJECT_ROOT / "assets" / "datasets" / "trace_blueprints.json"
    if bp_path.exists():
        try:
            data = json.loads(bp_path.read_text(encoding="utf-8"))
            blueprints = data.get("blueprints", {})
            topic_lower = topic.lower()

            best_key = None
            best_score = 0
            for bp_key, bp_data in blueprints.items():
                score = 0
                for word in bp_key.split("_"):
                    if len(word) >= 3 and word in topic_lower:
                        score += 10
                for actor in bp_data.get("actors", []):
                    name_words = actor.get("name", "").lower().split()
                    for nw in name_words:
                        if len(nw) >= 4 and nw in topic_lower:
                            score += 5
                if score > best_score:
                    best_score = score
                    best_key = bp_key

            if best_key and best_score >= 10:
                logger.info(f"[DataStage] Matched verified blueprint '{best_key}' (score={best_score})")
                return blueprints[best_key]
        except Exception as e:
            logger.warning(f"[DataStage] Error loading trace_blueprints.json: {e}")

    # Fallback generic 4-node topology for arbitrary abstract topics
    return {
        "title": topic,
        "domain": "cs_systems",
        "actors": [
            {"id": "input", "name": "Input Ingestion", "role": "Data Stream Source", "color": "#F59E0B"},
            {"id": "process", "name": "Compute Engine", "role": "State Transformation", "color": "#38BDF8"},
            {"id": "memory", "name": "Context Memory", "role": "Dynamic Buffer & Cache", "color": "#8B5CF6"},
            {"id": "output", "name": "Output Synthesis", "role": "Verified Result Stream", "color": "#10B981"},
        ],
        "traces": [
            {"step": 1, "from_actor": "input", "to_actor": "process", "packet": "Data Ingest Stream"},
            {"step": 2, "from_actor": "process", "to_actor": "memory", "packet": "State Cache Store"},
            {"step": 3, "from_actor": "memory", "to_actor": "process", "packet": "Contextual Retrieval"},
            {"step": 4, "from_actor": "process", "to_actor": "output", "packet": "Synthesized Response"},
        ]
    }


def create_hex_grid_floor(scene: bpy.types.Scene) -> bpy.types.Object:
    """
    Construct a dark, glossy 3D glass floor (Roughness: 0.1, Metallic: 0.8)
    with a subtle Voronoi hex-grid emission texture.
    """
    mesh = bpy.data.meshes.new("FloorMesh")
    floor_obj = bpy.data.objects.new("GlassFloor", mesh)
    scene.collection.objects.link(floor_obj)

    bm = bmesh.new()
    # Large 14m x 18m floor slab centered at (0, 0, -0.05)
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh)
    bm.free()

    floor_obj.scale = (14.0, 18.0, 0.08)
    floor_obj.location = (0.0, 0.0, -0.04)

    # Procedural Shader for Glass Floor with Voronoi Hex Grid
    mat = bpy.data.materials.new("StageGlossyHexFloor")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    output_node = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.020, 0.035, 1.0)  # Deep obsidian dark slate
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = 0.80
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = 0.10
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.52

    # Voronoi distance-to-edge for subtle hexagonal/grid lines
    tex_coord = tree.nodes.new("ShaderNodeTexCoord")
    mapping = tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.5, 1.5, 1.5)

    voronoi = tree.nodes.new("ShaderNodeTexVoronoi")
    voronoi.feature = "DISTANCE_TO_EDGE"
    if "Scale" in voronoi.inputs:
        voronoi.inputs["Scale"].default_value = 3.5
    if "Randomness" in voronoi.inputs:
        voronoi.inputs["Randomness"].default_value = 0.0  # Crisp orthogonal hex-grid cells

    color_ramp = tree.nodes.new("ShaderNodeValToRGB")
    color_ramp.color_ramp.elements[0].position = 0.025
    color_ramp.color_ramp.elements[0].color = (0.0, 0.85, 1.0, 1.0)  # Bright cyan line
    color_ramp.color_ramp.elements[1].position = 0.060
    color_ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)   # Dark floor interior

    # Connect nodes
    tree.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    tree.links.new(mapping.outputs["Vector"], voronoi.inputs["Vector"])
    tree.links.new(voronoi.outputs["Distance"], color_ramp.inputs["Fac"])

    if "Emission Color" in bsdf.inputs:
        tree.links.new(color_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    elif "Emission" in bsdf.inputs:
        tree.links.new(color_ramp.outputs["Color"], bsdf.inputs["Emission"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.8

    tree.links.new(bsdf.outputs["BSDF"], output_node.inputs["Surface"])
    floor_obj.data.materials.append(mat)
    return floor_obj


def engrave_floating_3d_neon_text(
    name: str,
    text: str,
    loc: Tuple[float, float, float],
    color_rgba: Tuple[float, float, float, float],
    size: float = 0.11,
    extrude: float = 0.015,
    emission_strength: float = 12.0,
    scene: Optional[bpy.types.Scene] = None,
) -> bpy.types.Object:
    """
    Engrave/construct floating 3D neon text curves above actor blocks.
    Headless-safe 3D font curve creation (avoids operator context dependency of bpy.ops.text.run).
    """
    if scene is None:
        scene = bpy.context.scene

    t_curve = bpy.data.curves.new(name=f"Text_{name}", type="FONT")
    t_curve.body = text
    t_curve.size = size
    t_curve.extrude = extrude
    t_curve.bevel_depth = 0.003
    t_curve.align_x = "CENTER"
    t_curve.align_y = "CENTER"

    t_obj = bpy.data.objects.new(f"3DTextObj_{name}", t_curve)
    scene.collection.objects.link(t_obj)
    t_obj.location = loc
    # Tilted 65 degrees toward portrait camera for optimal viewing angle
    t_obj.rotation_euler = (math.radians(65.0), 0.0, 0.0)

    # Neon Emissive Material
    mat = bpy.data.materials.new(f"NeonTextMat_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color_rgba
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = color_rgba
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = color_rgba
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = 0.2

    t_obj.data.materials.append(mat)
    return t_obj


def build_3d_glass_block(
    scene: bpy.types.Scene,
    actor_id: str,
    name: str,
    role: str,
    color_hex: str,
    loc: Tuple[float, float, float],
    width: float = 1.50,
    depth: float = 1.05,
    height: float = 0.20,
) -> Dict[str, Any]:
    """
    Create a thick 3D glass/acrylic block (Z-height: 0.2) with beveled edges,
    an inner glowing core pedestal, and floating 3D neon text.
    """
    color_rgba = hex_to_rgb(color_hex)
    x, y, z = loc

    # 1. Main Glass / Acrylic Block
    mesh = bpy.data.meshes.new(f"BlockMesh_{actor_id}")
    block_obj = bpy.data.objects.new(f"GlassBlock_{actor_id}", mesh)
    scene.collection.objects.link(block_obj)

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh)
    bm.free()

    block_obj.scale = (width, depth, height)
    block_obj.location = (x, y, z + height / 2.0)

    # Bevel modifier for Apple-style rounded specular highlights
    bev = block_obj.modifiers.new("EdgeBevel", "BEVEL")
    bev.width = 0.025
    bev.segments = 3

    # Transparent acrylic / glass material
    glass_mat = bpy.data.materials.new(f"AcrylicMat_{actor_id}")
    glass_mat.use_nodes = True
    tree = glass_mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.88, 0.94, 1.0, 0.45)
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = 0.05
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = 0.0
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.88
        if "IOR" in bsdf.inputs:
            bsdf.inputs["IOR"].default_value = 1.49
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = 0.50

    block_obj.data.materials.append(glass_mat)

    # 2. Glowing Inner Core (Illuminates the acrylic from within)
    core_mesh = bpy.data.meshes.new(f"CoreMesh_{actor_id}")
    core_obj = bpy.data.objects.new(f"InnerCore_{actor_id}", core_mesh)
    scene.collection.objects.link(core_obj)

    bm_c = bmesh.new()
    bmesh.ops.create_cube(bm_c, size=1.0)
    bm_c.to_mesh(core_mesh)
    bm_c.free()

    core_obj.scale = (width * 0.85, depth * 0.82, height * 0.35)
    core_obj.location = (x, y, z + height * 0.28)

    core_mat = bpy.data.materials.new(f"CoreMat_{actor_id}")
    core_mat.use_nodes = True
    bsdf_c = core_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf_c:
        bsdf_c.inputs["Base Color"].default_value = color_rgba
        if "Emission Color" in bsdf_c.inputs:
            bsdf_c.inputs["Emission Color"].default_value = color_rgba
        elif "Emission" in bsdf_c.inputs:
            bsdf_c.inputs["Emission"].default_value = color_rgba
        if "Emission Strength" in bsdf_c.inputs:
            bsdf_c.inputs["Emission Strength"].default_value = 3.0

    core_obj.data.materials.append(core_mat)

    # 3. Pedestal Accent Baseplate (grounding ring at floor level)
    base_mesh = bpy.data.meshes.new(f"BaseMesh_{actor_id}")
    base_obj = bpy.data.objects.new(f"Pedestal_{actor_id}", base_mesh)
    scene.collection.objects.link(base_obj)

    bm_b = bmesh.new()
    bmesh.ops.create_cube(bm_b, size=1.0)
    bm_b.to_mesh(base_mesh)
    bm_b.free()

    base_obj.scale = (width + 0.12, depth + 0.12, 0.015)
    base_obj.location = (x, y, z + 0.008)
    base_mat = create_mat(f"BaseMat_{actor_id}", (0.05, 0.08, 0.12, 1.0), metallic=0.7, roughness=0.25, emission=color_rgba, emission_strength=1.5)
    base_obj.data.materials.append(base_mat)

    # 4. Floating 3D Neon Title Text
    title_obj = engrave_floating_3d_neon_text(
        name=f"Title_{actor_id}",
        text=name.upper(),
        loc=(x, y, z + height + 0.20),
        color_rgba=color_rgba,
        size=0.11,
        extrude=0.018,
        emission_strength=14.0,
        scene=scene,
    )

    # 5. Floating 3D Subtitle / Role Text
    sub_obj = engrave_floating_3d_neon_text(
        name=f"Sub_{actor_id}",
        text=role,
        loc=(x, y, z + height + 0.06),
        color_rgba=(0.95, 0.98, 1.0, 1.0),
        size=0.065,
        extrude=0.008,
        emission_strength=5.0,
        scene=scene,
    )

    return {
        "id": actor_id,
        "name": name,
        "color_rgba": color_rgba,
        "location": (x, y, z),
        "top_center": (x, y, z + height),
        "block_obj": block_obj,
        "core_obj": core_obj,
        "title_obj": title_obj,
        "sub_obj": sub_obj,
    }


def create_3d_bezier_conduit(
    scene: bpy.types.Scene,
    name: str,
    start_pos: Tuple[float, float, float],
    end_pos: Tuple[float, float, float],
    color_rgba: Tuple[float, float, float, float],
) -> bpy.types.Object:
    """Create a sleek 3D curved neon conduit connecting two nodes."""
    curve = bpy.data.curves.new(name=name, type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 32
    curve.bevel_depth = 0.016
    curve.bevel_resolution = 4

    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(1)  # Total 2 points

    p0 = spline.bezier_points[0]
    p1 = spline.bezier_points[1]

    sx, sy, sz = start_pos
    ex, ey, ez = end_pos

    p0.co = (sx, sy, sz)
    p0.handle_left = (sx, sy - 0.4, sz)
    p0.handle_right = (sx, sy + 0.8, sz + 0.35)

    p1.co = (ex, ey, ez)
    p1.handle_left = (ex, ey - 0.8, ez + 0.35)
    p1.handle_right = (ex, ey + 0.4, ez)

    curve_obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(curve_obj)

    # Translucent glowing glass conduit
    mat = bpy.data.materials.new(f"ConduitMat_{name}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.2, 0.4, 0.7, 0.8)
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.70
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = 0.20
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = color_rgba
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = color_rgba
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 3.5

    curve_obj.data.materials.append(mat)
    return curve_obj


def animate_data_packet_pulse(
    scene: bpy.types.Scene,
    name: str,
    start_pos: Tuple[float, float, float],
    end_pos: Tuple[float, float, float],
    start_frame: int,
    end_frame: int,
    color_rgba: Tuple[float, float, float, float],
    target_core_obj: Optional[bpy.types.Object] = None,
) -> bpy.types.Object:
    """
    Create a 3D glowing particle sphere (Emission Strength 20.0) that physically
    travels along a 3D arc from Node A to Node B, synchronized to sentence timings.
    """
    mesh = bpy.data.meshes.new(f"PacketMesh_{name}")
    packet_obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(packet_obj)

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.085)
    for poly in bm.faces:
        poly.smooth = True
    bm.to_mesh(mesh)
    bm.free()

    # Ultra-bright neon emission material
    mat = bpy.data.materials.new(f"PacketMat_{name}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color_rgba
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = color_rgba
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = color_rgba
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 20.0

    packet_obj.data.materials.append(mat)

    # Keyframe scale & travel
    sx, sy, sz = start_pos
    ex, ey, ez = end_pos

    # Hidden before start_frame
    packet_obj.location = (sx, sy, sz)
    packet_obj.scale = (0.001, 0.001, 0.001)
    packet_obj.keyframe_insert("location", frame=1)
    packet_obj.keyframe_insert("scale", frame=1)

    if start_frame > 1:
        packet_obj.keyframe_insert("scale", frame=start_frame - 1)

    # Appear at start_frame
    packet_obj.scale = (1.0, 1.0, 1.0)
    packet_obj.keyframe_insert("scale", frame=start_frame)

    # Compute 12 smooth intermediate trajectory points along 3D cubic Bezier arc
    steps = 12
    arc_height = 0.45
    for s in range(steps + 1):
        t = s / float(steps)
        f = int(round(start_frame + t * (end_frame - start_frame)))

        # Arc curve: rise in Z at midpoint
        cx = (1 - t) * sx + t * ex
        cy = (1 - t) * sy + t * ey
        # Parabolic height elevation
        cz = (1 - t) * sz + t * ez + 4.0 * arc_height * t * (1.0 - t)

        packet_obj.location = (cx, cy, cz)
        packet_obj.keyframe_insert("location", frame=f)

    # Disappear on impact at end_frame
    packet_obj.scale = (1.3, 1.3, 1.3)
    packet_obj.keyframe_insert("scale", frame=end_frame)
    packet_obj.scale = (0.001, 0.001, 0.001)
    packet_obj.keyframe_insert("scale", frame=end_frame + 2)

    # Impact Flash on Target Node Core
    if target_core_obj:
        target_core_mat = target_core_obj.data.materials[0] if target_core_obj.data.materials else None
        if target_core_mat and target_core_mat.node_tree:
            bsdf_t = target_core_mat.node_tree.nodes.get("Principled BSDF")
            if bsdf_t and "Emission Strength" in bsdf_t.inputs:
                sock = bsdf_t.inputs["Emission Strength"]
                sock.default_value = 3.0
                sock.keyframe_insert(data_path="default_value", frame=max(1, end_frame - 2))
                sock.default_value = 18.0  # Bright flash upon packet arrival
                sock.keyframe_insert(data_path="default_value", frame=end_frame)
                sock.default_value = 5.0
                sock.keyframe_insert(data_path="default_value", frame=min(end_frame + 15, end_frame + 20))

    set_bezier_interpolation(packet_obj)
    return packet_obj


def setup_data_stage_studio_lighting(scene: bpy.types.Scene) -> None:
    """
    Set up 3-point high-contrast lighting with vibrant cyan and magenta rim lights
    to give glass blocks and traveling data packets photorealistic specular pop.
    """
    # Remove default scene lights if present
    for obj in list(scene.collection.objects):
        if obj.type == "LIGHT":
            bpy.data.objects.remove(obj, do_unlink=True)

    light_target = bpy.data.objects.new("StageLightTarget", None)
    scene.collection.objects.link(light_target)
    light_target.location = (0.0, 0.0, 0.25)

    # 1. Main High-Intensity Key Light (Warm/Cool Balance)
    key_data = bpy.data.lights.new("KeyLight", type="AREA")
    key_data.energy = 1400.0
    key_data.color = (0.95, 0.98, 1.0)
    key_data.size = 4.5
    key_obj = bpy.data.objects.new("KeyLight", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.location = (3.5, -4.8, 3.8)
    c_key = key_obj.constraints.new("TRACK_TO")
    c_key.target = light_target
    c_key.track_axis = "TRACK_NEGATIVE_Z"
    c_key.up_axis = "UP_Y"

    # 2. Cyan Rim / Accent Light (#00F0FF) for Crisp Specular Highlights
    rim_cyan_data = bpy.data.lights.new("RimCyan", type="AREA")
    rim_cyan_data.energy = 1800.0
    rim_cyan_data.color = (0.0, 0.94, 1.0)
    rim_cyan_data.size = 3.8
    rim_cyan_obj = bpy.data.objects.new("RimCyan", rim_cyan_data)
    scene.collection.objects.link(rim_cyan_obj)
    rim_cyan_obj.location = (-4.8, 3.2, 2.2)
    c_rc = rim_cyan_obj.constraints.new("TRACK_TO")
    c_rc.target = light_target
    c_rc.track_axis = "TRACK_NEGATIVE_Z"
    c_rc.up_axis = "UP_Y"

    # 3. Magenta Rim / Edge Light (#FF007F) for High-Contrast Contrast & Depth
    rim_mag_data = bpy.data.lights.new("RimMagenta", type="AREA")
    rim_mag_data.energy = 1400.0
    rim_mag_data.color = (1.0, 0.05, 0.55)
    rim_mag_data.size = 3.6
    rim_mag_obj = bpy.data.objects.new("RimMagenta", rim_mag_data)
    scene.collection.objects.link(rim_mag_obj)
    rim_mag_obj.location = (4.8, 2.8, 2.0)
    c_rm = rim_mag_obj.constraints.new("TRACK_TO")
    c_rm.target = light_target
    c_rm.track_axis = "TRACK_NEGATIVE_Z"
    c_rm.up_axis = "UP_Y"


def build_procedural_data_stage(
    scene: bpy.types.Scene,
    mats: Dict[str, bpy.types.Material],
    beats: List[Dict[str, Any]],
    total_frames: int,
    topic: str = "",
) -> None:
    """
    Main builder for the Procedural 3D Data-Flow Stage.
    Dispatched when topic is abstract, software, AI, or networking.
    """
    logger.info(f"[DataStage] Constructing procedural 3D data stage for: '{topic}' ({total_frames} frames)")

    # 1. Dark glossy floor with hex-grid emission
    create_hex_grid_floor(scene)

    # 2. 3-Point studio lighting (Cyan / Magenta rims)
    setup_data_stage_studio_lighting(scene)

    # 3. Load or synthesize structured 3D node topology
    blueprint = load_blueprint_for_topic(topic)
    actors = blueprint.get("actors", [])
    if not actors:
        actors = [
            {"id": "node_0", "name": "Input Buffer", "role": "Stream Ingestion", "color": "#F59E0B"},
            {"id": "node_1", "name": "Core Engine", "role": "Matrix Multiplier", "color": "#38BDF8"},
            {"id": "node_2", "name": "Context Layer", "role": "Attention Routing", "color": "#8B5CF6"},
            {"id": "node_3", "name": "Output Stream", "role": "Projection Result", "color": "#10B981"},
        ]

    # Node 3D Layout Coordinates (Staggered S-curve for 9:16 vertical view)
    node_coords = [
        (-1.10, -2.00, 0.0),  # Node 0 (Front Left)
        ( 1.05, -0.70, 0.0),  # Node 1 (Mid Right)
        (-1.00,  0.80, 0.0),  # Node 2 (Upper Left)
        ( 1.10,  2.20, 0.0),  # Node 3 (Far Right)
    ]

    built_nodes = {}
    node_locations = []

    for idx, actor in enumerate(actors[:4]):
        loc = node_coords[idx] if idx < len(node_coords) else (0.0, idx * 1.2 - 1.5, 0.0)
        node_info = build_3d_glass_block(
            scene=scene,
            actor_id=actor.get("id", f"node_{idx}"),
            name=actor.get("name", f"Node {idx + 1}"),
            role=actor.get("role", "Component"),
            color_hex=actor.get("color", "#38BDF8"),
            loc=loc,
            width=1.50,
            depth=1.05,
            height=0.20,
        )
        built_nodes[actor.get("id", f"node_{idx}")] = node_info
        node_locations.append(node_info["location"])

    # 4. Connect nodes with 3D curved Bezier conduits
    node_keys = list(built_nodes.keys())
    for i in range(len(node_keys) - 1):
        k_from = node_keys[i]
        k_to = node_keys[i + 1]
        n_from = built_nodes[k_from]
        n_to = built_nodes[k_to]

        create_3d_bezier_conduit(
            scene=scene,
            name=f"Conduit_{i}_{i+1}",
            start_pos=(n_from["location"][0] + 0.55, n_from["location"][1], 0.12),
            end_pos=(n_to["location"][0] - 0.55, n_to["location"][1], 0.12),
            color_rgba=n_to["color_rgba"],
        )

    # 5. Synchronized Data Packet Flow
    # Map sentence beats onto data flow traces
    num_beats = len(beats)
    for b_idx, beat in enumerate(beats):
        st_frame = beat.get("start_frame", 1)
        end_frame = beat.get("end_frame", total_frames)

        # Distribute flow along connected nodes
        step_idx = b_idx % max(1, len(node_keys) - 1)
        k_from = node_keys[step_idx]
        k_to = node_keys[(step_idx + 1) % len(node_keys)]

        n_from = built_nodes[k_from]
        n_to = built_nodes[k_to]

        animate_data_packet_pulse(
            scene=scene,
            name=f"DataPacket_Beat_{b_idx}",
            start_pos=(n_from["location"][0] + 0.55, n_from["location"][1], 0.15),
            end_pos=(n_to["location"][0] - 0.55, n_to["location"][1], 0.15),
            start_frame=st_frame,
            end_frame=end_frame,
            color_rgba=n_to["color_rgba"],
            target_core_obj=n_to.get("core_obj"),
        )

    logger.info(f"[DataStage] Built {len(built_nodes)} 3D glass blocks with {num_beats} data packet flow beats.")
