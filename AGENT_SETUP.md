# Agent Setup & Environment Bootstrap Guide (Ubuntu 26.04 Linux)

> **Target Audience:** Coding agents and developers bootstrapping this repository on **Ubuntu 26.04 Linux (`zsh`)** with Python `3.12` and an NVIDIA GPU.

---

## 1. Architecture Summary

```text
┌───────────────────────────────────────────────────────────────────────────────────┐
│                         REEL GENERATOR (UBUNTU 26.04 LINUX)                       │
├──────────────────┬──────────────────┬───────────────────────┬─────────────────────┤
│ Script & Search  │ Voice & Audio    │ Visual Engines        │ Render & Publish    │
├──────────────────┼──────────────────┼───────────────────────┼─────────────────────┤
│ • Gemini API     │ • Kokoro 82M     │ • Pipeline 1:         │ • /usr/bin/ffmpeg   │
│   (130 WPM)      │   CUDA (24kHz)   │   SearXNG + B-Roll +  │   h264_nvenc        │
│ • Local GGUF     │ • Earshot SFX    │   Oggy Colorkey       │ • YouTube Shorts    │
│   (--llm local)  │   (isolated venv)│ • Style A: HyperFrames│   OAuth2 API        │
│ • Local SearXNG  │ • Ducked Tech    │   + Playwright fallbk │ • Instagram Reels   │
│   Docker (8888)  │   Ambient Bed    │ • Style B: Blender 5  │   Instagrapi        │
└──────────────────┴──────────────────┴───────────────────────┴─────────────────────┘
```

---

## 2. System Prerequisites (Ubuntu 26.04)

```zsh
# 1. System packages (audio, fonts, FFmpeg NVENC, Blender 5.x, JSON/HTTP tools)
sudo apt update && sudo apt install -y \
  espeak-ng libsndfile1 fonts-liberation fonts-dejavu-core curl jq ffmpeg blender

# 2. Global Node CLIs (requires Node v20+)
npm install -g hyperframes agent-browser chrome-devtools-mcp@latest
agent-browser install --with-deps
```

---

## 3. Step-by-Step Python & Docker Setup

### Step 1: Create Main Python 3.12 Venv (`./venv`)
```zsh
python3.12 -m venv venv
./venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir \
  torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir --prefer-binary -r requirements.txt
./venv/bin/playwright install chromium
sudo ./venv/bin/playwright install-deps chromium
```

### Step 2: Isolated Sub-Environments (`tools/earshot/.venv` & `tools/indic_tts/.venv`)
```zsh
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

### Step 3: Configure `.env` & `.env.vlm`
```zsh
cp -n .env.example .env
```
Ensure `.env` contains `GEMINI_API_KEY`, `SEARXNG_URL=http://127.0.0.1:8888`, and optional social/B-roll keys. Keep `.env.vlm` configured for `rea-video` VLM breakdowns (`REA_VLM_BASE_URL`, `REA_VLM_MODEL`).

### Step 4: Start Local SearXNG & Rebuild Audio Caches
```zsh
sudo docker compose -f docker/searxng/docker-compose.yml up -d
./venv/bin/python -c "from src.sfx_engine import ensure_sfx_cache; print(ensure_sfx_cache())"
./venv/bin/python scripts/generate_tech_bed.py
```

### Step 5: Voice & Translation Notes
- **Kokoro TTS (`82M`, CUDA):** Active for `en`, `es`, `fr`, `hi`, `it`, `ja`, `zh`, `pt` (`--tts kokoro`); auto-downloads on first run.
- **Telugu (`--lang te`) — Telugu Voice + English Subtitles:** Accepts ONLY `--tts api` (Gnani Vachana via `GNANI_API_KEY` in `.env`, default) or `--tts local` (isolated `tools/indic_tts/.venv` worker; requires `HF_TOKEN` for gated `ai4bharat/indic-parler-tts`). Renders crisp English subtitles aligned to the spoken Telugu timeline.
- **NLLB-200 (`facebook/nllb-200-distilled-600M`):** Needed only for non-English translations outside Gemini Telugu adaptation.

---

## 4. Verification Checklist

```zsh
./reel doctor
./venv/bin/python -m py_compile src/*.py projects/*/build_reel.py
./venv/bin/python src/browser_engine.py https://example.com /tmp/ab_smoke.png
```

---

## 5. Running via Unified `./reel` CLI

```zsh
# Pipeline 1 (Oggy & Diagram Reels)
./reel p1 --topic "How a diode works" --lang en --tts kokoro --duration 30 --visuals hybrid --upload none

# Pipeline 2 Style A (HyperFrames 2.5D)
./reel build style_a_smoke_test --force
./reel p2 --style a --topic "How DNS resolution works" --duration 20 --upload none

# Pipeline 2 Style B (Blender 3D CAD)
./reel p2 --style b --topic "How a stepper motor works" --duration 15 --samples 16 --upload none

# Auth check & dry-run upload
./reel verify-auth
./reel upload outputs/videos/example.mp4 --platform both --dry-run
```

---

## 6. Ubuntu Troubleshooting

- **Docker Socket Permission Denied:** Run `sudo docker compose ...` or re-login after `sudo usermod -aG docker $USER`.
- **Ubuntu AppArmor Sandbox (`agent-browser` / Chromium):** `--no-sandbox` is required on Ubuntu 24.04+/26.04 and is already baked into `src/browser_engine.py`, `src/hyperframes_engine.py`, `src/style_a_studio.py`, and `projects/*/build_reel.py`.
- **`tmpfs` Disk Quota on `/tmp`:** Use `TMPDIR=/var/tmp` and `--no-cache-dir` when installing large CUDA PyTorch wheels.
- **NVENC Driver API Mismatch:** `src/video_engine.py` probes `h264_nvenc` and redirects MoviePy to `/usr/bin/ffmpeg` automatically if `imageio-ffmpeg` fails at runtime.
