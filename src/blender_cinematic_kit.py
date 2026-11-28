"""
src/blender_cinematic_kit.py
============================
Blender 5.0.1-verified shared cinematic helper library for Pipeline 2 Style B.
Every dynamically generated topic script imports this module so scene setups stay
concise, deterministic, and compatible with Cycles (OPTIX/CUDA) & EEVEE Vulkan.
"""

import math
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Union

import bpy


# ---------------------------------------------------------------------------
# Color & Interpolation Helpers
# ---------------------------------------------------------------------------

def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgba(
    color: Union[str, Tuple[float, ...], List[float]],
    alpha: float = 1.0,
    scale: float = 1.0,
) -> Tuple[float, float, float, float]:
    """Convert '#RRGGBB' hex or RGB(A) sequence into Blender linear-space RGBA."""
    if isinstance(color, (tuple, list)):
        if len(color) == 4:
            return (float(color[0]) * scale, float(color[1]) * scale, float(color[2]) * scale, float(color[3]))
        return (float(color[0]) * scale, float(color[1]) * scale, float(color[2]) * scale, float(alpha))
    s = str(color).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6:
        return (0.1 * scale, 0.12 * scale, 0.16 * scale, float(alpha))
    r = _srgb_to_linear(int(s[0:2], 16) / 255.0) * scale
    g = _srgb_to_linear(int(s[2:4], 16) / 255.0) * scale
    b = _srgb_to_linear(int(s[4:6], 16) / 255.0) * scale
    return (r, g, b, float(alpha))


def set_bezier_interpolation(target: Any) -> None:
    """Set BEZIER interpolation across all F-Curves in Blender 4.x and 5.0+."""
    if not target:
        return
    anim = getattr(target, "animation_data", None)
    if not anim or not anim.action:
        return
    action = anim.action
    fcurves = []
    if hasattr(action, "fcurves"):
        fcurves.extend(list(action.fcurves))
    if hasattr(action, "layers"):
        for layer in action.layers:
            if hasattr(layer, "strips"):
                for strip in layer.strips:
                    if hasattr(strip, "channelbags"):
                        for bag in strip.channelbags:
                            if hasattr(bag, "fcurves"):
                                fcurves.extend(list(bag.fcurves))
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"


# ---------------------------------------------------------------------------
# Phase 1.1: Cycles OPTIX / CUDA + GPU EEVEE Vulkan Setup
# ---------------------------------------------------------------------------

