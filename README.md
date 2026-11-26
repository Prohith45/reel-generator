<div align="center">

# AI Reel Generator (Ubuntu 26.04 Linux Studio)

### Autonomous End-to-End 9:16 Vertical Video Production & Publishing Engine

[![OS](https://img.shields.io/badge/OS-Ubuntu%2026.04%20Linux-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![CUDA](https://img.shields.io/badge/PyTorch-2.11.0%2Bcu128-76B900?style=for-the-badge&logo=nvidia&logoColor=white)](https://developer.nvidia.com/cuda-toolkit)
[![Search](https://img.shields.io/badge/Search-SearXNG%20Docker-3050FF?style=for-the-badge&logo=docker&logoColor=white)](docker/searxng/docker-compose.yml)
[![Encoding](https://img.shields.io/badge/FFmpeg-h264__nvenc-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](src/video_engine.py)

**Turn a topic prompt into a 1080x1920 vertical reel on Ubuntu Linux using Gemini / local GGUF scripting, CUDA-accelerated Kokoro TTS, local SearXNG search, HyperFrames or Blender 3D rendering, `earshot` procedural SFX, and YouTube/Instagram upload automation.**

</div>

---

## 1. System Requirements & Ubuntu 26.04 Setup

> [!IMPORTANT]
> Always use `./venv/bin/python` (Python `3.12`) or the `./reel` wrapper. Do **not** run bare system `python` if it defaults to `3.14+`, and keep `tools/earshot/.venv` isolated from `./venv`.

### Hardware & OS Baseline
- **OS:** Ubuntu 26.04 Linux (`zsh` / POSIX paths)
- **GPU:** NVIDIA RTX 5050 Laptop GPU (CUDA `12.8` wheels via PyTorch `2.11.0+cu128`, system `/usr/bin/ffmpeg` with `h264_nvenc`)
- **Docker:** Docker Engine + Docker Compose v2 (for local SearXNG)

### 1. System Packages
```zsh
sudo apt update && sudo apt install -y \
  espeak-ng libsndfile1 fonts-liberation fonts-dejavu-core curl jq ffmpeg blender
```

### 2. Python 3.12 Environments (`./venv` & `tools/earshot/.venv`)
```zsh
# Main virtual environment (Python 3.12 + PyTorch cu128)
python3.12 -m venv venv
./venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir \
  torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir --prefer-binary -r requirements.txt
./venv/bin/playwright install chromium
sudo ./venv/bin/playwright install-deps chromium

# Isolated earshot SFX environment (CPU torch)
python3.12 -m venv tools/earshot/.venv
./tools/earshot/.venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./tools/earshot/.venv/bin/pip install --no-cache-dir \
  torch --index-url https://download.pytorch.org/whl/cpu
TMPDIR=/var/tmp ./tools/earshot/.venv/bin/pip install --no-cache-dir -e tools/earshot

# Isolated Indic-Parler-TTS environment (Python 3.12 CUDA, isolated from ./venv)
python3.12 -m venv tools/indic_tts/.venv
./tools/indic_tts/.venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./tools/indic_tts/.venv/bin/pip install --no-cache-dir \
  torch torchaudio --index-url https://download.pytorch.org/whl/cu128
TMPDIR=/var/tmp ./tools/indic_tts/.venv/bin/pip install --no-cache-dir soundfile accelerate git+https://github.com/huggingface/parler-tts.git
```

### 3. Global Node CLIs & Antigravity MCP
```zsh
npm install -g hyperframes agent-browser chrome-devtools-mcp@latest
agent-browser install --with-deps
```
- **Ubuntu AppArmor note:** `agent-browser` and Chromium require `--no-sandbox` on Ubuntu 24.04+/26.04 when unprivileged user namespaces are restricted. Both [src/browser_engine.py](src/browser_engine.py) and HyperFrames render flags already pass `--no-sandbox` automatically.
- **Antigravity CLI (`agy`):** `chrome-devtools` (`npx -y chrome-devtools-mcp@latest`) is registered in `~/.gemini/antigravity-cli/mcp_config.json` for live `projects/*/index.html` DOM inspection.

### 4. Local SearXNG (Docker) & Environment Files
```zsh
# Copy templates (never overwrite an existing .env containing real keys)
cp -n .env.example .env

# Start local SearXNG on 127.0.0.1:8888 (JSON enabled, limiter disabled)
sudo docker compose -f docker/searxng/docker-compose.yml up -d

# Verify live JSON output
curl -s "http://127.0.0.1:8888/search?q=stepper+motor&format=json" | jq '.results | length'
```
- `.env` expects `GEMINI_API_KEY`, `SEARXNG_URL=http://127.0.0.1:8888`, and optional social/API credentials (`PEXELS_API_KEY`, `TENOR_API_KEY`, `YOUTUBE_*`, `INSTAGRAM_*`, `GNANI_*`).
- `.env.vlm` configures `REA_VLM_BASE_URL` and `REA_VLM_MODEL` for `rea-video` reference breakdowns.

### 5. Rebuild Audio Caches & Run Doctor
```zsh
./venv/bin/python -c "from src.sfx_engine import ensure_sfx_cache; print(ensure_sfx_cache())"
./venv/bin/python scripts/generate_tech_bed.py
./reel doctor
```

---

## 2. Architecture & Linux Migration Summary

| Layer | Legacy Stack (Retired) | Current Stack (Ubuntu 26.04 Linux) |
|---|---|---|
| **Shell & CLI** | Legacy batch scripts & Windows venv wrappers | Zsh/POSIX + unified `./reel` wrapper (`src/cli.py` -> `./venv/bin/python`) |
| **Web & Image Search** | Legacy scraped HTML search helpers | Local SearXNG Docker (`http://127.0.0.1:8888/search?format=json`) + Gemini Search Grounding fallback in [src/search_engine.py](src/search_engine.py) |
| **Browser & Frame Fallback** | Legacy browser drivers & Direct3D backend | `agent-browser` CLI (`--args --no-sandbox`) + Playwright Chromium (`--use-angle=vulkan` / EGL fallback) in [src/browser_engine.py](src/browser_engine.py) & [src/hyperframes_engine.py](src/hyperframes_engine.py) |
| **Subprocess Execution** | `subprocess.run(..., shell=True)` | `subprocess.run(cmd_list, shell=False)` across HyperFrames, Style A, Motion 2.5D, and project builders |
| **Hardware Encoding** | Bundled `imageio-ffmpeg` binary | Runtime 1-frame `h264_nvenc` probe in [src/video_engine.py](src/video_engine.py) routing MoviePy & overlays to `/usr/bin/ffmpeg` |
| **Audio & Fonts** | System-specific legacy font & script paths | `tools/earshot/.venv/bin/python`, `tools/indic_tts/.venv/bin/python`, `LiberationSans-Bold.ttf`, and `DejaVuSans-Bold.ttf` in [src/subtitle_engine.py](src/subtitle_engine.py) |
| **3D CAD Path** | Platform-specific GUI install paths | `shutil.which("blender") or "/usr/bin/blender"` in [src/blender_3d_engine.py](src/blender_3d_engine.py) & [config.yaml](config.yaml) |
| **TTS Engines** | Legacy ONNX/VITS voice backends | Kokoro 82M CUDA (`--tts kokoro`), Gnani Vachana Cloud API (`--tts api`), and isolated `tools/indic_tts/.venv` (`--tts local`) |

See [docs/UBUNTU_MIGRATION.md](docs/UBUNTU_MIGRATION.md) for the complete migration changelog.

---

## 3. Pipelines & Verified Status Matrix

| Component | Current Status | Notes |
|---|---|---|
| **SearXNG (`127.0.0.1:8888`)** | **Working** | Live JSON web & image search; Gemini Search Grounding fallback in `src/search_engine.py` |
| **Pipeline 1 — EN/Universal (`./reel p1`)** | **Working** | Gemini script -> Kokoro CUDA (`24kHz`) -> SearXNG diagrams / B-roll -> RGB Euclidean colorkey -> `/usr/bin/ffmpeg` `h264_nvenc` |
| **Pipeline 1 — Telugu (`--lang te`)** | **Working (`--tts api`)** | **Voice-only (zero subtitles drawn)**. Accepts ONLY `--tts api` (Gnani Vachana `timbre-v3.0`, default) or `--tts local` (`tools/indic_tts/.venv`, requires `HF_TOKEN`) |
| **Pipeline 2 — Style A (`./reel build` / `./reel p2 --style a`)** | **Working** | HyperFrames 30fps canvas + `earshot` SFX + ducked `style_a_tech_bed.wav` + 3-layer kinetic captions + NVENC (`projects/style_a_smoke_test`) |
| **Pipeline 2 — Style B (`./reel p2 --style b`)** | **Working** | Blender `5.0.1` headless EEVEE CAD cutaway assemblies (`src/blender_assemblies/`) + Kokoro + NVENC |
| **YouTube Shorts Upload (`./reel upload`)** | **Working** | OAuth2 `youtube.upload` scope verified via `./reel verify-auth`; `--dry-run` verified |
| **Instagram Reels Upload (`./reel upload`)** | **Working** | Instagrapi `config/session.json` verified via `get_timeline_feed()`; `--dry-run` verified |
| **Scheduled Cron Automation** | **Optional** | `automation/run_pipeline.py` & `config/automation.yaml` ready; no Linux `crontab` entry installed by default |

---

## 4. `./reel` CLI Command Cheat Sheet

All commands run from the repo root via [reel](reel) (`src/cli.py`):

```zsh
# 1. System & pipeline health check
./reel doctor

# 2. Verify YouTube & Instagram credentials (read-only, never posts)
./reel verify-auth

# 3. Pipeline 1 — English + Kokoro CUDA (no upload)
./reel p1 --topic "How a diode works" --lang en --tts kokoro --duration 30 --visuals hybrid --upload none

# 4. Pipeline 1 — Spanish or Hindi via Kokoro CUDA
./reel p1 --topic "How a diode works" --lang es --tts kokoro --duration 30 --visuals hybrid --upload none
./reel p1 --topic "How a diode works" --lang hi --tts kokoro --duration 30 --visuals hybrid --upload none

# 5. Pipeline 1 — Telugu voice-only (no subtitles; default `--tts api` via Gnani or `--tts local` via isolated Indic TTS)
./reel p1 --topic "How a diode works" --lang te --tts local --duration 30 --visuals hybrid --upload none
./reel p1 --topic "How a diode works" --lang te --tts api --duration 30 --visuals hybrid --upload none

# 6. Pipeline 1 — Use a pre-written script file (bypasses LLM call)
./reel p1 --topic "How a diode works" --script-file my_script.txt --upload none

# 7. Pipeline 2 Style A — Build existing HyperFrames project or run new 2.5D topic
./reel build style_a_smoke_test --force
./reel p2 --style a --topic "How DNS resolution works" --duration 20 --upload none

# 8. Pipeline 2 Style B — Blender 5.0.1 3D CAD cutaway reel
./reel p2 --style b --topic "How a stepper motor works" --duration 15 --samples 16 --upload none

# 9. Upload automation (dry-run & live)
./reel upload outputs/videos/example.mp4 --platform both --topic "How a diode works" --privacy private --dry-run
./reel upload outputs/videos/example.mp4 --platform instagram --topic "How a diode works"
```

> Legacy batch scripts remain untouched only for archival compatibility—always use `./reel` or `./venv/bin/python` on Ubuntu Linux.

---

## 5. Project Directory Map

```text
reel/
├── reel                         # Executable Zsh entrypoint (./venv/bin/python -m src.cli)
├── main.py                      # Pipeline 1 & interactive wizard entrypoint
├── orchestrate.py               # 3-step generate -> validate -> upload runner
├── config.yaml                  # Video, TTS, B-roll, overlay, Blender, and subtitle settings
├── requirements.txt             # Python 3.12 + PyTorch cu128 dependencies
├── youtube_uploader.py          # YouTube Data API v3 OAuth2 uploader
├── instagram_uploader.py        # Instagrapi + Graph API uploader
├── get_youtube_token.py         # Interactive Google OAuth2 refresh-token generator
│
├── docker/searxng/              # Local SearXNG Docker Compose & settings.yml (gitignored)
├── src/
│   ├── cli.py                   # Unified ./reel CLI subcommands
│   ├── search_engine.py         # Local SearXNG JSON + Gemini Search Grounding fallback
│   ├── browser_engine.py        # agent-browser + Playwright web proof & DOM inspection
│   ├── script_engine.py         # Gemini API (130 WPM) & local GGUF script generator
│   ├── translation.py           # NLLB-200 translator + PROTECTED_TERMS code-mix shield
│   ├── tts.py                   # Kokoro (CUDA), Gnani Vachana API, and isolated Indic TTS routing
│   ├── image_engine.py          # SearXNG image scoring, pHash dedup, 3-tier B-roll waterfall
│   ├── sfx_engine.py            # Isolated tools/earshot/.venv SFX render & FFmpeg mixer
│   ├── subtitle_engine.py       # Karaoke & 3-layer kinetic captions (Liberation/Noto Telugu)
│   ├── style_a_studio.py        # Bespoke Style A HyperFrames project scaffolder & aligner
│   ├── hyperframes_engine.py    # HyperFrames CLI + Playwright deterministic frame fallback
│   ├── motion_25d_engine.py     # Dynamic 2.5D HyperFrames code-gen engine
│   ├── blender_3d_engine.py     # Headless Blender 5.0+ EEVEE scene runner
│   ├── blender_assemblies/      # Procedural CAD & data-stage bpy geometry modules
│   ├── visual_resolver.py       # 3-tier visual asset resolver + dark-matte feathering
│   └── video_engine.py          # MoviePy v2 compositor, NVENC probe, colorkey, intro concat
├── projects/                    # Standalone Style A projects (style_a_smoke_test, qr_code_magic, cpu_ram_fetch)
├── assets/                      # Green screens, intro video, music bed, sfx_cache, visual_library, 3d_models
├── automation/                  # Scheduled pipeline, SQLite history DB, validator, publishers
├── scripts/                     # Utility & verification scripts (generate_tech_bed.py, audit_staged.py, etc.)
└── tools/
    ├── earshot/                 # Isolated procedural SFX synthesizer (tools/earshot/.venv)
    └── indic_tts/               # Isolated Indic-Parler-TTS worker (tools/indic_tts/.venv)
```

---

## 6. Ubuntu Troubleshooting

- **`permission denied` on `/var/run/docker.sock`:** Add your user (`sudo usermod -aG docker $USER`) and start a new login shell, or run `sudo docker compose -f docker/searxng/docker-compose.yml up -d`.
- **SearXNG connection refused (`127.0.0.1:8888`):** Verify the container is up (`sudo docker ps`). Ensure `docker/searxng/docker-compose.yml` includes `DAC_OVERRIDE` in `cap_add` and `./settings.yml:/etc/searxng/settings.yml:rw`.
- **Wrong Python version (`3.14+` errors):** Always invoke `./reel ...` or `./venv/bin/python ...` explicitly instead of bare `python`.
- **Chromium AppArmor crash (`No usable sandbox!`):** Pass `--args "--no-sandbox"` with `agent-browser` (already built into `src/browser_engine.py`).
- **`imageio-ffmpeg` NVENC API `13.1` error:** Driver `595.x` supports NVENC `13.0`, not `13.1`. `is_nvenc_available()` in [src/video_engine.py](src/video_engine.py) automatically probes `h264_nvenc` at runtime and switches MoviePy to `/usr/bin/ffmpeg`.
- **Telugu glyph boxes (`□`):** Ensure `fonts-noto-core` / Telugu Noto fonts exist (`/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf`), which [src/subtitle_engine.py](src/subtitle_engine.py) auto-selects whenever `language == "te"` or Telugu Unicode characters are detected.
