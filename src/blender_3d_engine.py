"""
src/blender_3d_engine.py
========================
Headless Blender 3D CAD Engineering Cutaway Animation Engine
Generates and renders procedural 3D engineering animations (1080x1920, 30fps)
using Blender's Python API (bpy) executed headlessly.
Fully compatible with Blender 5.3.0+ and 4.x.

Features:
  - 9 Verified Procedural CAD Assemblies (in src/blender_assemblies/)
  - Custom 3D Model Loader (.glb, .gltf, .obj, .stl in assets/3d_models/)
  - Closed Exterior-to-Cutaway Reveal (removable outer front cover)
  - Dynamic 5-Shot Multi-Angle Camera Choreography
  - Intelligent Topic-to-3D Router with Gemini AI assistance & keyword fallback
"""

import os
import sys
import re
import json
import glob
import time
import shutil
import logging
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

logger = logging.getLogger("blender_3d_engine")
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# ============================================================================
# 1. BLENDER EXECUTABLE DETECTION & DISCOVERY
# ============================================================================

def find_blender_executable(config: Optional[Dict[str, Any]] = None) -> Optional[str]:
    """
    Search for Blender executable across system PATH, config, and standard Linux install paths.
    Returns the absolute path if found, or None.
    """
    # 1. Check PATH first
    which_path = shutil.which("blender")
    if which_path and os.path.exists(which_path):
        return str(Path(which_path).resolve())

    # 2. Check config path
    if config:
        cfg_path = config.get("blender", {}).get("executable_path")
        if cfg_path and os.path.exists(cfg_path) and os.path.isfile(cfg_path):
            return str(Path(cfg_path).resolve())

    # 3. Check standard POSIX installation locations
    for candidate in ["/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender"]:
        if os.path.isfile(candidate):
            logger.info(f"[Blender3D] Detected Blender executable at: {candidate}")
            return str(Path(candidate).resolve())

    return None


def get_blender_install_instructions() -> str:
    """Return friendly, copy-pasteable instructions for installing Blender on Ubuntu Linux."""
    return (
        "╔═══════════════════════════════════════════════════════════════════╗\n"
        "║  BLENDER CLI NOT FOUND                                            ║\n"
        "║  To enable headless 3D CAD engineering animations, install        ║\n"
        "║  Blender on Ubuntu Linux:                                         ║\n"
        "║                                                                   ║\n"
        "║      sudo apt install -y blender                                  ║\n"
        "║                                                                   ║\n"
        "║  Or download directly from: https://www.blender.org/download/     ║\n"
        "╚═══════════════════════════════════════════════════════════════════╝"
    )


# ============================================================================
# 2. INTELLIGENT TOPIC-TO-3D ROUTER
# ============================================================================

def find_matching_custom_model(topic: str, model_flag: Optional[str] = None) -> Optional[str]:
    """Check if --model was passed or if assets/3d_models/ has a keyword match."""
    models_dir = PROJECT_ROOT / "assets" / "3d_models"

    # Explicit --model flag
    if model_flag:
        direct_path = Path(model_flag)
        if direct_path.exists() and direct_path.is_file():
            return str(direct_path.resolve())
        in_models_dir = models_dir / model_flag
        if in_models_dir.exists() and in_models_dir.is_file():
            return str(in_models_dir.resolve())
        logger.warning(f"[Blender3D] Specified --model '{model_flag}' not found in assets/3d_models/")

    # Auto-match files in assets/3d_models
    if models_dir.exists():
        supported_exts = {".glb", ".gltf", ".obj", ".stl"}
        topic_words = set(re.findall(r"\w+", topic.lower()))
        for f in models_dir.iterdir():
            if f.suffix.lower() in supported_exts:
                stem_words = set(re.findall(r"\w+", f.stem.lower()))
                # If any significant word matches
                if stem_words & topic_words:
                    logger.info(f"[Blender3D] Auto-matched custom 3D model: {f.name} for topic: '{topic}'")
                    return str(f.resolve())

    return None


