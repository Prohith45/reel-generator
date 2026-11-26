# Ubuntu 26.04 Linux Migration Changelog

Summary of all changes made to port the Reel Generator repository from Windows 11 to Ubuntu 26.04 Linux (`zsh`, Python `3.12`, NVIDIA RTX 5050 Laptop GPU).

---

## 1. Environments & System Tooling
- Created Python `3.12` main virtual environment at `./venv` with PyTorch `2.11.0+cu128` (`CUDA: True`, `NVIDIA GeForce RTX 5050 Laptop GPU`), updated `requirements.txt`, `httpx`, `beautifulsoup4`, and `playwright` + Chromium.
- Created isolated `tools/earshot/.venv` on Python `3.12` (CPU `torch` + editable `tools/earshot`) to avoid dependency conflicts with `./venv`.
- Verified/installed Ubuntu packages: `espeak-ng`, `libsndfile1`, `fonts-liberation`, `fonts-dejavu-core`, `curl`, `jq`, `/usr/bin/ffmpeg` (`h264_nvenc`), and `/usr/bin/blender` (`5.0.1`).
- Installed global Node CLIs: `hyperframes` (`0.9.98`), `agent-browser` (`0.45.0` + Chrome `158.0.8127.88`), and `chrome-devtools-mcp`.
- Registered `"chrome-devtools"` (`npx -y chrome-devtools-mcp@latest`) in `~/.gemini/antigravity-cli/mcp_config.json`.

