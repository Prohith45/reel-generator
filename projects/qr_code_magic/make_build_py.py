import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_root))

from src.style_a_studio import generate_build_reel_py

build_p = Path("projects/qr_code_magic/build_reel.py")
build_p.write_text(generate_build_reel_py("qr_code_magic"), encoding="utf-8")
print("build_reel.py generated successfully!")
