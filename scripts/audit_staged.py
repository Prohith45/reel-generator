#!/usr/bin/env python3
"""
Pre-commit Security and Size Audit for Git Staged Files.
Checks:
1. Zero .env* files staged (except .env.example)
2. Zero API keys (AIza..., sk-..., etc.) in diff --cached
3. Zero staged files > 25 MB
4. Zero .mp4, .wav, .mp3, .onnx, .pt, .pth, .safetensors, refs/, outputs/ staged
"""

import sys
import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

print("=" * 65)
print("PRE-COMMIT SECURITY & SIZE AUDIT")
print("=" * 65)

# 1. List all staged files
res = subprocess.run(["git", "diff", "--cached", "--name-status"], capture_output=True, text=True)
staged_entries = [line.strip().split("\t", 1) for line in res.stdout.splitlines() if line.strip()]

violations = []

staged_files = []
for entry in staged_entries:
    status = entry[0]
    path_str = entry[1]
    if status != "D": # ignore deleted files
        staged_files.append(path_str)

print(f"Total staged files (excluding deletions): {len(staged_files)}")

# 2. Check forbidden file patterns
forbidden_extensions = {".mp4", ".mov", ".mkv", ".wav", ".mp3", ".onnx", ".pt", ".pth", ".safetensors", ".key", ".pem"}
forbidden_substrings = ["refs/", "outputs/", "sfx_cache/", "renders/", "voice.wav"]

for f in staged_files:
    p_lower = f.lower()
    ext = Path(f).suffix.lower()
    
    # Check forbidden extension
    if ext in forbidden_extensions:
        violations.append(f"Forbidden file extension '{ext}': {f}")
        
    # Check forbidden paths
    for sub in forbidden_substrings:
        if sub in p_lower:
            violations.append(f"Forbidden directory/pattern '{sub}': {f}")
            
    # Check .env
    base_name = Path(f).name.lower()
    if base_name.startswith(".env") and base_name != ".env.example":
        violations.append(f"Sensitive environment file staged: {f}")

# 3. Check file sizes (> 25 MB)
MAX_SIZE = 25 * 1024 * 1024
for f in staged_files:
    full_path = REPO_ROOT / f
    if full_path.is_file():
        sz = full_path.stat().st_size
        if sz > MAX_SIZE:
            violations.append(f"File exceeds 25 MB limit ({sz / (1024*1024):.2f} MB): {f}")
        elif sz > 5 * 1024 * 1024:
            print(f"  [NOTE] Large tracked asset ({sz / (1024*1024):.2f} MB): {f}")

# 4. Check for secrets/API keys in git diff --cached
diff_res = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True, errors="replace")
diff_text = diff_res.stdout

# Regex patterns for common API keys
secret_patterns = [
    (r"AIza[0-9A-Za-z-_]{35}", "Google Gemini/Cloud API Key (AIza...)"),
    (r"GOCSPX-[0-9A-Za-z-_]{20,}", "Google OAuth Client Secret (GOCSPX-...)"),
    (r"1//[0-9A-Za-z-_]{30,}", "Google OAuth Refresh Token (1//...)"),
    (r"hf_[0-9A-Za-z]{20,}", "HuggingFace Access Token (hf_...)"),
    (r"vach_[0-9A-Za-z_]{30,}", "Gnani Vachana API Key (vach_...)"),
    (r"ghp_[0-9A-Za-z]{36}", "GitHub Personal Access Token"),
    (r"gho_[0-9A-Za-z]{36}", "GitHub OAuth Token"),
    (r"sk-[0-9A-Za-z]{32,}", "OpenAI API Key (sk-...)"),
    (r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----", "Private Key Header"),
]

for pattern, desc in secret_patterns:
    matches = re.findall(pattern, diff_text)
    if matches:
        # Check if match is in an example file or real file
        violations.append(f"Potential secret detected ({desc}): {len(matches)} occurrence(s)")

# Report results
print("-" * 65)
if violations:
    print(f"FAILED! Found {len(violations)} violation(s):")
    for v in violations:
        print(f"  [X] {v}")
    sys.exit(1)
else:
    print("PASSED! All security and size audits cleared cleanly:")
    print("  [OK] Zero .env / secret files staged")
    print("  [OK] Zero API keys (AIza, sk-, ghp-, etc.) in staged diff")
    print("  [OK] Zero staged files > 25 MB")
    print("  [OK] Zero forbidden media (.mp4, .wav, .mp3, .onnx, refs/, outputs/) staged")

print("=" * 65)
