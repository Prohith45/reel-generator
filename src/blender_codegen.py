"""
src/blender_codegen.py
======================
Phase 4: Dynamic Blender 5.0.1 Scene Code Generator + Self-Healing Validation Loop.
Generates a topic-specific `projects/<slug>/generate_scene.py` importing
`src/blender_cinematic_kit.py`, runs `--validate-only` in Blender to test-render
4 act midpoint PNGs, self-heals tracebacks via LLM up to 3 attempts, and executes
the full 1080x1920 @ 30fps render on GPU (Cycles OPTIX/CUDA or EEVEE Vulkan).
"""

import os
import re
import json
import time
import shutil
import logging
import py_compile
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

logger = logging.getLogger("blender_codegen")
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def find_blender_executable(config: Optional[Dict[str, Any]] = None) -> str:
    """Resolve Blender executable via PATH or /snap/bin/blender or /usr/bin/blender."""
    exe = shutil.which("blender")
    if exe and os.path.exists(exe):
        return str(Path(exe).resolve())
    for candidate in ["/snap/bin/blender", "/usr/bin/blender", "/usr/local/bin/blender"]:
        if os.path.isfile(candidate):
            return str(Path(candidate).resolve())
    if config:
        cfg_path = config.get("blender", {}).get("executable_path")
        if cfg_path and os.path.isfile(cfg_path):
            return str(Path(cfg_path).resolve())
    raise FileNotFoundError("Blender executable not found in PATH, /snap/bin/blender, or /usr/bin/blender.")


def build_blender_env_and_prefix(blender_exe: str) -> tuple[Dict[str, str], List[str]]:
    """Build NVIDIA PRIME offload env and headless command prefix for RTX 5050."""
    env = os.environ.copy()
    has_nvidia = bool(shutil.which("nvidia-smi"))
    if has_nvidia:
        env["__NV_PRIME_RENDER_OFFLOAD"] = "1"
        env["__GLX_VENDOR_LIBRARY_NAME"] = "nvidia"
        env["__VK_LAYER_NV_optimus"] = "NVIDIA_only"
    cmd_prefix = [blender_exe, "--background", "--python-exit-code", "1"]
    if has_nvidia:
        cmd_prefix.extend(["--gpu-backend", "vulkan"])
    return env, cmd_prefix


KIT_API_SPEC = """
AVAILABLE MODULE: `from src import blender_cinematic_kit as kit`
Functions you MUST import and use directly:
1. `kit.setup_cycles_optix(scene, samples=24, width=1080, height=1920, fps=30, output_path=None, validate_only=False) -> str`
2. `kit.apply_topic_palette(scene, world_hex, key_hex, rim_hex, accent_hex, danger_hex) -> dict`
   - Returns dict with keys: "world", "light_target", "key_light", "fill_light", "rim_light", "danger_light", "colors".
3. `kit.setup_multi_camera_rig(scene, act_frames, focal_targets=None) -> dict`
   - `act_frames`: list of 4 `(start_frame, end_frame)` tuples.
   - Creates 4 marker-bound cameras ("Act 1 Macro", "Act 2 Dive-In", "Act 3 Micro", "Act 4 Climax") with DOF.
   - Returns `{"cameras": [cam1, cam2, cam3, cam4], "targets": [t1, t2, t3, t4], "markers": [...]}`.
4. `kit.add_camera_shake(cam, start_f, end_f, intensity=0.05)`
   - Use on `rig["cameras"][3]` during Act 4 consequence/climax frames!
5. `kit.make_pbr_material(name, base_color, metallic=0.1, roughness=0.4, emission_color=None, emission_strength=0.0, alpha=1.0, transmission=0.0, ior=1.45) -> Material`
   - Supports '#RRGGBB' hex strings or RGBA tuples. Uses verified Blender 5.0 Principled BSDF sockets.
6. `kit.animate_xray_fade(obj, start_f, end_f, min_alpha=0.12, hide_at_end=False)`
   - Smoothly fades outer housing from solid -> X-ray transparent glass during Act 2 Dive-In.
7. `kit.make_volumetric_fx(name, base_hex="#FF5500", location=(0,0,0), scale=(1,1,1), density=1.4, emission_strength=6.0, start_f=1, end_f=None) -> Object`
   - Fast procedural volumetric glow/smoke/fire cube for thermal/energy/climax FX.
8. `kit.animate_rotation(obj, start_f, end_f, revolutions=2.0, axis="Z")`
9. `kit.animate_pulse_emission(mat, start_f, end_f, low=0.6, high=8.0, period_frames=16)`
10. `kit.set_bezier_interpolation(obj)`
11. `kit.validate_scene_and_render_test_frames(scene, validation_dir, act_frames) -> list`
"""


