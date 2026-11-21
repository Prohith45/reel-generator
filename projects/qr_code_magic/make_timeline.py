import sys
import json
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_root))

from src.subtitle_engine import generate_kinetic_3layer_data

beats_text = [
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

shots_meta = [
    ("shot_01", "30% DESTROYED", "whoosh", "shocked", {"ratio": 0.72, "kind": "ding", "gain_db": -14.0}),
    ("shot_02", "FINDER SQUARES", "click", "pointing", None),
    ("shot_03", "WARP CORRECTION", "pop", "explaining", None),
    ("shot_04", "ZIGZAG BYTES", "whoosh", "pointing", None),
    ("shot_05", "PIXEL MASKING", "click", "explaining", None),
    ("shot_06", "BACKUP MATH", "ding", "shocked", None),
    ("shot_07", "REED-SOLOMON", "whoosh", "explaining", None),
    ("shot_08", "LIVE RECOVERY", "pop", "pointing", {"ratio": 0.65, "kind": "ding", "gain_db": -14.0}),
    ("shot_09", "NASA IN YOUR POCKET", "click", "celebrating", None),
]

voice_dur = 50.05
total_dur = 50.50
weights = [len(b) for b in beats_text]
tot_w = sum(weights)

script_sentences = []
chapters = []
shots = []

curr_t = 0.0
for i, raw in enumerate(beats_text):
    d = (weights[i] / tot_w) * voice_dur
    s_start = round(curr_t, 3)
    s_end = round(curr_t + d, 3) if i < len(beats_text) - 1 else voice_dur
    shot_end = total_dur if i == len(beats_text) - 1 else s_end
    
    words = raw.split()
    word_objs = []
    for w_i, w in enumerate(words):
        w_start = round(s_start + (w_i / len(words)) * (s_end - s_start), 3)
        w_end = round(s_start + ((w_i + 1) / len(words)) * (s_end - s_start), 3)
        word_objs.append({"word": w, "start": w_start, "end": w_end})
        
    sent_dict = {
        "sentence": raw,
        "text": raw,
        "start": s_start,
        "end": s_end,
        "words": word_objs
    }
    
    shot_id, ch_title, ch_sfx, host_pose, hero_cfg = shots_meta[i]
    if hero_cfg:
        hero_t = round(s_start + (s_end - s_start) * hero_cfg["ratio"], 3)
        sent_dict["hero_sfx"] = {
            "t": hero_t,
            "ratio": hero_cfg["ratio"],
            "kind": hero_cfg["kind"],
            "gain_db": hero_cfg["gain_db"]
        }
        
    script_sentences.append(sent_dict)
    
    chapters.append({
        "start": s_start,
        "end": shot_end,
        "title": ch_title,
        "sfx": ch_sfx
    })
    shots.append({
        "id": shot_id,
        "start": s_start,
        "end": shot_end,
        "host_pose": host_pose
    })
    curr_t = s_end

k_data = generate_kinetic_3layer_data(script_sentences, chapters, default_topic="How QR Codes Still Scan When 30% Is Destroyed")

timeline = {
    "slug": "qr_code_magic",
    "title": "How QR Codes Still Scan When 30% Is Destroyed",
    "duration": total_dur,
    "fps": 30,
    "resolution": [1080, 1920],
    "chapters": chapters,
    "shots": shots,
    "script_sentences": script_sentences,
    "sfx_events": k_data["sfx_events"]
}

out_p = Path("projects/qr_code_magic/timeline.json")
out_p.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
print("timeline.json written! SFX events count:", len(timeline["sfx_events"]))
for ev in timeline["sfx_events"]:
    print("  ->", ev)