def setup_cycles_optix(
    scene: bpy.types.Scene,
    samples: int = 24,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    output_path: Optional[str] = None,
    validate_only: bool = False,
) -> str:
    """
    Configure Cycles with OPTIX (falling back cleanly to CUDA, or GPU EEVEE Vulkan
    when apt Blender builds omit Cycles CUDA/OptiX kernels), plus AgX high-contrast.
    Returns active engine identifier string.
    """
    eff_w = 360 if validate_only else width
    eff_h = 640 if validate_only else height
    eff_samples = min(4, samples) if validate_only else samples

    scene.render.resolution_x = eff_w
    scene.render.resolution_y = eff_h
    scene.render.resolution_percentage = 100
    scene.render.fps = fps

    chosen_engine = "CYCLES"
    gpu_ready = False

    try:
        scene.render.engine = "CYCLES"
        cycles_addon = bpy.context.preferences.addons.get("cycles")
        if cycles_addon:
            prefs = cycles_addon.preferences
            enum_types = [e.identifier for e in prefs.bl_rna.properties["compute_device_type"].enum_items]
            for dtype in ("OPTIX", "CUDA"):
                if dtype not in enum_types:
                    continue
                try:
                    prefs.compute_device_type = dtype
                    if hasattr(prefs, "get_devices_for_type"):
                        devs = prefs.get_devices_for_type(dtype)
                    else:
                        prefs.get_devices()
                        devs = [d for d in prefs.devices if d.type == dtype]
                    gpu_devs = [d for d in devs if d.type != "CPU"]
                    if gpu_devs:
                        for d in prefs.devices:
                            d.use = (d.type != "CPU")
                        scene.cycles.device = "GPU"
                        scene.cycles.samples = eff_samples
                        scene.cycles.use_denoising = True
                        denoiser_items = [e.identifier for e in scene.cycles.bl_rna.properties["denoiser"].enum_items]
                        if dtype == "OPTIX" and "OPTIX" in denoiser_items:
                            scene.cycles.denoiser = "OPTIX"
                        elif "OPENIMAGEDENOISE" in denoiser_items:
                            scene.cycles.denoiser = "OPENIMAGEDENOISE"
                        gpu_ready = True
                        chosen_engine = f"CYCLES_{dtype}"
                        break
                except Exception:
                    continue
    except Exception:
        pass

    if not gpu_ready:
        # Apt Ubuntu Blender 5.0.1 omits Cycles GPU kernels; use RTX 5050 Vulkan EEVEE cleanly
        eevee_engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        if "BLENDER_EEVEE" in eevee_engines:
            scene.render.engine = "BLENDER_EEVEE"
        elif "BLENDER_EEVEE_NEXT" in eevee_engines:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        if hasattr(scene, "eevee"):
            if hasattr(scene.eevee, "taa_render_samples"):
                scene.eevee.taa_render_samples = eff_samples
            if hasattr(scene.eevee, "use_raytracing"):
                scene.eevee.use_raytracing = False
            if hasattr(scene.eevee, "use_shadows"):
                scene.eevee.use_shadows = True
        chosen_engine = f"{scene.render.engine}_GPU_VULKAN"

    # AgX High-Contrast Cinematic Color Management
    if hasattr(scene, "view_settings"):
        vt_items = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
        if "AgX" in vt_items:
            scene.view_settings.view_transform = "AgX"
        elif "Filmic" in vt_items:
            scene.view_settings.view_transform = "Filmic"
        look_items = [i.identifier for i in scene.view_settings.bl_rna.properties["look"].enum_items]
        for preferred_look in ("AgX - Medium High Contrast", "AgX - High Contrast", "Medium High Contrast", "High Contrast"):
            if preferred_look in look_items:
                scene.view_settings.look = preferred_look
                break
        scene.view_settings.exposure = 0.15

    if validate_only:
        if hasattr(scene.render.image_settings, "media_type"):
            scene.render.image_settings.media_type = "IMAGE"
        scene.render.image_settings.file_format = "PNG"
    elif output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        if hasattr(scene.render.image_settings, "media_type"):
            scene.render.image_settings.media_type = "VIDEO"
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"
        scene.render.filepath = str(output_path)

    print(f"[BlenderKit] Engine configured: {chosen_engine} ({eff_w}x{eff_h} @ {fps}fps, samples={eff_samples})")
    return chosen_engine


# ---------------------------------------------------------------------------
# Phase 1.2: Topic-Specific Palette & 3-Point + Reactive Lighting
# ---------------------------------------------------------------------------