def _strip_code_fences(raw: str) -> str:
    txt = raw.strip()
    m = re.search(r"```(?:python)?\s*\n(.*?)```", txt, re.DOTALL)
    if m:
        txt = m.group(1).strip()
    else:
        txt = re.sub(r"^```(?:python)?\s*", "", txt)
        txt = re.sub(r"\s*```$", "", txt)
    # Deterministically fix common operator namespace typos from LLM output
    txt = re.sub(r"\bbpy\.ops\.wm\.primitive_", "bpy.ops.mesh.primitive_", txt)
    return txt.strip() + "\n"


def _call_codegen_llm(system_prompt: str, user_prompt: str, config: Optional[Dict[str, Any]] = None) -> str:
    cfg = config or {}
    script_cfg = cfg.get("script", {})
    api_cfg = script_cfg.get("api", {})
    api_key = (api_cfg.get("api_key") or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    model_name = api_cfg.get("model_name", "gemini-3.5-flash-lite")

    if str(script_cfg.get("llm_mode", "api")).lower() == "api" and api_key:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=api_key)
        gen_cfg = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.25,
        )
        last_err = None
        for attempt in range(4):
            try:
                resp = client.models.generate_content(
                    model=model_name,
                    contents=user_prompt,
                    config=gen_cfg,
                )
                txt = (resp.text or "").strip()
                if txt:
                    return _strip_code_fences(txt)
            except Exception as e:
                last_err = e
                logger.warning(f"[BlenderCodegen] Gemini attempt {attempt + 1}/4 error: {e}")
                time.sleep(3)
        raise RuntimeError(f"BlenderCodegen LLM failed: {last_err}")

    from openai import OpenAI
    client = OpenAI(base_url=api_cfg.get("base_url", "http://127.0.0.1:11434/v1"), api_key=api_key or "local")
    resp = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.25,
    )
    return _strip_code_fences(resp.choices[0].message.content or "")


