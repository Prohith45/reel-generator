#!/usr/bin/env python3
"""
Unified Ubuntu Linux CLI wrapper (`./reel`) for the Reel Generator repository.
Wraps existing pipelines, TTS backends, Style A/B builders, and upload automation.
"""

import os
import sys
import json
import shutil
import argparse
import subprocess
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:
    pass


def _cmd_doctor(_args: argparse.Namespace) -> int:
    """Check system dependencies, GPU/NVENC, SearXNG, Node CLIs, Blender, TTS, and auth."""
    print("=" * 64)
    print("REEL GENERATOR — SYSTEM & PIPELINE DOCTOR")
    print("=" * 64)

    # 1. Python & PyTorch CUDA
    print(f"Python:         {sys.version.split()[0]} ({sys.executable})")
    try:
        import torch
        cuda_ok = torch.cuda.is_available()
        gpu_name = torch.cuda.get_device_name(0) if cuda_ok else "NONE"
        print(f"PyTorch CUDA:   {torch.__version__} | cuda={cuda_ok} | gpu={gpu_name}")
    except Exception as e:
        print(f"PyTorch CUDA:   FAIL ({e})")

    # 2. FFmpeg NVENC
    from src.video_engine import is_nvenc_available
    nvenc_ok = is_nvenc_available()
    print(f"FFmpeg NVENC:   {'PASS' if nvenc_ok else 'FAIL'} (exe={os.environ.get('IMAGEIO_FFMPEG_EXE') or shutil.which('ffmpeg')})")

    # 3. espeak-ng
    espeak = shutil.which("espeak-ng")
    print(f"espeak-ng:      {'PASS (' + espeak + ')' if espeak else 'MISSING'}")

    # 4. SearXNG (127.0.0.1:8888 web + images)
    from src.search_engine import _query_searxng
    web_res = _query_searxng("stepper motor", categories="general", max_results=3, timeout=5.0)
    img_res = _query_searxng("stepper motor diagram", categories="images", max_results=3, timeout=5.0)
    print(f"SearXNG Web:    {'PASS (' + str(len(web_res)) + ' results)' if web_res else 'FAIL/UNREACHABLE'}")
    print(f"SearXNG Images: {'PASS (' + str(len(img_res)) + ' results)' if img_res else 'FAIL/UNREACHABLE'}")

    # 5. Node CLIs & Earshot & Blender
    for tool in ["hyperframes", "agent-browser", "blender"]:
        p = shutil.which(tool)
        print(f"{tool + ':':<16}{'PASS (' + p + ')' if p else 'MISSING'}")

    earshot_py = PROJECT_ROOT / "tools" / "earshot" / ".venv" / "bin" / "python"
    print(f"earshot venv:   {'PASS (' + str(earshot_py) + ')' if earshot_py.exists() else 'MISSING'}")

    # 6. TTS Backends
    try:
        import kokoro  # noqa: F401
        kokoro_status = "INSTALLED"
    except Exception as e:
        kokoro_status = f"MISSING ({e})"

    indic_py = PROJECT_ROOT / "tools" / "indic_tts" / ".venv" / "bin" / "python"
    if indic_py.exists():
        try:
            chk = subprocess.run(
                [str(indic_py), "-c", "import parler_tts; print('OK')"],
                capture_output=True,
                text=True,
                timeout=20,
                shell=False,
            )
            if chk.returncode == 0:
                indic_status = f"READY ({indic_py})"
            else:
                indic_status = f"BROKEN ({(chk.stderr or '').strip()[:120]})"
        except Exception as e:
            indic_status = f"CHECK FAILED ({e})"
    else:
        indic_status = f"MISSING ({indic_py})"

    gnani_api_set = bool((os.getenv("GNANI_API_KEY") or "").strip().strip('"'))
    gnani_acc_set = bool((os.getenv("GNANI_ACCESS_KEY") or "").strip().strip('"'))
    hf_token_set = bool(
        (os.getenv("HF_TOKEN") or "").strip()
        or (os.getenv("HUGGING_FACE_HUB_TOKEN") or "").strip()
        or (Path.home() / ".cache" / "huggingface" / "token").exists()
    )
    print(f"TTS Kokoro:     {kokoro_status}")
    print(f"TTS Indic:      {indic_status} | hf_token={'SET' if hf_token_set else 'MISSING'}")
    print(f"TTS Gnani API:  {'CONFIGURED' if (gnani_api_set or gnani_acc_set) else 'MISSING_KEYS (.env)'}")

    # 7. Auth status summary
    from youtube_uploader import resolve_client_secret_path, TOKEN_JSON_PATH
    from instagram_uploader import SESSION_FILE
    yt_secret = resolve_client_secret_path()
    yt_token = TOKEN_JSON_PATH.exists()
    ig_user = bool((os.getenv("INSTAGRAM_USERNAME") or "").strip())
    ig_sess = SESSION_FILE.exists()
    print(f"YouTube Auth:   secret={bool(yt_secret)} | token.json={yt_token} | env_refresh={bool(os.getenv('YOUTUBE_REFRESH_TOKEN'))}")
    print(f"Instagram Auth: username={ig_user} | session.json={ig_sess} | graph_token={bool(os.getenv('INSTAGRAM_ACCESS_TOKEN'))}")
    print("=" * 64)
    return 0


