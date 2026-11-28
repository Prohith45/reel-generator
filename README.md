<div align="center">

# Oggy the Professor — Automated Reel Generator

**Autonomous Ubuntu 26.04 Linux studio that turns a topic prompt into a finished `1080×1920 @ 30fps` vertical explainer reel—complete with Oggy host overlays, dynamic 2.5D/3D visuals, procedural `earshot` SFX, universal English kinetic subtitles, and YouTube Shorts + Instagram Reels publishing.**

[![OS](https://img.shields.io/badge/OS-Ubuntu%2026.04%20Linux-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-CUDA%2012.8-76B900?style=for-the-badge&logo=nvidia&logoColor=white)](https://developer.nvidia.com/cuda-toolkit)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-h264__nvenc-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](src/video_engine.py)
[![HyperFrames](https://img.shields.io/badge/Style%20A-HyperFrames%202.5D-00E5FF?style=for-the-badge)](src/style_a_studio.py)
[![Blender](https://img.shields.io/badge/Style%20B-Blender%205.0.1%20OPTIX-F5792A?style=for-the-badge&logo=blender&logoColor=white)](src/blender_3d_engine.py)
[![TTS](https://img.shields.io/badge/TTS-Kokoro%20%7C%20Gnani%20%7C%20Indic-8A2BE2?style=for-the-badge)](src/tts.py)

</div>

---

## Live Showcase & Output Preview

<p align="center">
  <img src="docs/media/brag_demo.gif" alt="Oggy the Professor — Automated Reel Generator Showcase" width="100%" />
</p>

### Published Style A 2.5D Output (`Why Lithium Batteries Explode`)

| Autoplay 9:16 Highlight | Live Published Links & Render Specs |
| :---: | :--- |
| <img src="docs/media/reel_preview.gif" alt="Style A 2.5D Reel Highlight Preview" width="260" /> | **Topic:** Why Lithium Batteries Explode (Thermal Runaway)<br/>**Command:** `./reel build lithium_thermal_runaway --force`<br/>**Resolution / Codec:** `1080×1920 @ 30fps` · `h264_nvenc` + `aac` · `36.38s`<br/>**Voice & Subtitles:** Kokoro CUDA (`en`) + English kinetic captions (bottom-right safe box next to Oggy)<br/><br/>**Watch Live:**<br/>- **YouTube Shorts:** https://youtube.com/shorts/vKo7z62d6xo<br/>- **Instagram Reels:** https://www.instagram.com/reel/DgR-kA1tROM/ |

### 4-Beat Visual Storyboard (`projects/lithium_thermal_runaway/`)

| 1. Hook | 2. Exploded 2.5D | 3. Thermal Runaway | 4. Venting & Smart BMS |
| :---: | :---: | :---: | :---: |
| ![1. Hook](docs/media/beat1.png) | ![2. Exploded 2.5D](docs/media/beat2.png) | ![3. Thermal Runaway](docs/media/beat3.png) | ![4. Venting & Smart BMS](docs/media/beat4.png) |

---

## Architecture Overview

```mermaid
flowchart TD
    A["Topic Prompt or Script File"] --> B["Script & Translation Engine (Gemini API / GGUF + NLLB-200)"]
    B --> C["Voice-First Audio Synthesis (Kokoro CUDA / Gnani Vachana API / Indic TTS)"]
    C --> D{"Visual Rendering Pipeline"}
    D -->|"Pipeline 2 · Style A"| E["HyperFrames 2.5D HTML/SVG + Oggy Host Overlay (assets/oggy_host)"]
    D -->|"Pipeline 1 · Hybrid"| F["Local Docker SearXNG + B-Roll Waterfall + Green-Screen Overlay"]
    D -->|"Pipeline 2 · Style B"| G["Dynamic 4-Act Blender 5.0.1 3D (Cycles OPTIX / EEVEE)"]
    E --> H["Audio & Subtitles (earshot SFX + Ducked Music Bed + English Kinetic Captions)"]
    F --> H
    G --> H
    H --> I["FFmpeg h264_nvenc Final Encode (1080x1920 @ 30fps, AAC)"]
    I --> J["Automated Publishing (YouTube Shorts + Instagram Reels)"]
```

---

## Core Features

### 1. Pipeline 2 — Style A (`HyperFrames` Motion 2.5D + Oggy Host)
- **Voice-First Dynamic Pacing:** Synthesizes speech beat-by-beat first, measures exact WAV durations (`0.15s` inter-beat breath pauses + `0.40s` trailing digital silence pad), and locks visual keyframes to `timeline.json` with no hardcoded duration cap.
- **Deterministic Rendering:** Drives `1080×1920 @ 30fps` HTML/CSS/SVG diagrams through `window.__hf_seek(t)` via `hyperframes render` (with deterministic Playwright Chromium frame-piping fallback in [src/hyperframes_engine.py](src/hyperframes_engine.py)).
- **Reusable Oggy the Professor Host Overlay:** Real chroma-keyed transparent PNG sprites in [assets/oggy_host/](assets/oggy_host/) (`neutral.png`, `pointing.png`, `shocked.png`, `confident.png`), auto-synced by `sync_oggy_host_assets()` and `generate_oggy_host_bundle()` in [src/style_a_studio.py](src/style_a_studio.py) into the bottom-left safe zone with per-beat pose switching and a `150ms` scale-pop entrance.
- **Bottom-Right Kinetic Captions & Procedural Audio:** Mixes `earshot` transition/hero SFX with a `-22.0 dB` ducked bed ([assets/music/style_a_tech_bed.wav](assets/music/style_a_tech_bed.wav)) and renders centered English 1–2 word kinetic subtitles (`LiberationSans-Bold.ttf`) into the bottom-right safe box next to Oggy via `host_safe_left` in [src/subtitle_engine.py](src/subtitle_engine.py).

### 2. Pipeline 1 — Hybrid Diagram & Green-Screen Reels
- **Local-First Search & Asset Pool:** Queries local Docker SearXNG (`http://127.0.0.1:8888/search?format=json`) with Gemini Search Grounding fallback in [src/search_engine.py](src/search_engine.py), scoring trusted technical domains and deduplicating via Perceptual Hashing (`imagehash.phash`) in [src/image_engine.py](src/image_engine.py).
- **3-Tier B-Roll Waterfall:** Searches Mixkit → Tenor MP4 → Pexels (`hybrid` mode) or runs pure technical diagrams (`images` mode).
- **Chroma-Keyed Overlay & Intro Composition:** Uses RGB Euclidean colorkey (`0x2E9043` / configured overlay keys) and MoviePy v2 composition in [src/video_engine.py](src/video_engine.py), automatically probing `h264_nvenc` on `/usr/bin/ffmpeg`.

### 3. Pipeline 2 — Style B (`Blender 5.0.1` Dynamic 3D)
- **4-Act Macro-to-Micro Director:** Plans topic-specific 4-act blueprints via [src/director_4act.py](src/director_4act.py), orchestrates audio-first timing in [src/style_b_studio.py](src/style_b_studio.py), and synthesizes self-healing Blender scripts in [src/blender_codegen.py](src/blender_codegen.py).
- **RTX Cycles `OPTIX` + Shared Cinematic Kit:** Uses Blender `5.0.1`-verified camera rigs, PBR/emissive node helpers, and EEVEE/Cycles GPU rendering in [src/blender_cinematic_kit.py](src/blender_cinematic_kit.py), [src/blender_3d_engine.py](src/blender_3d_engine.py), and [src/blender_assemblies/](src/blender_assemblies/).

### 4. Multilingual TTS & Universal English Subtitles
| Voice Language | Default `--tts` | Alternative `--tts` | Subtitle Language |
|---|---|---|---|
| English (`en`) & Universal (`es`, `fr`, `hi`, `zh`, etc.) | `kokoro` (Kokoro 82M CUDA in `./venv`) | — | **English (`LiberationSans-Bold.ttf`)** |
| Telugu (`te`) | `api` (Gnani Vachana `timbre-v3.0`) | `local` (`tools/indic_tts/.venv` Parler-TTS) | **English (`LiberationSans-Bold.ttf`)** |

- Translation runs through NLLB-200 with a technical `PROTECTED_TERMS` code-mixing shield in [src/translation.py](src/translation.py).
- Regardless of spoken voice language, **crisp English subtitles render on every video** in both Pipeline 1 and Pipeline 2.

### 5. Unified `./reel` CLI & Automated Social Publishing
- Single POSIX entrypoint ([reel](reel) → [src/cli.py](src/cli.py)) supporting `doctor`, `verify-auth`, `p1`, `p2`, `build`, and `upload`.
- **YouTube Shorts ([youtube_uploader.py](youtube_uploader.py)):** OAuth2 (`youtube.upload` scope) with `config/token.json` refresh-token caching, Shorts metadata formatting, and `--privacy` (`private` / `unlisted` / `public`).
- **Instagram Reels ([instagram_uploader.py](instagram_uploader.py)):** Instagrapi session caching (`config/session.json`) and optional Meta Graph API mode, with `--dry-run`, `--upload none`, and isolated error handling so one platform never blocks the other.

### 6. Local-First Ubuntu Stack & Security Hygiene
- **Python 3.12 Isolation:** Main PyTorch `cu128` CUDA runtime lives in `./venv`; `earshot` SFX synthesis runs isolated in `tools/earshot/.venv`; local Indic Parler-TTS runs isolated in `tools/indic_tts/.venv`.
- **Headless Browser Control:** `agent-browser` (`--args --no-sandbox`) and Playwright Chromium (`--use-angle=vulkan` fallback) in [src/browser_engine.py](src/browser_engine.py).
- **Pre-Commit Secret & Binary Guard:** [scripts/audit_staged.py](scripts/audit_staged.py) blocks staged `.env*` secrets, API key patterns, large binaries (`> 25 MB`), and rendered `.mp4`/`.wav` artifacts before every commit.

---

## Quick Start (Ubuntu 26.04 Linux / Zsh)

> [!IMPORTANT]
> Always invoke `./reel` or `./venv/bin/python` (Python `3.12`)—never bare `python` if the host defaults to `3.14+`. Never merge `tools/earshot/.venv` or `tools/indic_tts/.venv` into `./venv`.

```zsh
# 1. Install Ubuntu system packages
sudo apt update && sudo apt install -y \
  espeak-ng libsndfile1 fonts-liberation fonts-dejavu-core curl jq ffmpeg blender

# 2. Main Python 3.12 virtual environment (PyTorch CUDA 12.8)
python3.12 -m venv venv
./venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir \
  torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir --prefer-binary -r requirements.txt
./venv/bin/playwright install chromium
sudo ./venv/bin/playwright install-deps chromium

# 3. Isolated worker environments (earshot SFX + Indic Parler-TTS)
python3.12 -m venv tools/earshot/.venv
TMPDIR=/var/tmp ./tools/earshot/.venv/bin/pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
TMPDIR=/var/tmp ./tools/earshot/.venv/bin/pip install --no-cache-dir -e tools/earshot

python3.12 -m venv tools/indic_tts/.venv
TMPDIR=/var/tmp ./tools/indic_tts/.venv/bin/pip install --no-cache-dir torch torchaudio --index-url https://download.pytorch.org/whl/cu128
TMPDIR=/var/tmp ./tools/indic_tts/.venv/bin/pip install --no-cache-dir soundfile accelerate git+https://github.com/huggingface/parler-tts.git

# 4. Global Node CLIs & SearXNG container
npm install -g hyperframes agent-browser chrome-devtools-mcp@latest
agent-browser install --with-deps
cp -n .env.example .env
sudo docker compose -f docker/searxng/docker-compose.yml up -d

# 5. Build audio caches & verify environment
./venv/bin/python -c "from src.sfx_engine import ensure_sfx_cache; print(ensure_sfx_cache())"
./venv/bin/python scripts/generate_tech_bed.py
./reel doctor
./reel verify-auth
```

---

## `./reel` CLI Cheat Sheet

```zsh
# System health & read-only credential checks
./reel doctor
./reel verify-auth

# Pipeline 1 — English (Kokoro CUDA) + SearXNG Hybrid Visuals (no upload)
./reel p1 --topic "How a diode works" --lang en --tts kokoro --duration 30 --visuals hybrid --upload none

# Pipeline 1 — Telugu voiceover (Gnani API or isolated local Indic TTS) + English subtitles
./reel p1 --topic "How a diode works" --lang te --tts api --duration 30 --visuals hybrid --upload none
./reel p1 --topic "How a diode works" --lang te --tts local --duration 30 --visuals hybrid --upload none

# Pipeline 2 Style A — Rebuild standalone HyperFrames + Oggy Host 2.5D project
./reel build lithium_thermal_runaway --force
./reel p2 --style a --topic "How DNS resolution works" --duration 25 --upload none

# Pipeline 2 Style B — Dynamic 4-Act Blender 5.0.1 3D reel
./reel p2 --style b --topic "How a brushless motor works" --samples 24 --upload none

# Upload (dry-run and live)
./reel upload outputs/videos/lithium_thermal_runaway_25d_final.mp4 --platform both --topic "Why Lithium Batteries Explode (Thermal Runaway)" --privacy private --dry-run
./reel upload outputs/videos/lithium_thermal_runaway_25d_final.mp4 --platform both --topic "Why Lithium Batteries Explode (Thermal Runaway)" --privacy public

# Security & size audit before committing
./venv/bin/python scripts/audit_staged.py
```

---

## Project Structure

```text
reel/
├── reel                         # Executable Zsh CLI wrapper (./venv/bin/python -m src.cli)
├── main.py                      # Pipeline 1 & interactive / non-interactive orchestrator
├── orchestrate.py               # 3-stage generate -> verify -> upload runner
├── config.yaml                  # Video, TTS, SearXNG/B-roll, green-screen, Blender, subtitle config
├── requirements.txt             # Python 3.12 + PyTorch cu128 requirements
├── youtube_uploader.py          # YouTube Data API v3 OAuth2 uploader
├── instagram_uploader.py        # Instagrapi + Meta Graph API uploader
├── get_youtube_token.py         # Google OAuth2 refresh token helper
│
├── assets/
│   ├── oggy_host/               # Reusable transparent Oggy poses (neutral, pointing, shocked, confident)
│   ├── green_screen/            # Raw green-screen overlay sources
│   ├── music/                   # Ducked Style A studio bed (style_a_tech_bed.wav)
│   ├── oggy_video/              # Optional Pipeline 1 chalkboard intro
│   └── visual_library/          # Curated technical engineering diagrams
│
├── projects/                    # Bespoke Style A & Style B project folders
│   ├── lithium_thermal_runaway/ # Style A 2.5D + Oggy Host explainer (index.html, build_reel.py, timeline.json)
│   ├── cpu_ram_fetch/           # Style A CPU/RAM animated diagram reel
│   ├── qr_code_magic/           # Style A QR code 2.5D explainer
│   └── style_a_smoke_test/      # Style A HyperFrames smoke project
│
├── src/
│   ├── cli.py                   # ./reel subcommands (doctor, verify-auth, p1, p2, build, upload)
│   ├── style_a_studio.py        # Style A scaffolder & reusable generate_oggy_host_bundle()
│   ├── style_b_studio.py        # Style B 4-Act Blender 3D orchestrator
│   ├── blender_3d_engine.py     # Headless Blender 5.0.1 runner (Cycles OPTIX / EEVEE)
│   ├── blender_cinematic_kit.py # Shared Blender lighting, materials & keyframe helpers
│   ├── blender_codegen.py       # Dynamic Blender scene generator + validation loop
│   ├── blender_assemblies/      # Procedural bpy assemblies (e.g. brushless_motor.py)
│   ├── director_4act.py         # 4-Act blueprint & visual pacing director
│   ├── hyperframes_engine.py    # HyperFrames CLI & Playwright deterministic capture
│   ├── motion_25d_engine.py     # Dynamic 2.5D HTML scene builder
│   ├── subtitle_engine.py       # 3-layer kinetic & karaoke subtitles (bottom-right host safe box)
│   ├── sfx_engine.py            # Isolated earshot SFX & FFmpeg audio mixer
│   ├── tts.py                   # Kokoro CUDA, Gnani Vachana API & Indic TTS router
│   ├── translation.py           # NLLB-200 translator + PROTECTED_TERMS shield
│   ├── search_engine.py         # Local Docker SearXNG JSON + Gemini Search Grounding
│   ├── browser_engine.py        # agent-browser + Playwright Chromium visual verification
│   ├── image_engine.py          # SearXNG image scraper, pHash dedup & 3-tier B-roll waterfall
│   ├── script_engine.py         # Gemini API (130 WPM) & local GGUF script generation
│   └── video_engine.py          # MoviePy v2 compositor, NVENC probe & colorkey overlay
│
├── docker/searxng/              # docker-compose.yml & settings.yml (gitignored secrets)
├── scripts/                     # audit_staged.py, generate_tech_bed.py, verify_engines.py, etc.
└── tools/
    ├── earshot/                 # Isolated procedural SFX generator (tools/earshot/.venv)
    └── indic_tts/               # Isolated Indic-Parler-TTS worker (tools/indic_tts/.venv)
```
