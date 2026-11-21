"""
src/blender_assemblies/cad_helpers.py
======================================
Shared procedural bmesh CAD helpers, material generators, removable cover animators,
and 3D callout badges for Blender 5.3+ headless engineering animations.
"""

import math
from typing import Dict, Any, List, Optional, Tuple

import bpy
import bmesh
from mathutils import Matrix, Vector


def set_bezier_interpolation(obj):
    """Ensure all fcurves on an object use smooth BEZIER interpolation."""
    if not obj or not obj.animation_data or not obj.animation_data.action:
        return
    action = obj.animation_data.action
    fcurves = []
    if hasattr(action, 'fcurves'):
        fcurves = list(action.fcurves)
    elif hasattr(action, 'layers'):
        for layer in action.layers:
            if hasattr(layer, 'strips'):
                for strip in layer.strips:
                    if hasattr(strip, 'channelbags'):
                        for bag in strip.channelbags:
                            if hasattr(bag, 'fcurves'):
                                fcurves.extend(list(bag.fcurves))
    for fcurve in fcurves:
        for kp in fcurve.keyframe_points:
            kp.interpolation = 'BEZIER'


def apply_smooth_shading(obj):
    """Ensure smooth shading on all polygons of an object's mesh."""
    if obj and hasattr(obj, "data") and obj.data and hasattr(obj.data, "polygons"):
        for poly in obj.data.polygons:
            poly.use_smooth = True