def _run_upload(
    video_path: str,
    platform: str,
    topic: str = "",
    privacy: str = "private",
    dry_run: bool = False,
) -> int:
    target = platform.lower().strip()
    if target == "none":
        print("[Upload] Skipped (--upload none).")
        return 0

    exit_code = 0
    if target in ("youtube", "both"):
        from youtube_uploader import upload_to_youtube
        res = upload_to_youtube(
            video_path=video_path,
            topic=topic or Path(video_path).stem,
            privacy_status=privacy,
            dry_run=dry_run,
        )
        print(f"[YouTube] success={res.get('success')} url={res.get('url')} error={res.get('error')}")
        if not res.get("success"):
            exit_code = 1

    if target in ("instagram", "both"):
        from instagram_uploader import upload_to_instagram
        res = upload_to_instagram(
            video_path=video_path,
            topic=topic or Path(video_path).stem,
            dry_run=dry_run,
        )
        print(f"[Instagram] success={res.get('success')} skipped={res.get('skipped', False)} url={res.get('url')} error={res.get('error')}")
        if not res.get("success") and not res.get("skipped"):
            exit_code = 1

    return exit_code


def _cmd_p1(args: argparse.Namespace) -> int:
    from src.tts import resolve_tts_engine
    try:
        resolved_tts = resolve_tts_engine(args.lang, args.tts)
    except ValueError as ve:
        print(f"[ERROR] {ve}", file=sys.stderr)
        return 1

    from main import load_config, generate_single_video

    config = load_config()
    llm_mode = "api" if args.llm in ("gemini", "api") else "local"
    config.setdefault("script", {})["llm_mode"] = llm_mode
    config.setdefault("video", {})["visual_mode"] = args.visuals
    config.setdefault("broll", {})["enabled"] = (args.visuals == "hybrid")

    cli_args = argparse.Namespace(
        topic=args.topic,
        duration=args.duration,
        content_type="educational",
        audience="common",
        animation_style="none",
        subtitle_style="fade_up",
        tts=resolved_tts,
        speaker=args.speaker,
        voice_id=args.speaker,
        language=args.lang,
        lang=args.lang,
        overlay=args.overlay,
        intro=args.intro,
        llm=llm_mode,
        visuals=args.visuals,
        model=None,
        script_file=args.script_file,
        non_interactive=True,
    )

    video_path = generate_single_video(config, cli_args=cli_args)
    if not video_path or not Path(video_path).exists():
        print(f"[FATAL] Pipeline 1 failed for topic '{args.topic}'")
        return 1

    print(f"OUTPUT_VIDEO_PATH={video_path}")
    return _run_upload(video_path, args.upload, topic=args.topic, privacy=args.privacy, dry_run=args.dry_run)


def _cmd_build(args: argparse.Namespace) -> int:
    build_script = PROJECT_ROOT / "projects" / args.slug / "build_reel.py"
    if not build_script.exists():
        print(f"[FATAL] Project builder not found: {build_script}")
        return 1
    cmd = [sys.executable, str(build_script)]
    if args.force:
        cmd.append("--force")
    res = subprocess.run(cmd, cwd=str(PROJECT_ROOT), shell=False)
    return res.returncode


