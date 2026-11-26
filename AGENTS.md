# Agent Setup Guide (Ubuntu 26.04 Linux)

This file is for coding agents and IDE assistants setting up or maintaining this repository on **Ubuntu 26.04 Linux (`zsh`)**. Follow these rules before modifying app behavior.

## Objective

Keep the project runnable on Ubuntu 26.04 Linux (`python3.12`, NVIDIA CUDA, Docker SearXNG, HyperFrames, Playwright, `agent-browser`, `earshot`, Blender). Do not assume large local assets or models were committed.

## Non-Negotiable Rules

- Strictly Ubuntu Linux / Zsh / POSIX paths. Never introduce Windows PowerShell, `.bat`, `Scripts/python.exe`, `d3d11`, `selenium`, `duckduckgo_search`, or `C:\` paths.
- Always use `./venv/bin/python` (Python `3.12`) or `./reel`—never bare `python` if the host defaults to `3.14+`.
- Keep `tools/earshot/.venv` strictly isolated from `./venv`.
- Do not overwrite an existing `.env` containing a real `GEMINI_API_KEY`.
- Do not commit `venv/`, `tools/**/.venv/`, `docker/searxng/settings.yml`, `.env`, `.env.*` (except `.env.example`), `outputs/`, `assets/sfx_cache/`, `projects/*/renders/`, `*.mp4`, `*.wav`, `src/script/*.gguf`, or `*.log`.
- Keep `src/script/llama.cpp` as a Git submodule pointer, not copied source.
- Keep `script.model_path` in `config.yaml` as `src/script/model.gguf` and `blender.executable_path` as `/usr/bin/blender`.

## Expected Local-Only Assets

These are intentionally excluded from Git and recreated during setup:

```text
venv/
tools/earshot/.venv/
docker/searxng/settings.yml
outputs/
assets/sfx_cache/
projects/*/renders/
projects/*/voice.wav
src/script/*.gguf
*.mp4
*.wav
*.log
```

## Fresh Ubuntu 26.04 Setup

### 1. System Dependencies
```zsh
sudo apt update && sudo apt install -y \
  espeak-ng libsndfile1 fonts-liberation fonts-dejavu-core curl jq ffmpeg blender
```

### 2. Main Python 3.12 Virtual Environment (`./venv`)
```zsh
python3.12 -m venv venv
./venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir \
  torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
TMPDIR=/var/tmp ./venv/bin/pip install --no-cache-dir --prefer-binary -r requirements.txt
./venv/bin/playwright install chromium
sudo ./venv/bin/playwright install-deps chromium
```

### 3. Isolated Sub-Environments (`tools/earshot/.venv` & `tools/indic_tts/.venv`)
```zsh
python3.12 -m venv tools/earshot/.venv
./tools/earshot/.venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./tools/earshot/.venv/bin/pip install --no-cache-dir \
  torch --index-url https://download.pytorch.org/whl/cpu
TMPDIR=/var/tmp ./tools/earshot/.venv/bin/pip install --no-cache-dir -e tools/earshot

python3.12 -m venv tools/indic_tts/.venv
./tools/indic_tts/.venv/bin/pip install --upgrade pip
TMPDIR=/var/tmp ./tools/indic_tts/.venv/bin/pip install --no-cache-dir \
  torch torchaudio --index-url https://download.pytorch.org/whl/cu128
TMPDIR=/var/tmp ./tools/indic_tts/.venv/bin/pip install --no-cache-dir \
  soundfile accelerate git+https://github.com/huggingface/parler-tts.git
```

### 4. Global Node CLIs & Antigravity MCP
```zsh
npm install -g hyperframes agent-browser chrome-devtools-mcp@latest
agent-browser install --with-deps
```

### 5. Local SearXNG Docker & Audio Caches
```zsh
sudo docker compose -f docker/searxng/docker-compose.yml up -d
./venv/bin/python -c "from src.sfx_engine import ensure_sfx_cache; print(ensure_sfx_cache())"
./venv/bin/python scripts/generate_tech_bed.py
```

### 6. Optional Local GGUF Fallback (`llama.cpp` + `model.gguf`)
Only needed if running `--llm local` offline without `GEMINI_API_KEY`:
```zsh
git submodule update --init --recursive
cd src/script/llama.cpp && cmake -S . -B build -DGGML_CUDA=ON && cmake --build build --config Release -j && cd ../../..
./venv/bin/python src/script/get_model.py
```

## Full Verification Checklist

```zsh
./reel doctor
./venv/bin/python -m py_compile src/*.py projects/*/build_reel.py
./reel verify-auth
```

## Important Architecture Notes

- `src/script_engine.py` uses Google Gemini API (`llm_mode: "api"`) by default, with local GGUF (`llama-cpp-python` / `llama-cli` / Ollama) as `--llm local`.
- `src/search_engine.py` queries local SearXNG (`http://127.0.0.1:8888/search?format=json`) first and falls back to Gemini Search Grounding.
- `src/browser_engine.py` uses `agent-browser` (`--args --no-sandbox`) with Playwright Chromium fallback.
- `src/hyperframes_engine.py` renders via `hyperframes` CLI (`shell=False`) and falls back to Playwright deterministic `window.__hf_seek(t)` frame piping.
- `src/video_engine.py` probes `h264_nvenc` at runtime and routes MoviePy to `/usr/bin/ffmpeg` when `imageio-ffmpeg` requires a newer driver API.
- `src/tts.py`: `kokoro` (CUDA, in `./venv`) is active for `en`/`es`/`fr`/`hi`/etc.; Telugu/regional (`te`) uses `--tts api` (Gnani AI via `.env` keys) or `--tts local` (isolated `tools/indic_tts/.venv` worker running `ai4bharat/indic-parler-tts`).

## Git Hygiene

Before committing, run:

```zsh
git status -sb
./venv/bin/python scripts/audit_staged.py
```
