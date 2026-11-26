# Reel Generator — Ubuntu Zsh Command Reference (`./reel`)

Complete command reference for generating reels, running Style A / Style B builds, and verifying or running YouTube Shorts and Instagram Reels uploads on **Ubuntu 26.04 Linux**.

---

## 1. Environment & Health Checks

Always use the unified `./reel` wrapper (which runs `./venv/bin/python -m src.cli`) or `./venv/bin/python` directly—never bare system `python`.

```zsh
# Full system, GPU, SearXNG, TTS, and auth check
./reel doctor

# Start local SearXNG Docker container (if not already running)
sudo docker compose -f docker/searxng/docker-compose.yml up -d

# Verify SearXNG JSON API
curl -s "http://127.0.0.1:8888/search?q=stepper+motor&format=json" | jq '.results | length'
./venv/bin/python src/search_engine.py
```

---

## 2. Pipeline 1 — Oggy & Diagram Reels (`./reel p1`)

```zsh
# English + Kokoro CUDA + SearXNG Hybrid B-Roll/Diagrams (no upload)
./reel p1 --topic "How a diode works" --lang en --tts kokoro --duration 30 --visuals hybrid --upload none

# Static diagrams only (no B-roll), without Oggy intro or overlay
./reel p1 --topic "How a capacitor works" --lang en --tts kokoro --visuals images --overlay none --intro 0 --upload none

# International / Regional via Kokoro CUDA (Spanish, French, Hindi)
./reel p1 --topic "How a diode works" --lang es --tts kokoro --duration 30 --upload none
./reel p1 --topic "How a diode works" --lang fr --tts kokoro --duration 30 --upload none
./reel p1 --topic "How a diode works" --lang hi --tts kokoro --duration 30 --upload none

# Telugu voice-only (no subtitles): --tts local (isolated Indic TTS) or --tts api (Gnani AI default, needs .env keys)
./reel p1 --topic "How a diode works" --lang te --tts local --duration 30 --upload none
./reel p1 --topic "How a diode works" --lang te --tts api --duration 30 --upload none

# Bypass LLM generation using a custom script file
./reel p1 --topic "How a diode works" --script-file script.txt --upload none

# Generate and dry-run upload to both platforms
./reel p1 --topic "How a diode works" --duration 30 --upload both --dry-run
```

---

## 3. Pipeline 2 — Style A (2.5D HyperFrames) & Style B (Blender 3D)

```zsh
# Build any existing Style A project under projects/<slug>/
./reel build style_a_smoke_test --force
./reel build qr_code_magic --force
./reel build cpu_ram_fetch --force

# Generate a new Style A (Motion 2.5D / HyperFrames) reel
./reel p2 --style a --topic "How DNS resolution works" --duration 20 --upload none

# Generate a Style B (Blender 5.0.1 3D CAD cutaway) reel
./reel p2 --style b --topic "How a stepper motor works" --duration 15 --samples 16 --upload none

# Style B with custom .glb/.obj/.stl model from assets/3d_models/
./reel p2 --style b --topic "How a turbine works" --model assets/3d_models/turbine.glb --duration 15 --upload none
```

---

## 4. Direct Script (`main.py` & `orchestrate.py`) Usage

```zsh
# Interactive Pipeline Selector (Pipeline 1, Pipeline 2, Upload Latest)
./venv/bin/python main.py

# Direct headless main.py invocation
./venv/bin/python main.py --topic "How Stepper Motors Work" --duration 30 --tts kokoro --lang en --llm api --visuals hybrid --overlay 4 --intro 1 --non-interactive

# 3-step orchestrator (Generate -> Validate -> Upload)
./venv/bin/python orchestrate.py --topic "How a capacitor works" --duration 45 --upload none
./venv/bin/python orchestrate.py --topic "How a capacitor works" --duration 45 --upload both --dry-run
```

---

## 5. YouTube Shorts & Instagram Reels Upload Automation

```zsh
# Read-only auth check (never posts)
./reel verify-auth

# Renew YouTube OAuth2 refresh token if revoked/missing (opens local browser)
./venv/bin/python get_youtube_token.py

# Pre-existing Style A smoke project + HyperFrames render check
./reel p2 --style a --topic "How DNS resolution works" --duration 20 --upload none

# Quick Telugu API voice-only test
./reel p1 --topic "How a diode works" --lang te --tts api --duration 15 --upload none

# Dry-run uploads against an existing MP4
./reel upload outputs/videos/example.mp4 --platform youtube --topic "How a diode works" --privacy private --dry-run
./reel upload outputs/videos/example.mp4 --platform instagram --topic "How a diode works" --dry-run
./reel upload outputs/videos/example.mp4 --platform both --dry-run

# Live upload (Instagram session or YouTube after token refresh)
./reel upload outputs/videos/example.mp4 --platform instagram --topic "How a diode works"
./reel upload outputs/videos/example.mp4 --platform youtube --topic "How a diode works" --privacy unlisted
```

---

## 6. `./reel` CLI Flags Reference

| Command | Flag | Options / Format | Default | Description |
|---|---|---|---|---|
| `p1` | `--topic` | `string` | Required | Reel topic |
| `p1` | `--lang` | `en`, `te`, `hi`, `es`, `fr`, `it`, `ja`, `zh`, `pt` | `en` | Spoken language code |
| `p1` | `--tts` | `api`, `local`, `kokoro` | `kokoro` (or `api` for `te`) | TTS backend (`kokoro` non-Telugu; `api` Gnani or `local` Indic TTS for Telugu) |
| `p1` | `--visuals` | `images`, `hybrid`, `hyperframes`, `hyperframes_full` | `hybrid` | Visual mode |
| `p1` | `--overlay` | `1`, `2`, `3`, `4`, `none` | `4` | Green-screen overlay (`4` = `oggy horizontal.mp4`) |
| `p1` | `--intro` | `1`, `0` | `1` | Prepend Oggy chalkboard intro |
| `p1` | `--llm` | `gemini`, `api`, `local` | `gemini` | Script LLM mode |
| `p1` / `p2` | `--script-file` | `<path>` | `None` | Use pre-written script text file (skips LLM) |
| `p1` / `p2` | `--upload` | `none`, `youtube`, `instagram`, `both` | `none` | Upload target after render |
| `p2` | `--style` | `a`, `b` | Required | `a` = HyperFrames 2.5D, `b` = Blender 3D CAD |
| `p2` | `--slug` | `<slug>` | `None` | Existing `projects/<slug>/` directory (with `--build`) |
| `p2` | `--samples` | `integer` | Config (`16`) | Blender EEVEE samples for Style B |
| `upload` | `--platform` | `youtube`, `instagram`, `both` | Required | Upload target |
| `upload` / `p1` / `p2` | `--privacy` | `private`, `unlisted`, `public` | `private` | YouTube privacy status |
| `upload` / `p1` / `p2` | `--dry-run` | Flag | Off | Simulate upload without publishing |

---

## 7. Utility & Audit Commands

```zsh
# Browser screenshot smoke test (agent-browser + Playwright fallback)
./venv/bin/python src/browser_engine.py https://example.com /tmp/ab_smoke.png

# Pre-commit security & file size audit
./venv/bin/python scripts/audit_staged.py

# Check publishing history SQLite database
./venv/bin/python -c "from automation.pipeline.history_db import init_db; db = init_db(); [print(r.id, r.topic, r.overall_status, r.youtube_url) for r in db.get_history(5)]"
```