def _cmd_p2(args: argparse.Namespace) -> int:
    from src.tts import resolve_tts_engine
    try:
        resolved_tts = resolve_tts_engine(args.lang, args.tts)
    except ValueError as ve:
        print(f"[ERROR] {ve}", file=sys.stderr)
        return 1

    if args.style == "a":
        if args.slug:
            proj_dir = PROJECT_ROOT / "projects" / args.slug
            build_script = proj_dir / "build_reel.py"
            if build_script.exists():
                if args.build:
                    rc = _cmd_build(argparse.Namespace(slug=args.slug, force=args.force))
                    if rc != 0:
                        return rc
                    out_mp4 = proj_dir / "renders" / f"{args.slug}_final.mp4"
                    if out_mp4.exists():
                        print(f"OUTPUT_VIDEO_PATH={out_mp4}")
                        return _run_upload(str(out_mp4), args.upload, topic=args.topic or args.slug, privacy=args.privacy, dry_run=args.dry_run)
                    return 1
                else:
                    print(f"[Style A] Existing project ready at {proj_dir} (pass --build to render).")
                    return 0

        # Use existing motion_25d pipeline for new Style A topic runs
        from main import load_config, generate_single_video
        config = load_config()
        config.setdefault("video", {})["visual_mode"] = "motion_25d"
        config.setdefault("broll", {})["enabled"] = False
        config["use_oggy_intro"] = False
        cli_args = argparse.Namespace(
            topic=args.topic,
            duration=args.duration,
            content_type="educational",
            audience="common",
            animation_style="none",
            subtitle_style="fade_up",
            tts=resolved_tts,
            speaker=args.speaker,
            voice_id=args.speaker,
            language=args.lang,
            lang=args.lang,
            overlay="none",
            intro="0",
            llm="api",
            visuals="motion_25d",
            model=None,
            script_file=args.script_file,
            non_interactive=True,
        )
        video_path = generate_single_video(config, cli_args=cli_args)
        if not video_path or not Path(video_path).exists():
            print(f"[FATAL] Pipeline 2 Style A failed for topic '{args.topic}'")
            return 1
        print(f"OUTPUT_VIDEO_PATH={video_path}")
        return _run_upload(video_path, args.upload, topic=args.topic, privacy=args.privacy, dry_run=args.dry_run)

    # Style B: Blender 3D CAD
    from main import load_config, generate_single_video
    config = load_config()
    config.setdefault("video", {})["visual_mode"] = "blender_3d"
    config.setdefault("broll", {})["enabled"] = False
    config["use_oggy_intro"] = False
    if args.samples:
        config.setdefault("blender", {})["samples"] = args.samples
    cli_args = argparse.Namespace(
        topic=args.topic,
        duration=args.duration,
        content_type="educational",
        audience="common",
        animation_style="none",
        subtitle_style="fade_up",
        tts=resolved_tts,
        speaker=args.speaker,
        voice_id=args.speaker,
        language=args.lang,
        lang=args.lang,
        overlay="none",
        intro="0",
        llm="api",
        visuals="blender_3d",
        model=args.model,
        script_file=args.script_file,
        non_interactive=True,
    )
    video_path = generate_single_video(config, cli_args=cli_args)
    if not video_path or not Path(video_path).exists():
        print(f"[FATAL] Pipeline 2 Style B (Blender 3D) failed for topic '{args.topic}'")
        return 1
    print(f"OUTPUT_VIDEO_PATH={video_path}")
    return _run_upload(video_path, args.upload, topic=args.topic, privacy=args.privacy, dry_run=args.dry_run)


def _cmd_upload(args: argparse.Namespace) -> int:
    return _run_upload(
        video_path=args.video_path,
        platform=args.platform,
        topic=args.topic or "",
        privacy=args.privacy,
        dry_run=args.dry_run,
    )