def _generate_initial_scene_code(
    blueprint: Dict[str, Any],
    timeline: Dict[str, Any],
    config: Optional[Dict[str, Any]] = None,
) -> str:
    act_frames = [(a["start_frame"], a["end_frame"]) for a in timeline["acts"]]
    total_frames = int(timeline["total_frames"])
    fps = int(timeline.get("fps", 30))
    pal = blueprint["palette"]

    system_prompt = (
        "You are an expert Blender 5.0.1 (`bpy`) Python technical artist.\n"
        "Write a clean, self-contained, error-free Python script for Blender 5.0.1 that builds and animates "
        "a bespoke 4-Act Macro-to-Micro 3D cinematic scene for the exact topic and blueprint.\n\n"
        + KIT_API_SPEC
        + "\nSTRICT BLENDER 5.0.1 & DESIGN RULES:\n"
        "1. Output ONLY executable Python code (no prose explanations).\n"
        "2. At top of script, add PROJECT_ROOT to `sys.path`: `PROJECT_ROOT = str(Path(__file__).resolve().parents[2])` and import `from src import blender_cinematic_kit as kit`.\n"
        "3. Parse CLI arguments strictly AFTER `'--'` in `sys.argv` using:\n"
        "   ```python\n"
        "   argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []\n"
        "   parser = argparse.ArgumentParser()\n"
        "   parser.add_argument('--validate-only', action='store_true')\n"
        "   parser.add_argument('--validation-dir', default='validation_frames')\n"
        "   parser.add_argument('--output', default='render.mp4')\n"
        "   parser.add_argument('--samples', type=int, default=24)\n"
        "   args, _ = parser.parse_known_args(argv)\n"
        "   ```\n"
        "4. Always reset factory scene cleanly: `bpy.ops.wm.read_factory_settings(use_empty=True)` and `scene = bpy.context.scene`.\n"
        "5. Set `scene.frame_start = 1` and `scene.frame_end = TOTAL_FRAMES`.\n"
        "6. Call `kit.setup_cycles_optix(scene, samples=args.samples, width=1080, height=1920, fps=FPS, output_path=args.output, validate_only=args.validate_only)`.\n"
        "7. Call `pal = kit.apply_topic_palette(scene, ...)` using the exact blueprint hex palette.\n"
        "8. Call `rig = kit.setup_multi_camera_rig(scene, ACT_FRAMES, focal_targets=[(0,0,0.22), (0,0,0.12), (0,0,0.0), (0,0,0.25)])`.\n"
        "   Do NOT manually overwrite `cam.location` or `cam.rotation_euler` (the rig already animates all 4 camera cuts with TRACK_TO + DOF + push/orbit!). Only use `kit.add_camera_shake(rig['cameras'][3], ...)` for Act 4.\n"
        "9. NEVER import `src.blender_assemblies` or use legacy hardcoded grey CAD templates! Build custom topic-specific 3D objects directly using `bpy.ops.mesh.primitive_cube_add`, `bpy.ops.mesh.primitive_cylinder_add`, `bpy.ops.mesh.primitive_uv_sphere_add`, `bpy.ops.mesh.primitive_ico_sphere_add`, `bpy.ops.mesh.primitive_torus_add`, `bmesh`, modifiers, and `kit.make_pbr_material` (NEVER write `bpy.ops.wm.primitive_*`!).\n"
        "10. SPATIAL FRAMING: Keep your hero 3D assembly centered near `(0, 0, -0.15)` within X `[-1.5, 1.5]`, Y `[-1.5, 1.5]`, Z `[-1.2, 0.9]` so the top `y=0..400px` area of the 1080x1920 frame stays unobstructed for English subtitles!\n"
        "11. 4-ACT STORYTELLING IN 3D:\n"
        "    - Act 1 (Macro): Place a real-world environment surface/prop (e.g., desk/charger/arm/housing) around the closed everyday object.\n"
        "    - Act 2 (Dive-In): Call `kit.animate_xray_fade(outer_shell, act2_start, act2_end, min_alpha=0.14)` cleanly so camera pushes right into the internal components.\n"
        "    - Act 3 (Micro): Animate internal elements (moving ions/electrons/waves/pistons/coils/particles), keyframe emissive energy pulses (`kit.animate_pulse_emission`) and `pal['accent']`/`pal['danger']` lighting intensity!\n"
        "    - Act 4 (Climax): Show real-world consequence/payoff (e.g., swelling shell via `scale` keyframes, thermal glow/venting via `kit.make_volumetric_fx`, thrust/speed ramp) AND call `kit.add_camera_shake(rig['cameras'][3], act4_start + 5, min(act4_end - 2, act4_start + 45), intensity=0.055)`!\n"
        "12. BLENDER 5.0 SAFETY: Avoid `bpy.ops.mesh.primitive_*` without explicit size/radius params; NEVER use `ShaderNodeBsdfPrincipled` `'Specular'` (it's `'Specular IOR Level'`) or `'Emission'` (use `'Emission Color'`), prefer `kit.make_pbr_material`; ALWAYS call `obj.keyframe_insert(data_path=..., frame=...)` AFTER setting values; NEVER pass `mesh.vertices` invalid kwargs. On `bmesh.ops`, call `bm.free()`. Wrap modifier lookups cleanly.\n"
        "13. At bottom:\n"
        "    if args.validate_only:\n"
        "        kit.validate_scene_and_render_test_frames(scene, args.validation_dir, ACT_FRAMES)\n"
        "    else:\n"
        "        bpy.ops.render.render(animation=True)\n"
    )

    user_prompt = (
        f"TOPIC: {blueprint['topic']}\n"
        f"TITLE: {blueprint.get('title_hook', blueprint['topic'])}\n"
        f"TOTAL_FRAMES: {total_frames} (FPS={fps})\n"
        f"ACT_FRAMES: {act_frames}\n"
        f"PALETTE: {json.dumps(pal)}\n\n"
        f"4-ACT DIRECTOR BLUEPRINT:\n{json.dumps(blueprint['acts'], indent=2)}\n\n"
        f"Write the complete Blender 5.0.1 `generate_scene.py` script now."
    )
    return _call_codegen_llm(system_prompt, user_prompt, config=config)


