# Manual DeepSeek / Phi GGUF Model Download Guide (Ubuntu Linux)

Use this guide if you want offline script generation (`--llm local`) and `./venv/bin/python src/script/get_model.py` fails to download automatically.

## 1. Choose & Download a GGUF File

Source repository: https://huggingface.co/bartowski/deepseek-r1-distill-qwen-7b-gguf

- **Q4_K_M (~4.7 GB, Recommended):**
  ```zsh
  curl -L -o src/script/model.gguf \
    "https://huggingface.co/bartowski/deepseek-r1-distill-qwen-7b-gguf/resolve/main/deepseek-r1-distill-qwen-7b-Q4_K_M.gguf"
  ```
- **Q5_K_M (~6.2 GB, Higher Quality):**
  ```zsh
  curl -L -o src/script/model.gguf \
    "https://huggingface.co/bartowski/deepseek-r1-distill-qwen-7b-gguf/resolve/main/deepseek-r1-distill-qwen-7b-Q5_K_M.gguf"
  ```
- **Q3_K_M (~3.3 GB, Smaller/Faster):**
  ```zsh
  curl -L -o src/script/model.gguf \
    "https://huggingface.co/bartowski/deepseek-r1-distill-qwen-7b-gguf/resolve/main/deepseek-r1-distill-qwen-7b-Q3_K_M.gguf"
  ```

## 2. Verify & Run

```zsh
ls -lh src/script/model.gguf
./reel p1 --topic "How a Diode Works" --llm local --upload none
```