## 2. Unified Linux CLI (`./reel` & `src/cli.py`)
- Added [src/cli.py](file:///home/rohith/Downloads/reel/src/cli.py) and executable [reel](file:///home/rohith/Downloads/reel/reel) (`chmod +x ./reel`) exposing:
  - `./reel doctor`
  - `./reel p1` (Pipeline 1 — Oggy & Diagram Reels)
  - `./reel p2` (Pipeline 2 — Style A 2.5D & Style B Blender 3D)
  - `./reel build <slug> [--force]`
  - `./reel upload <video_path> --platform <youtube|instagram|both> [--dry-run]`
  - `./reel verify-auth`
- Fixed Kokoro non-English CLI language routing (`es`, `fr`, `hi`, `it`, `ja`, `zh`, `pt`) and added `--script-file` support in [main.py](file:///home/rohith/Downloads/reel/main.py).

## 3. Search Replacement (Legacy Scraper → Local SearXNG + Gemini Grounding)
- Added [docker/searxng/docker-compose.yml](file:///home/rohith/Downloads/reel/docker/searxng/docker-compose.yml) (`127.0.0.1:8888:8080`, `DAC_OVERRIDE` capability, `:rw` config mount) and [docker/searxng/settings.yml](file:///home/rohith/Downloads/reel/docker/searxng/settings.yml) (`formats: [html, json]`, `limiter: false`, explicit image engines enabled, gitignored).
- Added [src/search_engine.py](file:///home/rohith/Downloads/reel/src/search_engine.py) (`search_web`, `search_images`) with SearXNG Tier 1 and Gemini Search Grounding (`google-genai`) Tier 2 fallback.
- Removed legacy web-scraping packages and old headless drivers from [src/image_engine.py](file:///home/rohith/Downloads/reel/src/image_engine.py), [config.yaml](file:///home/rohith/Downloads/reel/config.yaml), and [requirements.txt](file:///home/rohith/Downloads/reel/requirements.txt).

## 4. Browser Automation & Playwright Frame Fallback
- Added [src/browser_engine.py](file:///home/rohith/Downloads/reel/src/browser_engine.py) (`capture_web_proof`, `inspect_page_elements`) using `agent-browser` (`--args --no-sandbox` for Ubuntu AppArmor) with Playwright Chromium fallback.
- Updated [src/hyperframes_engine.py](file:///home/rohith/Downloads/reel/src/hyperframes_engine.py) to use `_render_via_playwright_fallback` cleanly, and updated [src/style_a_studio.py](file:///home/rohith/Downloads/reel/src/style_a_studio.py) plus `projects/*/build_reel.py` (`style_a_smoke_test`, `qr_code_magic`, `cpu_ram_fetch`).

## 5. POSIX, Font, Audio & NVENC Fixes
- Changed list-based `subprocess.run(..., shell=True)` calls to `shell=False` and configured Chromium to use `--use-gl=angle --use-angle=vulkan --enable-webgl --disable-dev-shm-usage --no-sandbox`.
- Fixed `earshot` Python binary lookup in [src/sfx_engine.py](file:///home/rohith/Downloads/reel/src/sfx_engine.py) to use `tools/earshot/.venv/bin/python` on POSIX.
- Updated [src/subtitle_engine.py](file:///home/rohith/Downloads/reel/src/subtitle_engine.py) and [src/video_engine.py](file:///home/rohith/Downloads/reel/src/video_engine.py) to load `LiberationSans-Bold.ttf` and `DejaVuSans-Bold.ttf` cleanly on Linux.
- Updated `is_nvenc_available()` in [src/video_engine.py](file:///home/rohith/Downloads/reel/src/video_engine.py) to run a real 1-frame `h264_nvenc` probe and redirect MoviePy submodules to `/usr/bin/ffmpeg` when `imageio-ffmpeg` requires a newer driver API (`13.1` vs host `13.0`).
- Updated Blender discovery in [src/blender_3d_engine.py](file:///home/rohith/Downloads/reel/src/blender_3d_engine.py) and [config.yaml](file:///home/rohith/Downloads/reel/config.yaml) to `/usr/bin/blender`, and fixed hardcoded repo paths in [scripts/verify_beat7_proof.py](file:///home/rohith/Downloads/reel/scripts/verify_beat7_proof.py), [scripts/audit_staged.py](file:///home/rohith/Downloads/reel/scripts/audit_staged.py), and [projects/qr_code_magic/verify_render.py](file:///home/rohith/Downloads/reel/projects/qr_code_magic/verify_render.py).
- Rebuilt procedural `earshot` SFX WAVs (`assets/sfx_cache/*.wav`) and [assets/music/style_a_tech_bed.wav](file:///home/rohith/Downloads/reel/assets/music/style_a_tech_bed.wav).

## 6. TTS Routing, Isolated Indic Venv & YouTube Upload Auth
- Created isolated Python `3.12` venv at `tools/indic_tts/.venv` (`torch 2.11.0+cu128`, `torchaudio 2.11.0+cu128`, `parler_tts 0.2.2`) with worker [tools/indic_tts/synth.py](file:///home/rohith/Downloads/reel/tools/indic_tts/synth.py).
- Removed obsolete ONNX/VITS TTS branches and enforced `resolve_tts_engine` in [src/tts.py](file:///home/rohith/Downloads/reel/src/tts.py): Kokoro CUDA for EN/universal languages, and `--tts api` (Gnani Vachana `timbre-v3.0`) or `--tts local` (`tools/indic_tts/.venv`) for Telugu (`--lang te`).
- Disabled subtitle rendering and compositing completely for Telugu (`--lang te`) in [main.py](file:///home/rohith/Downloads/reel/main.py), [src/video_engine.py](file:///home/rohith/Downloads/reel/src/video_engine.py), and [src/subtitle_engine.py](file:///home/rohith/Downloads/reel/src/subtitle_engine.py) (voice-only mode).
- Updated YouTube OAuth2 verification in [youtube_uploader.py](file:///home/rohith/Downloads/reel/youtube_uploader.py) and [src/cli.py](file:///home/rohith/Downloads/reel/src/cli.py) (`verify_youtube_upload_auth`) to verify token refresh and `youtube.upload` scope without false-alarm `channels?mine=true` 403 errors.
