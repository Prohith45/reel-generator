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
weights = [len(b) for b in beats]
tot = sum(weights)
voice_dur = 50.05
curr = 0.0
for i, b in enumerate(beats):
    d = (weights[i] / tot) * voice_dur
    s = round(curr, 3)
    e = round(curr + d, 3) if i < len(beats) - 1 else voice_dur
    print(f"Beat {i+1}: {s:.3f}s -> {e:.3f}s (dur: {e-s:.3f}s)")
    curr = e