def create_mat(
    name: str,
    base_color: Tuple[float, float, float, float],
    metallic: float = 0.0,
    roughness: float = 0.5,
    emission: Optional[Tuple[float, float, float, float]] = None,
    emission_strength: float = 1.0,
) -> bpy.types.Material:
    """Create a Principled BSDF material compatible with Blender 5.3 and 4.x."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = metallic
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = roughness
        if emission:
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = emission
            elif "Emission" in bsdf.inputs:
                bsdf.inputs["Emission"].default_value = emission
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def create_materials_suite() -> Dict[str, bpy.types.Material]:
    """Generate the standard suite of engineering and PBR materials with high contrast and bright reflections."""
    return {
        # Outer housing: Matte slate-blue / anodized gunmetal (#2B3442)
        "alu": create_mat("AluCasing", (0.169, 0.204, 0.259, 1.0), metallic=0.35, roughness=0.45),
        "casing_cover": create_mat("CasingCover", (0.169, 0.204, 0.259, 1.0), metallic=0.35, roughness=0.45),
        "casing_inner": create_mat("CasingInner", (0.102, 0.125, 0.173, 1.0), metallic=0.45, roughness=0.40),
        # Internal cutaway cross-section walls: Bright crimson/orange machined cut-face highlight (#E84A27)
        "cut_face": create_mat("CutFaceHighlight", (0.910, 0.290, 0.153, 1.0), metallic=0.25, roughness=0.35, emission=(0.910, 0.290, 0.153, 1.0), emission_strength=0.45),
        # Moving pistons / gears / shafts: Bright brushed silver steel (#CFD6DF)
        "steel": create_mat("SteelPolished", (0.812, 0.839, 0.875, 1.0), metallic=0.65, roughness=0.30),
        # Chrome mirror finish for piston crowns & hydraulic rods (#E2E8F0)
        "chrome": create_mat("ChromeMirror", (0.886, 0.910, 0.941, 1.0), metallic=0.72, roughness=0.20),
        # Warm brass for gears & pinions (#E5A93C)
        "brass": create_mat("BrassGear", (0.898, 0.663, 0.235, 1.0), metallic=0.68, roughness=0.28),
        "nylon": create_mat("NylonPolymer", (0.93, 0.94, 0.96, 1.0), metallic=0.04, roughness=0.32),
        # Copper windings & conductors (#D96B27)
        "copper": create_mat("CopperWinding", (0.851, 0.420, 0.153, 1.0), metallic=0.65, roughness=0.30, emission=(1.0, 0.50, 0.15, 1.0), emission_strength=1.5),
        "copper_pulse": create_mat("CopperPulse", (0.851, 0.420, 0.153, 1.0), metallic=0.65, roughness=0.30, emission=(0.0, 0.9, 1.0, 1.0), emission_strength=4.0),
        "laminated": create_mat("LaminatedSteel", (0.35, 0.38, 0.42, 1.0), metallic=0.60, roughness=0.35),
        "pcb": create_mat("PCBSubstrate", (0.04, 0.14, 0.20, 1.0), metallic=0.1, roughness=0.45),
        "gold": create_mat("GoldContact", (0.95, 0.80, 0.22, 1.0), metallic=0.75, roughness=0.22),
        "silicon": create_mat("SiliconDie", (0.24, 0.26, 0.30, 1.0), metallic=0.65, roughness=0.25),
        "dielectric": create_mat("DielectricSiO2", (0.10, 0.65, 0.85, 0.85), metallic=0.1, roughness=0.15, emission=(0.0, 0.7, 0.9, 1.0), emission_strength=1.5),
        "inversion_channel": create_mat("InversionGlow", (0.0, 0.95, 1.0, 1.0), metallic=0.3, roughness=0.2, emission=(0.0, 0.95, 1.0, 1.0), emission_strength=5.0),
        "fluid_cyan": create_mat("HydraulicLowP", (0.0, 0.75, 1.0, 1.0), metallic=0.2, roughness=0.2, emission=(0.0, 0.75, 1.0, 1.0), emission_strength=1.2),
        "fluid_orange": create_mat("HydraulicHighP", (1.0, 0.35, 0.0, 1.0), metallic=0.2, roughness=0.2, emission=(1.0, 0.35, 0.0, 1.0), emission_strength=5.5),
        "li_ion": create_mat("LithiumIonGlow", (0.0, 1.0, 0.55, 1.0), metallic=0.3, roughness=0.15, emission=(0.0, 1.0, 0.55, 1.0), emission_strength=6.0),
        "wire_orange": create_mat("WireOrangePWM", (1.0, 0.48, 0.0, 1.0), metallic=0.3, roughness=0.3, emission=(1.0, 0.48, 0.0, 1.0), emission_strength=4.0),
        "wire_red": create_mat("WireRedVCC", (0.90, 0.15, 0.15, 1.0), roughness=0.5),
        "wire_brown": create_mat("WireBrownGND", (0.35, 0.20, 0.10, 1.0), roughness=0.5),
        "horn_white": create_mat("HornWhite", (0.96, 0.96, 0.98, 1.0), metallic=0.08, roughness=0.22),
        "ic_black": create_mat("ICPackage", (0.08, 0.08, 0.10, 1.0), metallic=0.2, roughness=0.3),
        "spark": create_mat("SparkGlow", (1.0, 0.95, 0.7, 1.0), metallic=0.1, roughness=0.1, emission=(1.0, 0.95, 0.7, 1.0), emission_strength=12.0),
    }


def create_toothed_gear(
    name: str,
    teeth: int,
    radius: float,
    thickness: float,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    bore_radius: float = 0.0,
    material: Optional[bpy.types.Material] = None,
) -> bpy.types.Object:
    """
    Generate an involute-profile toothed spur gear with central bore and edge bevels.
    STRICT LOCAL-ORIGIN RULE: Vertices are generated centered around (0, 0, 0)
    before assigning obj.location so gears spin in place without orbital translation.
    """
    scene = bpy.context.scene
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)

    bm = bmesh.new()
    r_root = radius * 0.86
    r_tip = radius * 1.12
    step = 2.0 * math.pi / teeth
    outer_verts_bot = []
    outer_verts_top = []

    for i in range(teeth):
        a0 = i * step
        a1 = a0 + step * 0.22
        a2 = a0 + step * 0.48
        a3 = a0 + step * 0.70
        pts = [
            (r_root * math.cos(a0), r_root * math.sin(a0)),
            (r_tip * math.cos(a1), r_tip * math.sin(a1)),
            (r_tip * math.cos(a2), r_tip * math.sin(a2)),
            (r_root * math.cos(a3), r_root * math.sin(a3)),
        ]
        for x, y in pts:
            outer_verts_bot.append(bm.verts.new((x, y, -thickness / 2.0)))
            outer_verts_top.append(bm.verts.new((x, y, thickness / 2.0)))

    n_pts = len(outer_verts_bot)
    for j in range(n_pts):
        j_next = (j + 1) % n_pts
        bm.faces.new([outer_verts_bot[j], outer_verts_bot[j_next], outer_verts_top[j_next], outer_verts_top[j]])

    if bore_radius > 0:
        bore_verts_bot = []
        bore_verts_top = []
        for j in range(n_pts):
            ang = j * (2.0 * math.pi / n_pts)
            bore_verts_bot.append(bm.verts.new((bore_radius * math.cos(ang), bore_radius * math.sin(ang), -thickness / 2.0)))
            bore_verts_top.append(bm.verts.new((bore_radius * math.cos(ang), bore_radius * math.sin(ang), thickness / 2.0)))
        for j in range(n_pts):
            j_next = (j + 1) % n_pts
            bm.faces.new([bore_verts_bot[j_next], bore_verts_bot[j], bore_verts_top[j], bore_verts_top[j_next]])
            bm.faces.new([outer_verts_bot[j_next], outer_verts_bot[j], bore_verts_bot[j], bore_verts_bot[j_next]])
            bm.faces.new([outer_verts_top[j], outer_verts_top[j_next], bore_verts_top[j_next], bore_verts_top[j]])
    else:
        c_bot = bm.verts.new((0.0, 0.0, -thickness / 2.0))
        c_top = bm.verts.new((0.0, 0.0, thickness / 2.0))
        for j in range(n_pts):
            j_next = (j + 1) % n_pts
            bm.faces.new([outer_verts_bot[j_next], outer_verts_bot[j], c_bot])
            bm.faces.new([outer_verts_top[j], outer_verts_top[j_next], c_top])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True

    obj.location = location

    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = min(0.015, thickness * 0.08)
    bev.segments = 2
    if material:
        obj.data.materials.append(material)

    return obj


def create_cutaway_cylinder(
    name: str,
    radius: float,
    depth: float,
    cut_angle_deg: float = 90.0,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    wall_thickness: float = 0.08,
    material: Optional[bpy.types.Material] = None,
    cut_face_material: Optional[bpy.types.Material] = None,
) -> bpy.types.Object:
    """
    Procedurally construct a cylindrical shell with a front -Y cutaway window.
    Removes the front -Y quadrant (-135 deg to -45 deg / facing -Y camera)
    leaving the solid wall spanning from -45 deg to 225 deg.
    Machined cut-faces on the borders receive cut_face_material (#E84A27).
    """
    scene = bpy.context.scene
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)

    bm = bmesh.new()
    # Front -Y cutaway gap is centered at -90 deg (-pi/2)
    # Removing quadrant -135 deg to -45 deg (90 deg gap):
    cut_half = math.radians(cut_angle_deg / 2.0)
    start_ang = (-math.pi / 2.0) + cut_half                    # e.g. -45 deg (-pi/4)
    end_ang = (-math.pi / 2.0) + (2.0 * math.pi) - cut_half    # e.g. +225 deg (5pi/4)
    steps = 32
    r_in = max(0.01, radius - wall_thickness)
    r_out = radius
    z_bot = -depth / 2.0
    z_top = depth / 2.0

    verts_out_bot = []
    verts_out_top = []
    verts_in_bot = []
    verts_in_top = []

    for i in range(steps + 1):
        t = i / steps
        ang = start_ang + t * (end_ang - start_ang)
        ca, sa = math.cos(ang), math.sin(ang)
        verts_out_bot.append(bm.verts.new((r_out * ca, r_out * sa, z_bot)))
        verts_out_top.append(bm.verts.new((r_out * ca, r_out * sa, z_top)))
        verts_in_bot.append(bm.verts.new((r_in * ca, r_in * sa, z_bot)))
        verts_in_top.append(bm.verts.new((r_in * ca, r_in * sa, z_top)))

    for i in range(steps):
        bm.faces.new([verts_out_bot[i], verts_out_bot[i + 1], verts_out_top[i + 1], verts_out_top[i]])
        bm.faces.new([verts_in_bot[i + 1], verts_in_bot[i], verts_in_top[i], verts_in_top[i + 1]])
        bm.faces.new([verts_out_top[i], verts_out_top[i + 1], verts_in_top[i + 1], verts_in_top[i]])
        bm.faces.new([verts_out_bot[i + 1], verts_out_bot[i], verts_in_bot[i], verts_in_bot[i + 1]])

    # End caps on cut borders
    f1 = bm.faces.new([verts_out_bot[0], verts_in_bot[0], verts_in_top[0], verts_out_top[0]])
    f2 = bm.faces.new([verts_in_bot[-1], verts_out_bot[-1], verts_out_top[-1], verts_in_top[-1]])

    if cut_face_material:
        f1.material_index = 1
        f2.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True

    obj.location = location
    if material:
        obj.data.materials.append(material)
    if cut_face_material:
        obj.data.materials.append(cut_face_material)

    return obj


def create_curved_cover(
    name: str,
    radius: float,
    depth: float,
    cut_angle_deg: float = 90.0,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    wall_thickness: float = 0.08,
    material: Optional[bpy.types.Material] = None,
    cut_face_material: Optional[bpy.types.Material] = None,
) -> bpy.types.Object:
    """
    Construct a curved cover shell that perfectly mates with create_cutaway_cylinder().
    Spans the exact removed quadrant (-135 deg to -45 deg) so when closed,
    the assembly appears 100% seamless, continuous, and flush.
    """
    scene = bpy.context.scene
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)

    bm = bmesh.new()
    cut_half = math.radians(cut_angle_deg / 2.0)
    # The cover spans the gap: from (-90 - cut_half) to (-90 + cut_half)
    start_ang = (-math.pi / 2.0) - cut_half
    end_ang = (-math.pi / 2.0) + cut_half
    steps = 16
    r_in = max(0.01, radius - wall_thickness)
    r_out = radius
    z_bot = -depth / 2.0
    z_top = depth / 2.0

    verts_out_bot = []
    verts_out_top = []
    verts_in_bot = []
    verts_in_top = []

    for i in range(steps + 1):
        t = i / steps
        ang = start_ang + t * (end_ang - start_ang)
        ca, sa = math.cos(ang), math.sin(ang)
        verts_out_bot.append(bm.verts.new((r_out * ca, r_out * sa, z_bot)))
        verts_out_top.append(bm.verts.new((r_out * ca, r_out * sa, z_top)))
        verts_in_bot.append(bm.verts.new((r_in * ca, r_in * sa, z_bot)))
        verts_in_top.append(bm.verts.new((r_in * ca, r_in * sa, z_top)))

    for i in range(steps):
        bm.faces.new([verts_out_bot[i], verts_out_bot[i + 1], verts_out_top[i + 1], verts_out_top[i]])
        bm.faces.new([verts_in_bot[i + 1], verts_in_bot[i], verts_in_top[i], verts_in_top[i + 1]])
        bm.faces.new([verts_out_top[i], verts_out_top[i + 1], verts_in_top[i + 1], verts_in_top[i]])
        bm.faces.new([verts_out_bot[i + 1], verts_out_bot[i], verts_in_bot[i], verts_in_bot[i + 1]])

    # End caps on cut borders
    f1 = bm.faces.new([verts_out_bot[0], verts_in_bot[0], verts_in_top[0], verts_out_top[0]])
    f2 = bm.faces.new([verts_in_bot[-1], verts_out_bot[-1], verts_out_top[-1], verts_in_top[-1]])

    if cut_face_material:
        f1.material_index = 1
        f2.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True

    obj.location = location
    if material:
        obj.data.materials.append(material)
    if cut_face_material:
        obj.data.materials.append(cut_face_material)

    return obj


def create_coil_winding(
    name: str,
    radius: float,
    height: float,
    turns: int = 12,
    wire_radius: float = 0.04,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    material: Optional[bpy.types.Material] = None,
) -> bpy.types.Object:
    """Construct a procedural helical copper wire coil."""
    scene = bpy.context.scene
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = wire_radius
    curve.bevel_resolution = 4
    spline = curve.splines.new("POLY")
    n_pts = max(16, turns * 16)
    spline.points.add(n_pts - 1)

    for i in range(n_pts):
        t = i / (n_pts - 1)
        ang = t * turns * 2.0 * math.pi
        x = radius * math.cos(ang)
        y = radius * math.sin(ang)
        z = (t - 0.5) * height
        spline.points[i].co = (x, y, z, 1.0)

    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.location = location
    if material:
        obj.data.materials.append(material)

    return obj


def create_removable_cover(
    name: str,
    obj: bpy.types.Object,
    start_frame: int,
    end_frame: int,
    slide_delta: Tuple[float, float, float] = (0.0, -2.2, -0.5),
) -> None:
    """
    Animate the outer front cover sliding forward and disappearing
    to cleanly transition from intact closed product to internal cutaway.
    """
    initial_loc = tuple(obj.location)
    target_loc = (
        initial_loc[0] + slide_delta[0],
        initial_loc[1] + slide_delta[1],
        initial_loc[2] + slide_delta[2],
    )

    # Frame 1 to start_frame: fully closed, visible
    obj.location = initial_loc
    obj.keyframe_insert(data_path="location", frame=1)
    obj.hide_render = False
    obj.hide_viewport = False
    obj.keyframe_insert(data_path="hide_render", frame=1)
    obj.keyframe_insert(data_path="hide_viewport", frame=1)

    if start_frame > 1:
        obj.location = initial_loc
        obj.keyframe_insert(data_path="location", frame=start_frame)
        obj.hide_render = False
        obj.hide_viewport = False
        obj.keyframe_insert(data_path="hide_render", frame=start_frame)
        obj.keyframe_insert(data_path="hide_viewport", frame=start_frame)

    # Slide forward to target_loc at end_frame
    obj.location = target_loc
    obj.keyframe_insert(data_path="location", frame=end_frame)

    # Hide completely after slide
    obj.hide_render = True
    obj.hide_viewport = True
    obj.keyframe_insert(data_path="hide_render", frame=end_frame + 1)
    obj.keyframe_insert(data_path="hide_viewport", frame=end_frame + 1)

    set_bezier_interpolation(obj)


def create_callout_badge(
    name: str,
    text: str,
    loc: Tuple[float, float, float],
    target: Tuple[float, float, float],
    color_rgb: Tuple[float, float, float],
    unhide_frame: int = 1,
) -> Tuple[bpy.types.Object, bpy.types.Object, bpy.types.Material]:
    """
    Create a crisp 3D extruded floating callout label with leader line.
    STRICT MARGIN RULE: loc[0] is clamped strictly within [-0.65, 0.65] and loc[2] clamped to [-0.75, 0.55]
    to prevent off-screen edge clipping across all 5 camera angles and keep the top subtitle safe zone completely empty.
    Features a dark navy (#111827) backing pill with bright white text (#FFFFFF) and an emissive accent line.
    """
    scene = bpy.context.scene

    # Clamp X strictly within [-0.65, 0.65] and Z within [-0.75, 0.55]
    clamped_x = max(-0.65, min(0.65, loc[0]))
    clamped_z = max(-0.75, min(0.55, loc[2]))
    safe_loc = (clamped_x, loc[1], clamped_z)

    # 1. Accent / Leader line material
    accent_mat = bpy.data.materials.new(f"CalloutAccent_{name}")
    accent_mat.use_nodes = True
    b_acc = accent_mat.node_tree.nodes.get("Principled BSDF")
    if b_acc:
        b_acc.inputs["Base Color"].default_value = (*color_rgb, 1.0)
        if "Emission Color" in b_acc.inputs:
            b_acc.inputs["Emission Color"].default_value = (*color_rgb, 1.0)
        if "Emission Strength" in b_acc.inputs:
            b_acc.inputs["Emission Strength"].default_value = 2.5

    # 2. Dark Navy Backing Pill Material (#080D1A)
    pill_mat = bpy.data.materials.new(f"PillMat_{name}")
    pill_mat.use_nodes = True
    b_pill = pill_mat.node_tree.nodes.get("Principled BSDF")
    if b_pill:
        b_pill.inputs["Base Color"].default_value = (0.03, 0.05, 0.10, 1.0)
        if "Metallic" in b_pill.inputs:
            b_pill.inputs["Metallic"].default_value = 0.20
        if "Roughness" in b_pill.inputs:
            b_pill.inputs["Roughness"].default_value = 0.35

    # 3. Pure White Extruded Text Material (#FFFFFF)
    text_mat = bpy.data.materials.new(f"TextMat_{name}")
    text_mat.use_nodes = True
    b_txt = text_mat.node_tree.nodes.get("Principled BSDF")
    if b_txt:
        b_txt.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        if "Emission Color" in b_txt.inputs:
            b_txt.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        if "Emission Strength" in b_txt.inputs:
            b_txt.inputs["Emission Strength"].default_value = 1.3

    rot_euler = (math.radians(82.0), 0.0, math.radians(-10.0))

    # Calculate pill dimensions based on text length
    lines = text.split("\n")
    max_len = max(len(l) for l in lines)
    pill_w = max(0.50, max_len * 0.060 + 0.14)
    pill_h = 0.15 if len(lines) == 1 else (0.15 + (len(lines) - 1) * 0.11)

    # 4. Backing Pill Geometry (Built with bmesh at true (1,1,1) scale so parented text has ZERO distortion)
    mesh = bpy.data.meshes.new(f"PillMesh_{name}")
    bm = bmesh.new()
    hw, hh = pill_w / 2.0, pill_h / 2.0
    v1 = bm.verts.new((-hw, -hh, 0.0))
    v2 = bm.verts.new((hw, -hh, 0.0))
    v3 = bm.verts.new((hw, hh, 0.0))
    v4 = bm.verts.new((-hw, hh, 0.0))
    bm.faces.new([v1, v2, v3, v4])
    bm.to_mesh(mesh)
    bm.free()

    pill_obj = bpy.data.objects.new(f"CalloutPill_{name}", mesh)
    scene.collection.objects.link(pill_obj)
    pill_obj.location = safe_loc
    pill_obj.rotation_euler = rot_euler
    pill_obj.scale = (1.0, 1.0, 1.0)
    pill_obj.data.materials.append(pill_mat)

    sol = pill_obj.modifiers.new("PillSolid", "SOLIDIFY")
    sol.thickness = 0.020
    sol.offset = -1.0  # extrudes behind the text plane

    # 5. 3D Text Curve parented to Backing Pill (inherits scale (1,1,1) -> PERFECT ASPECT RATIO)
    t_curve = bpy.data.curves.new(name=f"Text_{name}", type="FONT")
    t_curve.body = text
    t_curve.size = 0.090
    t_curve.extrude = 0.010
    t_curve.space_line = 1.05
    t_curve.align_x = "CENTER"
    t_curve.align_y = "CENTER"
    t_obj = bpy.data.objects.new(f"CalloutText_{name}", t_curve)
    scene.collection.objects.link(t_obj)
    t_obj.parent = pill_obj
    t_obj.location = (0.0, 0.0, 0.010)  # In front of the pill along local normal
    t_obj.rotation_euler = (0.0, 0.0, 0.0)
    t_obj.data.materials.append(text_mat)

    # 6. Leader Line Curve with adjusted anchor offsets
    c_line = bpy.data.curves.new(name=f"Line_{name}", type="CURVE")
    c_line.dimensions = "3D"
    c_line.bevel_depth = 0.010
    c_line.bevel_resolution = 3
    sp = c_line.splines.new("POLY")
    sp.points.add(1)
    line_start_z = safe_loc[2] - (pill_h * 0.45)
    # Offset leader anchor toward target component to prevent awkward crossing lines
    if safe_loc[0] > target[0]:
        anchor_x = safe_loc[0] - min(hw * 0.45, 0.18)
    else:
        anchor_x = safe_loc[0] + min(hw * 0.45, 0.18)
    sp.points[0].co = (anchor_x, safe_loc[1], line_start_z, 1.0)
    sp.points[1].co = (target[0], target[1], target[2], 1.0)
    line_obj = bpy.data.objects.new(f"CalloutLine_{name}", c_line)
    scene.collection.objects.link(line_obj)
    line_obj.data.materials.append(accent_mat)

    # Synchronized hide / unhide keyframing for all 3 elements
    tracked_objs = (pill_obj, t_obj, line_obj)
    if unhide_frame > 1:
        for obj in tracked_objs:
            obj.hide_render = True
            obj.hide_viewport = True
            obj.keyframe_insert(data_path="hide_render", frame=1)
            obj.keyframe_insert(data_path="hide_viewport", frame=1)
            obj.keyframe_insert(data_path="hide_render", frame=unhide_frame - 1)
            obj.keyframe_insert(data_path="hide_viewport", frame=unhide_frame - 1)
            obj.hide_render = False
            obj.hide_viewport = False
            obj.keyframe_insert(data_path="hide_render", frame=unhide_frame)
            obj.keyframe_insert(data_path="hide_viewport", frame=unhide_frame)

    return t_obj, line_obj, accent_mat