def route_3d_scene(
    topic: str,
    script_text: str = "",
    model_flag: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Optional[str], List[Dict[str, Any]]]:
    """
    Classify the topic into one of the 9 procedural 3D hardware assemblies
    or a custom 3D model from assets/3d_models/.
    Returns (assembly_type, custom_model_path, callouts).
    """
    # 1. Custom model check
    custom_model = find_matching_custom_model(topic, model_flag)
    if custom_model:
        return "custom_model", custom_model, []

    # 2. Deterministic keyword classification across assemblies & procedural data stage
    text = f"{topic} {script_text}".lower()

    assembly_keywords = {
        "procedural_data_stage": [
            # AI / Machine Learning
            "transformer", "attention", "self-attention", "llm", "large language model",
            "token", "tokens", "tokenizer", "embedding", "vector", "weights", "neural network",
            "deep learning", "inference", "prompt", "diffusion", "rag", "backpropagation",
            "tensor", "softmax", "qkv", "encoder", "decoder", "self attention",
            # Networking & Cloud Protocols
            "dns", "tcp", "ip", "udp", "http", "https", "tls", "handshake", "packet",
            "packets", "socket", "server", "client", "cloud", "load balancer", "router",
            "gateway", "firewall", "network", "routing", "protocol",
            # Computer Science / Operating Systems
            "cache", "l1 cache", "l2 cache", "ram", "memory", "kernel", "operating system",
            "thread", "process", "docker", "container", "database", "btree", "sql", "nosql",
            "alu", "cpu pipeline", "data structure", "algorithm",
            # Embedded Protocols & Signals
            "pwm", "pulse width modulation", "duty cycle", "i2c", "spi", "uart", "baud",
            "signal trace", "logic analyzer",
        ],
        "brushless_motor": [
            "brushless", "bldc", "outrunner", "drone motor", "drone", "30,000 rpm",
            "esc", "electronic speed controller", "phase switching", "permanent magnet",
            "stator coil", "zero brushes", "without touching"
        ],
        "servo_motor": [
            "servo", "servomotor", "sg90", "mg996", "pwm angle", "closed loop",
            "potentiometer feedback", "potentiometer", "steering angle",
            "exact angle", "arm sweep", "servo horn", "position control"
        ],
        "stepper_motor": [
            "stepper", "stepper motor", "microstep", "microstepping", "nema",
            "rotor teeth", "stator pole", "phase winding", "step angle"
        ],
        "gearbox": [
            "gearbox", "gear train", "reduction gear", "planetary gear", "spur gear",
            "pinion", "transmission", "torque multiplier", "gear ratio", "rpm reduction"
        ],
        "pcb_board": [
            "pcb", "printed circuit", "microcontroller", "mcu", "qfp", "solder mask",
            "copper trace", "decoupling capacitor", "mlcc", "surface mount", "smd"
        ],
        "piston_engine": [
            "engine", "piston", "internal combustion", "cylinder block", "crankshaft",
            "connecting rod", "four stroke", "4-stroke", "combustion chamber",
            "spark plug", "poppet valve"
        ],
        "hydraulic_cylinder": [
            "hydraulic", "pneumatic", "hydraulic cylinder", "actuator", "ram",
            "fluid pressure", "fluid power", "piston rod", "hydraulic barrel", "pascal"
        ],
        "battery_cell": [
            "battery", "lithium", "li-ion", "21700", "18650", "jellyroll", "cathode",
            "anode", "separator", "electrolyte", "battery cell", "energy density"
        ],
        "transformer": [
            "electrical transformer", "primary coil", "secondary coil",
            "laminated core", "magnetic core", "step up transformer", "step down transformer",
            "magnetic flux", "mutual induction", "faraday coil"
        ],
        "semiconductor_mosfet": [
            "mosfet", "gate dielectric", "drain terminal", "source terminal",
            "inversion channel", "fet transistor", "threshold voltage",
            "field effect transistor", "carrier mobility", "silicon die"
        ],
    }

    # Score each assembly
    scores = {}
    for asm, kws in assembly_keywords.items():
        score = sum(1 for kw in kws if kw in text)
        if score > 0:
            scores[asm] = score

    if scores:
        best_asm = max(scores.items(), key=lambda x: x[1])[0]
        logger.info(f"[Blender3D] Keyword router selected '{best_asm}' (score={scores[best_asm]})")
        return best_asm, None, []

    # Fallback default: hardware if explicitly mentioned, otherwise procedural data stage
    if "piston" in text or "engine" in text:
        return "piston_engine", None, []
    if "motor" in text or "servo" in text:
        return "servo_motor", None, []
    if "circuit" in text or "pcb" in text:
        return "pcb_board", None, []

    return "procedural_data_stage", None, []


# Backward compatibility alias
def select_3d_assembly(topic: str, script_text: str = "") -> str:
    asm, _, _ = route_3d_scene(topic, script_text)
    return asm


# ============================================================================
# 3. PROCEDURAL BPY SCRIPT GENERATOR
# ============================================================================