def _heal_scene_code(
    broken_code: str,
    error_trace: str,
    blueprint: Dict[str, Any],
    timeline: Dict[str, Any],
    config: Optional[Dict[str, Any]] = None,
) -> str:
    system_prompt = (
        "You are debugging a Blender 5.0.1 (`bpy`) Python script that failed validation.\n"
        "Fix ONLY the cause of the error while preserving the 4-Act visual storytelling, "
        "`src.blender_cinematic_kit` calls, CLI arguments (`--validate-only`, `--validation-dir`, `--output`, `--samples`), "
        "and `kit.validate_scene_and_render_test_frames(...)`.\n"
        + KIT_API_SPEC
        + "\nReturn ONLY the complete fixed Python script (no explanations)."
    )
    user_prompt = (
        f"TOPIC: {blueprint['topic']}\n"
        f"ACT_FRAMES: {[(a['start_frame'], a['end_frame']) for a in timeline['acts']]}\n"
        f"ERROR TRACEBACK:\n{error_trace[-3000:]}\n\n"
        f"BROKEN SCRIPT:\n```python\n{broken_code}\n```\n\n"
        "Return the complete fixed Python script:"
    )
    return _call_codegen_llm(system_prompt, user_prompt, config=config)


def generate_and_render_blender_scene(
    blueprint: Dict[str, Any],
    timeline: Dict[str, Any],
    project_dir: Path,
    samples: int = 24,
    config: Optional[Dict[str, Any]] = None,
    force_regen: bool = True,
) -> Path:
    """
    Phase 4 Pipeline:
      1. Generate `projects/<slug>/generate_scene.py` via LLM.
      2. Self-healing `--validate-only` loop (up to 3 attempts) verifying compilation,
         4 marker-bound cameras, and 4 low-res act midpoint PNGs.
      3. Render full 1080x1920 @ 30fps video to `projects/<slug>/renders/<slug>_raw_3d.mp4`.
    """
    slug = blueprint["slug"]
    scene_script = project_dir / "generate_scene.py"
    validation_dir = project_dir / "validation_frames"
    renders_dir = project_dir / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)
    raw_mp4 = renders_dir / f"{slug}_raw_3d.mp4"

    blender_exe = find_blender_executable(config)
    env, cmd_prefix = build_blender_env_and_prefix(blender_exe)

    if force_regen or not scene_script.exists():
        logger.info(f"[BlenderCodegen] Generating bespoke 4-Act scene script -> {scene_script}")
        code = _generate_initial_scene_code(blueprint, timeline, config=config)
        scene_script.write_text(code, encoding="utf-8")

    # ── Self-Healing Validation Loop (up to 3 attempts) ──
    max_attempts = 3
    validated = False
    for attempt in range(1, max_attempts + 1):
        logger.info(f"[BlenderCodegen] Validation attempt {attempt}/{max_attempts}...")
        try:
            py_compile.compile(str(scene_script), doraise=True)
        except Exception as syn_err:
            err_msg = f"Python syntax check failed: {syn_err}"
            logger.warning(f"[BlenderCodegen] {err_msg}")
            if attempt < max_attempts:
                fixed = _heal_scene_code(scene_script.read_text(encoding="utf-8"), err_msg, blueprint, timeline, config=config)
                scene_script.write_text(fixed, encoding="utf-8")
                continue
            raise RuntimeError(err_msg)

        # Clean previous validation PNGs
        if validation_dir.exists():
            shutil.rmtree(validation_dir, ignore_errors=True)
        validation_dir.mkdir(parents=True, exist_ok=True)

        val_cmd = cmd_prefix + [
            "--python", str(scene_script),
            "--",
            "--validate-only",
            "--validation-dir", str(validation_dir),
            "--output", str(raw_mp4),
            "--samples", str(samples),
        ]
        res = subprocess.run(val_cmd, env=env, cwd=str(PROJECT_ROOT), capture_output=True, text=True, timeout=240)
        combined_out = (res.stdout or "") + "\n" + (res.stderr or "")
        act_pngs = sorted(validation_dir.glob("act_*_mid.png"))
        has_tb = "Traceback (most recent call last):" in combined_out

        if res.returncode == 0 and not has_tb and "VALIDATION_PASSED" in combined_out and len(act_pngs) >= 4 and all(p.stat().st_size > 0 for p in act_pngs):
            logger.info(f"[BlenderCodegen] Validation PASSED on attempt {attempt} ({len(act_pngs)} act frames verified).")
            validated = True
            break

        logger.warning(f"[BlenderCodegen] Validation failed on attempt {attempt} (rc={res.returncode}).")
        if attempt < max_attempts:
            cur_code = scene_script.read_text(encoding="utf-8")
            fixed = _heal_scene_code(cur_code, combined_out[-3000:], blueprint, timeline, config=config)
            scene_script.write_text(fixed, encoding="utf-8")
        else:
            raise RuntimeError(f"Blender scene validation failed after {max_attempts} attempts:\n{combined_out[-1500:]}")

    if not validated:
        raise RuntimeError("Validation did not complete.")

    # ── Full 1080x1920 @ 30fps Render ──
    total_frames = int(timeline["total_frames"])
    render_cmd = cmd_prefix + [
        "--python", str(scene_script),
        "--",
        "--output", str(raw_mp4),
        "--samples", str(samples),
    ]
    logger.info(f"[BlenderCodegen] Starting full 1080x1920 render ({total_frames} frames, samples={samples}) -> {raw_mp4}")

    timeout_sec = int((config or {}).get("blender", {}).get("timeout_seconds", 1800))
    t0 = time.time()
    last_logged = 0
    stdout_tail: List[str] = []

    proc = subprocess.Popen(
        render_cmd,
        env=env,
        cwd=str(PROJECT_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        stdout_tail.append(line)
        if len(stdout_tail) > 50:
            stdout_tail.pop(0)
        m = re.search(r"(?:Fra:|frame\s+)(\d+)", line, re.IGNORECASE)
        if m:
            fnum = int(m.group(1))
            if fnum - last_logged >= 60 or fnum >= total_frames:
                pct = min(100.0, (fnum / max(1, total_frames)) * 100.0)
                logger.info(f"[Blender3D] Render progress: Frame {fnum}/{total_frames} ({pct:.1f}%)")
                print(f"[Blender3D] Rendered Frame {fnum}/{total_frames} ({pct:.1f}%)", flush=True)
                last_logged = fnum
        if time.time() - t0 > timeout_sec:
            proc.kill()
            raise TimeoutError(f"Blender render exceeded {timeout_sec}s timeout.")

    rc = proc.wait()
    if rc != 0 or not raw_mp4.exists() or raw_mp4.stat().st_size < 50000:
        raise RuntimeError(f"Full Blender render failed (rc={rc}):\n{''.join(stdout_tail)}")

    elapsed = time.time() - t0
    logger.info(f"[BlenderCodegen] Full render completed in {elapsed:.1f}s -> {raw_mp4} ({raw_mp4.stat().st_size} bytes)")
    return raw_mp4
