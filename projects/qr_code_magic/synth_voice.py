import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_root))

from src.tts import synthesize_kokoro

p = Path("projects/qr_code_magic")
p.mkdir(parents=True, exist_ok=True)

beats = [
    "You can rip off thirty percent of a QR code, and your phone still scans it instantly.",
    "First, three giant corner squares lock onto your camera—telling your phone the exact angle and tilt.",
    "A smaller alignment square fixes perspective distortion, so it reads cleanly even on curved surfaces.",
    "Your link isn't stored in rows. It zigzags upward from the bottom right in eight-bit binary blocks.",
    "Then an XOR mask scrambles the grid—breaking up solid blobs that would confuse your camera.",
    "Here is the real trick. Thirty percent of those squares aren't your link—they're backup math.",
    "It uses Reed-Solomon error correction—the exact same math NASA used on the Voyager deep-space probes.",
    "When squares get scratched or covered, your phone treats them as missing variables and solves equations to rebuild them.",
    "Every time you scan a restaurant menu, you're running deep-space recovery math in milliseconds."
]

full_text = " ".join(beats)
out = synthesize_kokoro(full_text, str(p / "voice.wav"), speed=1.0)
print("Voice synthesized successfully to:", out)