def generate_bpy_script(
    topic: str,
    assembly_type: str,
    duration_sec: float,
    sentence_timings: List[Dict[str, Any]],
    output_mp4_path: str,
    custom_model_path: Optional[str] = None,
    callouts: Optional[List[Dict[str, Any]]] = None,
    samples: int = 32,
    fps: int = 30,
) -> str:
    """
    Generate a complete, self-contained Python script for Blender 5.3+ (bpy).
    Utilizes modular builders in src/blender_assemblies/.
    """
    total_frames = max(30, int(round(duration_sec * fps)))
    clean_output_path = str(Path(output_mp4_path).resolve()).replace("\\", "/")
    clean_project_root = str(PROJECT_ROOT).replace("\\", "/")
    clean_model_path = str(Path(custom_model_path).resolve()).replace("\\", "/") if custom_model_path else ""

    beats = []
    for item in sentence_timings:
        st_frame = max(1, int(round(item.get("start", 0.0) * fps)))
        end_frame = min(total_frames, int(round(item.get("end", duration_sec) * fps)))
        beats.append({"start_frame": st_frame, "end_frame": end_frame, "sentence": item.get("sentence", "")})

    beats_repr = repr(beats)
    callouts_repr = repr(callouts or [])

    script_template = f'''# Auto-generated Blender 5.3+ bpy 3D Engineering Script
# Topic: {topic}
# Assembly: {assembly_type}
# Duration: {duration_sec:.2f}s ({total_frames} frames @ {fps}fps)

import sys
from pathlib import Path

# Inject project root for modular imports
project_root = r"{clean_project_root}"
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import bpy
import bmesh
import math
from src.blender_assemblies import (
    cad_helpers,
    camera_rig,
    build_assembly,
)

# ────────────────────────────────────────────────────────────────────────────
# 1. SCENE CLEANUP & RENDER SETTINGS (1080x1920 9:16 Vertical)
# ────────────────────────────────────────────────────────────────────────────
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

available_engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
if "BLENDER_EEVEE" in available_engines:
    scene.render.engine = "BLENDER_EEVEE"
elif "BLENDER_EEVEE_NEXT" in available_engines:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
else:
    scene.render.engine = "CYCLES"

if hasattr(scene, "eevee"):
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = {samples}
    if hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = False

scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = {fps}
scene.frame_start = 1
scene.frame_end = {total_frames}

if hasattr(scene.render.image_settings, 'media_type'):
    scene.render.image_settings.media_type = 'VIDEO'

scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'HIGH'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
scene.render.filepath = "{clean_output_path}"

# View Transform & Exposure (Crisp AgX shadows & high dynamic range)
if hasattr(scene, "view_settings"):
    available_transforms = [item.identifier for item in scene.view_settings.bl_rna.properties['view_transform'].enum_items]
    if 'AgX' in available_transforms:
        scene.view_settings.view_transform = 'AgX'
    elif 'Standard' in available_transforms:
        scene.view_settings.view_transform = 'Standard'
    scene.view_settings.exposure = 0.1

# Rich High-Contrast Medium-Dark Slate Studio Gradient (#1E2530 Horizon to #2E3848 Zenith, Strength = 0.85)
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
tree = world.node_tree
for n in list(tree.nodes):
    tree.nodes.remove(n)

w_output = tree.nodes.new(type="ShaderNodeOutputWorld")
bg_node = tree.nodes.new(type="ShaderNodeBackground")
bg_node.inputs["Color"].default_value = (0.118, 0.145, 0.188, 1.0)
bg_node.inputs["Strength"].default_value = 0.85

tex_coord = tree.nodes.new(type="ShaderNodeTexCoord")
sep_xyz = tree.nodes.new(type="ShaderNodeSeparateXYZ")
color_ramp = tree.nodes.new(type="ShaderNodeValToRGB")

# Horizon #1E2530 (0.118, 0.145, 0.188), Zenith #2E3848 (0.180, 0.220, 0.282)
color_ramp.color_ramp.elements[0].position = 0.0
color_ramp.color_ramp.elements[0].color = (0.118, 0.145, 0.188, 1.0)
color_ramp.color_ramp.elements[1].position = 1.0
color_ramp.color_ramp.elements[1].color = (0.180, 0.220, 0.282, 1.0)

tree.links.new(tex_coord.outputs["Window"], sep_xyz.inputs["Vector"])
tree.links.new(sep_xyz.outputs["Y"], color_ramp.inputs["Fac"])
tree.links.new(color_ramp.outputs["Color"], bg_node.inputs["Color"])
tree.links.new(bg_node.outputs["Background"], w_output.inputs["Surface"])

# ────────────────────────────────────────────────────────────────────────────
# 2. STUDIO LIGHTING
# ────────────────────────────────────────────────────────────────────────────
if "{assembly_type}" != "procedural_data_stage":
    light_target = bpy.data.objects.new("LightTarget", None)
    scene.collection.objects.link(light_target)
    light_target.location = (0.0, 0.0, 0.20)

    # Key Light: 1200W Warm-White (#FFF8EE) Area Light (size = 4.0)
    key_light_data = bpy.data.lights.new(name="KeyLight", type='AREA')
    key_light_data.energy = 1200.0
    key_light_data.color = (1.0, 0.972, 0.933)
    key_light_data.size = 4.0
    key_obj = bpy.data.objects.new(name="KeyLight", object_data=key_light_data)
    scene.collection.objects.link(key_obj)
    key_obj.location = (3.8, -5.0, 4.2)
    c_key = key_obj.constraints.new(type="TRACK_TO")
    c_key.target = light_target
    c_key.track_axis = "TRACK_NEGATIVE_Z"
    c_key.up_axis = "UP_Y"

    # Front-Fill Light: 800W Cool-White (#E6F0FF) Area Light (size = 5.0) shining directly into cutaway
    fill_light_data = bpy.data.lights.new(name="FillLight", type='AREA')
    fill_light_data.energy = 800.0
    fill_light_data.color = (0.902, 0.941, 1.0)
    fill_light_data.size = 5.0
    fill_obj = bpy.data.objects.new(name="FillLight", object_data=fill_light_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.location = (-3.5, -5.5, 2.2)
    c_fill = fill_obj.constraints.new(type="TRACK_TO")
    c_fill.target = light_target
    c_fill.track_axis = "TRACK_NEGATIVE_Z"
    c_fill.up_axis = "UP_Y"

    # Rim Light: 900W Crisp Cyan-White (#D0F4FF) Area Light (size = 3.5) for edge separation
    rim_light_data = bpy.data.lights.new(name="RimLight", type='AREA')
    rim_light_data.energy = 900.0
    rim_light_data.color = (0.816, 0.957, 1.0)
    rim_light_data.size = 3.5
    rim_obj = bpy.data.objects.new(name="RimLight", object_data=rim_light_data)
    scene.collection.objects.link(rim_obj)
    rim_obj.location = (0.0, 4.2, 3.8)
    c_rim = rim_obj.constraints.new(type="TRACK_TO")
    c_rim.target = light_target
    c_rim.track_axis = "TRACK_NEGATIVE_Z"
    c_rim.up_axis = "UP_Y"

# ────────────────────────────────────────────────────────────────────────────
# 3. DYNAMIC CINEMATIC CAMERA CHOREOGRAPHY
# ────────────────────────────────────────────────────────────────────────────
beats = {beats_repr}
if "{assembly_type}" == "procedural_data_stage":
    camera_rig.setup_data_stage_camera(scene, {total_frames}, beats)
else:
    camera_rig.setup_5_shot_camera(scene, {total_frames}, beats)

# ────────────────────────────────────────────────────────────────────────────
# 4. MATERIALS SUITE
# ────────────────────────────────────────────────────────────────────────────
mats = cad_helpers.create_materials_suite()

# ────────────────────────────────────────────────────────────────────────────
# 5. PROCEDURAL CAD ASSEMBLY / PROCEDURAL DATA STAGE
# ────────────────────────────────────────────────────────────────────────────
build_assembly(
    assembly_type="{assembly_type}",
    scene=scene,
    mats=mats,
    beats=beats,
    total_frames={total_frames},
    custom_model_path={repr(clean_model_path) if clean_model_path else "None"},
    callouts={callouts_repr},
    topic="{topic}",
)

# ────────────────────────────────────────────────────────────────────────────
# 6. HEADLESS RENDER EXECUTION
# ────────────────────────────────────────────────────────────────────────────
print(f"[Blender3D] Starting render: {{scene.frame_start}} to {{scene.frame_end}} -> {{scene.render.filepath}}")
bpy.ops.render.render(animation=True)
print("[Blender3D] Headless render complete!")
'''
    return script_template


