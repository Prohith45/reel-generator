# Local GGUF Script Engine (`src/script/`)

Optional offline script generation backend using `llama-cpp-python`, `llama.cpp` CLI, or Ollama.

> [!NOTE]
> The default script mode in `config.yaml` is `llm_mode: "api"` (Google Gemini API via `GEMINI_API_KEY`). Use `src/script/model.gguf` only when running offline with `--llm local`.

## Current Status
- `src/script_engine.py`: Ready (supports `--llm api` and `--llm local`).
- `src/script/model.gguf`: Optional local download (~2.3–4.7 GB, gitignored).

## Quick Setup (Ubuntu 26.04 Zsh)

### 1. Download a GGUF Model
Run the helper script or download directly to `src/script/model.gguf`:
```zsh
./venv/bin/python src/script/get_model.py
```
Or download manually:
```zsh
curl -L -o src/script/model.gguf \
  "https://huggingface.co/QuantFactory/Phi-3-5-mini-instruct-GGUF/resolve/main/Phi-3.5-mini-instruct.Q4_K_M.gguf"
```
See [src/script/DOWNLOAD_DEEPSEEK.md](DOWNLOAD_DEEPSEEK.md) for DeepSeek-R1-Distill-Qwen-7B GGUF links.

### 2. Optional `llama.cpp` CUDA CLI Fallback
```zsh
git submodule update --init --recursive
cd src/script/llama.cpp
cmake -S . -B build -DGGML_CUDA=ON
cmake --build build --config Release -j
cd ../../..
```

### 3. Run Local Mode
```zsh
./reel p1 --topic "What is Machine Learning" --llm local --upload none
```