def _cmd_verify_auth(_args: argparse.Namespace) -> int:
    print("=" * 64)
    print("REEL GENERATOR — AUTH & TOKEN VERIFICATION (READ-ONLY)")
    print("=" * 64)

    # 1. YouTube OAuth2 verification (non-interactive)
    yt_ok = False
    try:
        from youtube_uploader import (
            resolve_client_secret_path,
            TOKEN_JSON_PATH,
            verify_youtube_upload_auth,
        )
        secret = resolve_client_secret_path()
        print(f"[YouTube] client_secret: {secret if secret else 'MISSING'}")
        print(f"[YouTube] token.json:    {TOKEN_JSON_PATH if TOKEN_JSON_PATH.exists() else 'MISSING (using .env)'}")
        info = verify_youtube_upload_auth()
        if info.get("valid") and info.get("upload_scope_active"):
            print("YouTube Upload Auth: VALID (upload scope active)")
            yt_ok = True
        else:
            print(f"[YouTube] AUTH FAILED:   token invalid or missing youtube.upload scope ({info})")
    except Exception as e:
        print(f"[YouTube] AUTH FAILED:   {e}")

    # 2. Instagram verification (Instagrapi session / credentials + Graph API check, no posting)
    ig_ok = False
    try:
        from instagram_uploader import SESSION_FILE
        ig_user = (os.getenv("INSTAGRAM_USERNAME") or "").strip()
        ig_pass = (os.getenv("INSTAGRAM_PASSWORD") or "").strip()
        ig_token = (os.getenv("INSTAGRAM_ACCESS_TOKEN") or "").strip()
        print(f"[Instagram] username:    {ig_user if ig_user else 'MISSING'}")
        print(f"[Instagram] password:    {'SET' if ig_pass else 'MISSING'}")
        print(f"[Instagram] session.json:{'EXISTS (' + str(SESSION_FILE) + ')' if SESSION_FILE.exists() else 'MISSING'}")
        print(f"[Instagram] graph_token: {'SET' if ig_token else 'NOT SET'}")
        if SESSION_FILE.exists():
            try:
                from instagrapi import Client
                cl = Client()
                cl.load_settings(str(SESSION_FILE))
                cl.get_timeline_feed()
                print("[Instagram] session:     VALID (get_timeline_feed OK)")
                ig_ok = True
            except Exception as sess_err:
                print(f"[Instagram] session:     INVALID/EXPIRED ({sess_err})")
        elif ig_user and ig_pass:
            print("[Instagram] credentials: SET (no cached session.json; fresh login needed on first run)")
    except Exception as e:
        print(f"[Instagram] AUTH ERROR:  {e}")

    print("=" * 64)
    return 0 if yt_ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(prog="reel", description="Unified Reel Generator CLI (Ubuntu Linux)")
    sub = parser.add_subparsers(dest="command", required=True)

    # doctor
    p_doc = sub.add_parser("doctor", help="Check system, GPU, SearXNG, TTS, and auth status")
    p_doc.set_defaults(func=_cmd_doctor)

    # p1
    p_p1 = sub.add_parser("p1", help="Run Pipeline 1 (Oggy & Diagram Reels)")
    p_p1.add_argument("--topic", required=True)
    p_p1.add_argument("--lang", default="en")
    p_p1.add_argument(
        "--tts",
        default=None,
        choices=["api", "local", "kokoro"],
        help="TTS engine: kokoro (non-Telugu default), api (Gnani default for Telugu), local (Indic TTS for Telugu)",
    )
    p_p1.add_argument("--speaker", default=None)
    p_p1.add_argument("--duration", type=int, default=30)
    p_p1.add_argument("--visuals", default="hybrid", choices=["images", "hybrid", "hyperframes", "hyperframes_full"])
    p_p1.add_argument("--overlay", default="4")
    p_p1.add_argument("--intro", default="1")
    p_p1.add_argument("--llm", default="gemini", choices=["gemini", "api", "local"])
    p_p1.add_argument("--script-file", default=None)
    p_p1.add_argument("--upload", default="none", choices=["none", "youtube", "instagram", "both"])
    p_p1.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    p_p1.add_argument("--dry-run", action="store_true")
    p_p1.set_defaults(func=_cmd_p1)

    # p2
    p_p2 = sub.add_parser("p2", help="Run Pipeline 2 (Style A 2.5D or Style B Blender 3D)")
    p_p2.add_argument("--style", required=True, choices=["a", "b"])
    p_p2.add_argument("--topic", required=True)
    p_p2.add_argument("--slug", default=None)
    p_p2.add_argument("--lang", default="en")
    p_p2.add_argument(
        "--tts",
        default=None,
        choices=["api", "local", "kokoro"],
        help="TTS engine: kokoro (non-Telugu default), api (Gnani default for Telugu), local (Indic TTS for Telugu)",
    )
    p_p2.add_argument("--speaker", default=None)
    p_p2.add_argument("--duration", type=int, default=15)
    p_p2.add_argument("--model", default=None)
    p_p2.add_argument("--samples", type=int, default=None)
    p_p2.add_argument("--script-file", default=None)
    p_p2.add_argument("--build", action="store_true")
    p_p2.add_argument("--force", action="store_true")
    p_p2.add_argument("--upload", default="none", choices=["none", "youtube", "instagram", "both"])
    p_p2.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    p_p2.add_argument("--dry-run", action="store_true")
    p_p2.set_defaults(func=_cmd_p2)

    # build
    p_bld = sub.add_parser("build", help="Build an existing projects/<slug>/build_reel.py")
    p_bld.add_argument("slug")
    p_bld.add_argument("--force", action="store_true")
    p_bld.set_defaults(func=_cmd_build)

    # upload
    p_up = sub.add_parser("upload", help="Upload an existing MP4 to YouTube / Instagram")
    p_up.add_argument("video_path")
    p_up.add_argument("--platform", required=True, choices=["youtube", "instagram", "both"])
    p_up.add_argument("--topic", default="")
    p_up.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    p_up.add_argument("--dry-run", action="store_true")
    p_up.set_defaults(func=_cmd_upload)

    # verify-auth
    p_auth = sub.add_parser("verify-auth", help="Verify YouTube & Instagram credentials without posting")
    p_auth.set_defaults(func=_cmd_verify_auth)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