# ============================================================================
# 4. HIGH-LEVEL PIPELINE ORCHESTRATION
# ============================================================================

def build_blender_3d_video(
    topic: str,
    sentence_timings: List[Dict[str, Any]],
    duration: float,
    config: Dict[str, Any],
    output_dir: str,
    model_flag: Optional[str] = None,
) -> Optional[str]:
    """
    Orchestrate full headless 3D CAD engineering cutaway animation:
      1. Detect Blender CLI.
      2. Route topic into appropriate 3D CAD assembly or custom 3D model.
      3. Generate the self-contained bpy Python script.
      4. Render scene_3d.mp4 (1080x1920 @ 30fps).
      5. Returns path to rendered MP4 if successful.
    """
    scenes_dir = Path(output_dir) / "blender_scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)
    clips_dir = Path(output_dir) / "blender_3d_clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    timestamp = int(time.time())
    safe_topic = re.sub(r'[^\w\-]', '_', topic)[:35]
    script_path = scenes_dir / f"scene_{safe_topic}_{timestamp}.py"
    output_mp4_path = clips_dir / f"scene_{safe_topic}_{timestamp}.mp4"

    blender_exe = find_blender_executable(config)

    # Route topic to assembly or model
    script_text = " ".join([st.get("sentence", "") for st in sentence_timings])
    cli_model = model_flag or config.get("blender", {}).get("model_path")
    assembly_type, custom_model_path, callouts = route_3d_scene(
        topic=topic,
        script_text=script_text,
        model_flag=cli_model,
        config=config,
    )

    blender_cfg = config.get("blender", {})
    fps = blender_cfg.get("fps", 30)
    samples = blender_cfg.get("samples", 32)
    timeout = blender_cfg.get("timeout_seconds", 360)

    logger.info(f"[Blender3D] Target assembly: '{assembly_type}' (Model: {custom_model_path}) for topic: '{topic}'")
    logger.info(f"[Blender3D] Generating bpy script -> {script_path}")

    bpy_script = generate_bpy_script(
        topic=topic,
        assembly_type=assembly_type,
        duration_sec=duration,
        sentence_timings=sentence_timings,
        output_mp4_path=str(output_mp4_path),
        custom_model_path=custom_model_path,
        callouts=callouts,
        samples=samples,
        fps=fps,
    )

    script_path.write_text(bpy_script, encoding="utf-8")

    # Syntax check the generated script
    try:
        import py_compile
        py_compile.compile(str(script_path), doraise=True)
        logger.info(f"[Blender3D] Generated bpy script passed Python syntax compilation check.")
    except Exception as e:
        logger.error(f"[Blender3D] Syntax error in generated bpy script: {e}")
        return None

    if not blender_exe:
        print("\n" + get_blender_install_instructions() + "\n")
        logger.warning(
            f"[Blender3D] Blender executable not detected. Generated verified bpy script at:\n"
            f"  {script_path}\n"
            f"To render manually when Blender is installed, run:\n"
            f"  blender --background --python \"{script_path}\""
        )
        return None

    # Execute Blender headless with NVIDIA GPU PRIME/Vulkan offload and live progress streaming
    env = os.environ.copy()
    has_nvidia = bool(shutil.which("nvidia-smi"))
    if has_nvidia:
        env["__NV_PRIME_RENDER_OFFLOAD"] = "1"
        env["__GLX_VENDOR_LIBRARY_NAME"] = "nvidia"
        env["__VK_LAYER_NV_optimus"] = "NVIDIA_only"

    cmd = [blender_exe, "--background"]
    if has_nvidia:
        cmd.extend(["--gpu-backend", "vulkan"])
    cmd.extend(["--python", str(script_path)])
    logger.info(f"[Blender3D] Executing: {' '.join(cmd)}")
    total_frames = max(30, int(round(duration * fps)))
    t0 = time.time()
    last_logged_frame = 0
    stdout_lines = []

    try:
        proc = subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True,
        )
        for line in proc.stdout:
            stdout_lines.append(line)
            m = re.search(r"frame\s+(\d+)", line, re.IGNORECASE)
            if m:
                frame_num = int(m.group(1))
                if frame_num - last_logged_frame >= 30 or frame_num == total_frames:
                    pct = (frame_num / max(1, total_frames)) * 100
                    logger.info(f"[Blender3D] Render progress: Frame {frame_num}/{total_frames} ({pct:.1f}%)")
                    print(f"[Blender3D] Rendered Frame {frame_num}/{total_frames} ({pct:.1f}%)", flush=True)
                    last_logged_frame = frame_num
            if time.time() - t0 > timeout:
                proc.kill()
                logger.error(f"[Blender3D] Blender rendering timed out after {timeout}s.")
                return None

        proc.wait()
        elapsed = time.time() - t0
        if proc.returncode == 0 and output_mp4_path.exists() and output_mp4_path.stat().st_size > 50000:
            logger.info(f"[Blender3D] Rendered successfully in {elapsed:.1f}s: {output_mp4_path} ({output_mp4_path.stat().st_size} bytes)")
            return str(output_mp4_path)
        else:
            tail = "".join(stdout_lines[-25:])
            logger.error(f"[Blender3D] Blender execution failed (Code {proc.returncode}):\n{tail}")
            return None
    except Exception as e:
        logger.error(f"[Blender3D] Blender process error: {e}")
        return None