def apply_topic_palette(
    scene: bpy.types.Scene,
    world_hex: str,
    key_hex: str,
    rim_hex: str,
    accent_hex: str,
    danger_hex: str,
) -> Dict[str, Any]:
    """Configure custom dark studio backdrop and topic-driven 3-point + danger lighting."""
    world = bpy.data.worlds.new("TopicCinematicWorld")
    scene.world = world
    world.use_nodes = True
    tree = world.node_tree
    tree.nodes.clear()

    w_out = tree.nodes.new(type="ShaderNodeOutputWorld")
    bg = tree.nodes.new(type="ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.85

    tex_coord = tree.nodes.new(type="ShaderNodeTexCoord")
    sep_xyz = tree.nodes.new(type="ShaderNodeSeparateXYZ")
    ramp = tree.nodes.new(type="ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hex_to_rgba(world_hex, scale=0.45)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = hex_to_rgba(world_hex, scale=1.0)

    tree.links.new(tex_coord.outputs["Window"], sep_xyz.inputs["Vector"])
    tree.links.new(sep_xyz.outputs["Y"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    tree.links.new(bg.outputs["Background"], w_out.inputs["Surface"])

    light_target = bpy.data.objects.new("StudioLightTarget", None)
    scene.collection.objects.link(light_target)
    light_target.location = (0.0, 0.0, 0.15)

    def _add_area(name: str, color_hex: str, energy: float, size: float, loc: Tuple[float, float, float]) -> bpy.types.Object:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.color = hex_to_rgba(color_hex)[:3]
        ldata.size = size
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        c = lobj.constraints.new(type="TRACK_TO")
        c.target = light_target
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
        return lobj

    key_light = _add_area("KeyLight", key_hex, 1300.0, 4.0, (3.6, -4.8, 3.9))
    fill_light = _add_area("FillLight", accent_hex, 480.0, 5.5, (-3.8, -4.6, 2.0))
    rim_light = _add_area("RimLight", rim_hex, 1100.0, 3.2, (0.0, 4.4, 3.6))
    danger_light = _add_area("DangerReactiveLight", danger_hex, 120.0, 2.6, (0.0, -3.0, 1.2))

    return {
        "world": world,
        "light_target": light_target,
        "key_light": key_light,
        "fill_light": fill_light,
        "rim_light": rim_light,
        "danger_light": danger_light,
        "colors": {
            "world": hex_to_rgba(world_hex),
            "key": hex_to_rgba(key_hex),
            "rim": hex_to_rgba(rim_hex),
            "accent": hex_to_rgba(accent_hex),
            "danger": hex_to_rgba(danger_hex),
        },
    }


# ---------------------------------------------------------------------------
# Phase 1.3: 4-Act Multi-Camera Cut Rig + Timeline Markers + DOF + Shake
# ---------------------------------------------------------------------------

def _normalize_act_frames(act_frames: Union[List[Any], Dict[str, Any]]) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    if isinstance(act_frames, dict):
        items = [act_frames[k] for k in sorted(act_frames.keys())]
    else:
        items = list(act_frames)
    for item in items[:4]:
        if isinstance(item, dict):
            s_f = int(item.get("start_frame", item.get("start", 1)))
            e_f = int(item.get("end_frame", item.get("end", s_f + 30)))
        else:
            s_f, e_f = int(item[0]), int(item[1])
        out.append((max(1, s_f), max(s_f + 1, e_f)))
    while len(out) < 4:
        last_e = out[-1][1] if out else 1
        out.append((last_e + 1, last_e + 90))
    return out


def setup_multi_camera_rig(
    scene: bpy.types.Scene,
    act_frames: Union[List[Any], Dict[str, Any]],
    focal_targets: Optional[List[Tuple[float, float, float]]] = None,
) -> Dict[str, Any]:
    """
    Create 4 distinct cameras bound to timeline markers ('Act 1 Macro', 'Act 2 Dive-In',
    'Act 3 Micro', 'Act 4 Climax') with Depth of Field (f-stop 2.4) and smooth cuts.
    """
    normalized = _normalize_act_frames(act_frames)
    marker_names = ["Act 1 Macro", "Act 2 Dive-In", "Act 3 Micro", "Act 4 Climax"]

    default_targets = [
        (0.0, 0.0, 0.25),   # Act 1 Macro (centered below subtitle band)
        (0.0, 0.0, 0.18),   # Act 2 Dive-In (pushing toward core)
        (0.0, 0.0, 0.12),   # Act 3 Micro (tight internal close-up)
        (0.0, 0.0, 0.26),   # Act 4 Climax (dramatic pullback)
    ]
    targets_xyz = focal_targets if (focal_targets and len(focal_targets) >= 4) else default_targets

    # Distinct camera trajectories per act (location_start, location_end, lens_start, lens_end, fstop)
    cam_specs = [
        ((1.35, -5.20, 1.25), (1.05, -4.60, 1.05), 38.0, 42.0, 2.6),  # Act 1 Macro hero establish
        ((0.70, -4.10, 0.85), (0.20, -2.55, 0.45), 42.0, 50.0, 2.2),  # Act 2 Dive-In aggressive push
        ((-0.75, -2.65, 0.45), (0.65, -2.35, 0.30), 50.0, 55.0, 2.0), # Act 3 Micro orbital inspection
        ((0.40, -3.20, 0.70), (1.20, -5.10, 1.30), 42.0, 36.0, 2.8),  # Act 4 Climax consequence pullback
    ]

    for old_m in list(scene.timeline_markers):
        scene.timeline_markers.remove(old_m)

    cameras: List[bpy.types.Object] = []
    targets: List[bpy.types.Object] = []
    markers: List[bpy.types.TimelineMarker] = []

    for idx in range(4):
        s_f, e_f = normalized[idx]
        loc_a, loc_b, lens_a, lens_b, fstop = cam_specs[idx]
        tgt_pos = targets_xyz[idx]

        tgt = bpy.data.objects.new(f"FocalTarget_Act{idx + 1}", None)
        tgt.empty_display_type = "PLAIN_AXES"
        scene.collection.objects.link(tgt)
        tgt.location = tgt_pos

        cdata = bpy.data.cameras.new(f"Cam_Act{idx + 1}")
        cdata.sensor_fit = "HORIZONTAL"
        cdata.lens = lens_a
        cdata.dof.use_dof = True
        cdata.dof.focus_object = tgt
        cdata.dof.aperture_fstop = fstop

        cobj = bpy.data.objects.new(f"Cam_Act{idx + 1}_{marker_names[idx].replace(' ', '_')}", cdata)
        scene.collection.objects.link(cobj)

        track = cobj.constraints.new(type="TRACK_TO")
        track.target = tgt
        track.track_axis = "TRACK_NEGATIVE_Z"
        track.up_axis = "UP_Y"

        # Keyframe start, gentle mid handheld drift, and end
        mid_f = max(s_f + 1, (s_f + e_f) // 2)
        cobj.location = loc_a
        cobj.keyframe_insert(data_path="location", frame=s_f)
        cdata.lens = lens_a
        cdata.keyframe_insert(data_path="lens", frame=s_f)

        drift_loc = (
            (loc_a[0] + loc_b[0]) * 0.5 + 0.05 * math.sin(idx + 1.2),
            (loc_a[1] + loc_b[1]) * 0.5,
            (loc_a[2] + loc_b[2]) * 0.5 + 0.04 * math.cos(idx + 0.7),
        )
        cobj.location = drift_loc
        cobj.keyframe_insert(data_path="location", frame=mid_f)

        cobj.location = loc_b
        cobj.keyframe_insert(data_path="location", frame=e_f)
        cdata.lens = lens_b
        cdata.keyframe_insert(data_path="lens", frame=e_f)

        set_bezier_interpolation(cobj)
        set_bezier_interpolation(cdata)

        marker = scene.timeline_markers.new(marker_names[idx], frame=1 if idx == 0 else s_f)
        marker.camera = cobj

        cameras.append(cobj)
        targets.append(tgt)
        markers.append(marker)

    scene.camera = cameras[0]
    return {"cameras": cameras, "targets": targets, "markers": markers, "act_frames": normalized}


def activate_camera_for_frame(scene: bpy.types.Scene, frame: int) -> None:
    """Bind scene.camera to the active timeline marker camera at a specific frame."""
    active_cam = None
    best_frame = -1
    for m in scene.timeline_markers:
        if m.camera and m.frame <= frame and m.frame >= best_frame:
            best_frame = m.frame
            active_cam = m.camera
    if active_cam:
        scene.camera = active_cam


def add_camera_shake(
    cam: bpy.types.Object,
    start_f: int,
    end_f: int,
    intensity: float = 0.05,
) -> None:
    """Apply non-destructive delta_location shake over [start_f, end_f] for impact/climax beats."""
    if not cam or end_f <= start_f:
        return
    f0 = max(1, int(start_f))
    f1 = max(f0 + 2, int(end_f))
    cam.delta_location = (0.0, 0.0, 0.0)
    cam.keyframe_insert(data_path="delta_location", frame=max(1, f0 - 1))

    for idx, f in enumerate(range(f0, f1 + 1, 2)):
        env = math.sin(math.pi * (f - f0) / max(1, (f1 - f0)))
        amp = intensity * max(0.2, env)
        dx = amp * math.sin(idx * 2.31)
        dy = amp * 0.4 * math.cos(idx * 1.73)
        dz = amp * 0.85 * math.cos(idx * 2.91)
        cam.delta_location = (dx, dy, dz)
        cam.keyframe_insert(data_path="delta_location", frame=f)

    cam.delta_location = (0.0, 0.0, 0.0)
    cam.keyframe_insert(data_path="delta_location", frame=f1 + 1)


# ---------------------------------------------------------------------------
# Phase 1.4: Blender 5.0.1-Safe Material, X-Ray & Volumetric FX Helpers
# ---------------------------------------------------------------------------

def make_pbr_material(
    name: str,
    base_color: Union[str, Tuple[float, ...], List[float]],
    metallic: float = 0.1,
    roughness: float = 0.4,
    emission_color: Optional[Union[str, Tuple[float, ...], List[float]]] = None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
    transmission: float = 0.0,
    ior: float = 1.45,
) -> bpy.types.Material:
    """Create a Blender 5.0.1 Principled BSDF PBR material with optional X-ray alpha/transmission."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_rgba(base_color, alpha=1.0)
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = float(metallic)
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = float(roughness)
        if "IOR" in bsdf.inputs:
            bsdf.inputs["IOR"].default_value = float(ior)
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = float(transmission)
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = float(alpha)
        if emission_color is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = hex_to_rgba(emission_color)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = float(emission_strength)

    if (alpha < 0.999 or transmission > 0.01) and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


def animate_xray_fade(
    obj: bpy.types.Object,
    start_f: int,
    end_f: int,
    min_alpha: float = 0.12,
    hide_at_end: bool = False,
) -> None:
    """
    Smoothly fade an outer housing from solid opaque to X-ray transparent glass
    between start_f and end_f using isolated per-object Principled BSDF materials.
    """
    if not obj or not getattr(obj, "data", None) or not getattr(obj.data, "materials", None):
        return
    s_f = max(1, int(start_f))
    e_f = max(s_f + 2, int(end_f))

    if hide_at_end:
        obj.hide_render = False
        obj.keyframe_insert(data_path="hide_render", frame=1)
        obj.keyframe_insert(data_path="hide_render", frame=e_f - 1)
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=e_f)

    for slot_idx, orig_mat in enumerate(list(obj.data.materials)):
        if not orig_mat:
            continue
        mat = orig_mat.copy()
        mat.name = f"{orig_mat.name}_XRay_{obj.name}"
        obj.data.materials[slot_idx] = mat
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if not bsdf:
            continue

        if "Alpha" in bsdf.inputs:
            inp_a = bsdf.inputs["Alpha"]
            inp_a.default_value = 1.0
            inp_a.keyframe_insert(data_path="default_value", frame=1)
            inp_a.keyframe_insert(data_path="default_value", frame=s_f)
            inp_a.default_value = float(min_alpha)
            inp_a.keyframe_insert(data_path="default_value", frame=e_f)

        if "Transmission Weight" in bsdf.inputs:
            inp_t = bsdf.inputs["Transmission Weight"]
            inp_t.default_value = 0.0
            inp_t.keyframe_insert(data_path="default_value", frame=1)
            inp_t.keyframe_insert(data_path="default_value", frame=s_f)
            inp_t.default_value = 0.72
            inp_t.keyframe_insert(data_path="default_value", frame=e_f)

        set_bezier_interpolation(mat.node_tree)


def make_volumetric_fx(
    name: str,
    base_hex: str = "#FF5500",
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    density: float = 1.4,
    emission_strength: float = 6.0,
    start_f: int = 1,
    end_f: Optional[int] = None,
) -> bpy.types.Object:
    """
    Create a fast procedural volumetric noise glow/smoke/fire cube using
    Principled Volume (renders cleanly on OptiX and EEVEE Vulkan without fluid bakes).
    """
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale

    mat = bpy.data.materials.new(name=f"VolMat_{name}")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    m_out = tree.nodes.new(type="ShaderNodeOutputMaterial")
    vol = tree.nodes.new(type="ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = hex_to_rgba(base_hex)
    vol.inputs["Emission Color"].default_value = hex_to_rgba(base_hex)

    tex = tree.nodes.new(type="ShaderNodeTexCoord")
    noise = tree.nodes.new(type="ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 4.0

    ramp = tree.nodes.new(type="ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    math_dens = tree.nodes.new(type="ShaderNodeMath")
    math_dens.operation = "MULTIPLY"
    math_dens.inputs[1].default_value = float(density)

    math_emit = tree.nodes.new(type="ShaderNodeMath")
    math_emit.operation = "MULTIPLY"
    math_emit.inputs[1].default_value = float(emission_strength)

    tree.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], math_dens.inputs[0])
    tree.links.new(ramp.outputs["Color"], math_emit.inputs[0])
    tree.links.new(math_dens.outputs["Value"], vol.inputs["Density"])
    tree.links.new(math_emit.outputs["Value"], vol.inputs["Emission Strength"])
    tree.links.new(vol.outputs["Volume"], m_out.inputs["Volume"])

    obj.data.materials.append(mat)

    if start_f > 1:
        math_dens.inputs[1].default_value = 0.0
        math_dens.inputs[1].keyframe_insert(data_path="default_value", frame=1)
        math_dens.inputs[1].keyframe_insert(data_path="default_value", frame=max(1, start_f - 1))
        math_dens.inputs[1].default_value = float(density)
        math_dens.inputs[1].keyframe_insert(data_path="default_value", frame=start_f + 4)

        math_emit.inputs[1].default_value = 0.0
        math_emit.inputs[1].keyframe_insert(data_path="default_value", frame=1)
        math_emit.inputs[1].keyframe_insert(data_path="default_value", frame=max(1, start_f - 1))
        math_emit.inputs[1].default_value = float(emission_strength)
        math_emit.inputs[1].keyframe_insert(data_path="default_value", frame=start_f + 4)

    if end_f is not None:
        math_dens.inputs[1].default_value = float(density)
        math_dens.inputs[1].keyframe_insert(data_path="default_value", frame=end_f)
        math_dens.inputs[1].default_value = 0.0
        math_dens.inputs[1].keyframe_insert(data_path="default_value", frame=end_f + 5)

    return obj


def animate_rotation(
    obj: bpy.types.Object,
    start_f: int,
    end_f: int,
    revolutions: float = 2.0,
    axis: str = "Z",
) -> None:
    """Smoothly rotate an object around its local axis across [start_f, end_f]."""
    if not obj:
        return
    obj.rotation_mode = "XYZ"
    idx = {"X": 0, "Y": 1, "Z": 2}.get(axis.upper(), 2)
    s_val = float(obj.rotation_euler[idx])
    obj.keyframe_insert(data_path="rotation_euler", frame=max(1, int(start_f)))
    obj.rotation_euler[idx] = s_val + revolutions * 2.0 * math.pi
    obj.keyframe_insert(data_path="rotation_euler", frame=max(int(start_f) + 1, int(end_f)))


def animate_pulse_emission(
    mat: bpy.types.Material,
    start_f: int,
    end_f: int,
    low: float = 0.6,
    high: float = 8.0,
    period_frames: int = 16,
) -> None:
    """Animate cyclical emission strength pulses on a PBR material cleanly."""
    if not mat or not mat.use_nodes:
        return
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf or "Emission Strength" not in bsdf.inputs:
        return
    em = bsdf.inputs["Emission Strength"]
    step = max(2, period_frames // 4)
    for f in range(max(1, int(start_f)), max(int(start_f) + 1, int(end_f)) + 1, step):
        phase = ((f - start_f) / max(1, period_frames)) * 2.0 * math.pi
        val = low + (high - low) * 0.5 * (1.0 + math.sin(phase))
        em.default_value = float(val)
        em.keyframe_insert(data_path="default_value", frame=f)


# ---------------------------------------------------------------------------
# Phase 4 Support: Validation Test-Frame Renderer
# ---------------------------------------------------------------------------

def validate_scene_and_render_test_frames(
    scene: bpy.types.Scene,
    validation_dir: str,
    act_frames: Union[List[Any], Dict[str, Any]],
) -> List[str]:
    """
    Validate all 4 timeline markers & cameras exist, then render 4 low-res test
    PNGs at each act midpoint cleanly to confirm zero runtime/shader tracebacks.
    """
    normalized = _normalize_act_frames(act_frames)
    markers_with_cams = [m for m in scene.timeline_markers if m.camera is not None]
    if len(markers_with_cams) < 4:
        raise RuntimeError(f"Expected 4 marker-bound cameras, found {len(markers_with_cams)}")

    out_path = Path(validation_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    rendered: List[str] = []

    for idx, (s_f, e_f) in enumerate(normalized, 1):
        mid_f = max(1, (s_f + e_f) // 2)
        scene.frame_set(mid_f)
        activate_camera_for_frame(scene, mid_f)
        png_file = out_path / f"act_{idx}_mid.png"
        scene.render.filepath = str(png_file)
        bpy.ops.render.render(write_still=True)
        if not png_file.exists() or png_file.stat().st_size == 0:
            raise RuntimeError(f"Validation frame failed for Act {idx}: {png_file}")
        rendered.append(str(png_file))

    print(f"VALIDATION_PASSED ({len(rendered)} act midpoint frames rendered cleanly)")
    return rendered
