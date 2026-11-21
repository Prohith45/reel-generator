import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.style_a_studio import scaffold_project

slug = "style_a_smoke_test"
title = "iPhone Keyboard Hidden Physics"

chapters = [
    {"start": 0.0, "end": 3.0, "title": "THE HIDDEN TRICK", "sfx": "whoosh"},
    {"start": 3.0, "end": 6.0, "title": "DYNAMIC HIT-ZONES", "sfx": "ding"},
    {"start": 6.0, "end": 9.0, "title": "PREDICTIVE MATRIX", "sfx": "pop"},
    {"start": 9.0, "end": 12.0, "title": "FLAWLESS ACCURACY", "sfx": "click"},
]

shots = [
    {
        "id": "shot_01",
        "start": 0.0,
        "end": 3.0,
        "badge": "BEAT 01",
        "headline": "Every Key Is Smaller Than Your Thumb",
        "description": "Yet you type at lightning speed without missing.",
        "host_pose": "explaining",
        "asset_slot": "assets/shot_01_proof.svg",
    },
    {
        "id": "shot_02",
        "start": 3.0,
        "end": 6.0,
        "badge": "BEAT 02",
        "headline": "Invisible Hit Zones Expand In Real Time",
        "description": "Touch boundaries dynamically resize under every key.",
        "host_pose": "pointing",
        "asset_slot": "assets/shot_02_proof.svg",
    },
    {
        "id": "shot_03",
        "start": 6.0,
        "end": 9.0,
        "badge": "BEAT 03",
        "headline": "The Algorithm Guesses What Comes Next",
        "description": "Likely characters balloon to capture inaccurate taps.",
        "host_pose": "shocked",
        "asset_slot": "assets/shot_03_proof.svg",
    },
    {
        "id": "shot_04",
        "start": 9.0,
        "end": 12.0,
        "badge": "BEAT 04",
        "headline": "You Never Miss Even When You Are Off",
        "description": "Invisible predictive math creates effortless typing.",
        "host_pose": "celebrating",
        "asset_slot": "assets/shot_04_proof.svg",
    },
]

script_sentences = [
    {
        "sentence": "Every single key is smaller than your thumb.",
        "text": "Every single key is smaller than your thumb.",
        "start": 0.0,
        "end": 3.0,
        "words": [
            {"word": "Every", "start": 0.0, "end": 0.5},
            {"word": "single", "start": 0.5, "end": 1.0},
            {"word": "key", "start": 1.0, "end": 1.5},
            {"word": "is smaller", "start": 1.5, "end": 2.2},
            {"word": "than thumb", "start": 2.2, "end": 3.0},
        ],
    },
    {
        "sentence": "Invisible hit zones expand across the glass in real time.",
        "text": "Invisible hit zones expand across the glass in real time.",
        "start": 3.0,
        "end": 6.0,
        "words": [
            {"word": "Invisible", "start": 3.0, "end": 3.6},
            {"word": "hit zones", "start": 3.6, "end": 4.4},
            {"word": "expand", "start": 4.4, "end": 5.1},
            {"word": "real time", "start": 5.1, "end": 6.0},
        ],
    },
    {
        "sentence": "The algorithm predicts the exact letter you need next.",
        "text": "The algorithm predicts the exact letter you need next.",
        "start": 6.0,
        "end": 9.0,
        "words": [
            {"word": "Algorithm", "start": 6.0, "end": 6.7},
            {"word": "predicts", "start": 6.7, "end": 7.4},
            {"word": "exact letter", "start": 7.4, "end": 8.2},
            {"word": "next", "start": 8.2, "end": 9.0},
        ],
    },
    {
        "sentence": "So you never miss, even when your fingers are completely off.",
        "text": "So you never miss, even when your fingers are completely off.",
        "start": 9.0,
        "end": 12.0,
        "words": [
            {"word": "Never miss", "start": 9.0, "end": 9.8},
            {"word": "even when", "start": 9.8, "end": 10.5},
            {"word": "fingers are", "start": 10.5, "end": 11.2},
            {"word": "completely off", "start": 11.2, "end": 12.0},
        ],
    },
]

proj_dir = scaffold_project(
    slug=slug,
    title=title,
    script_sentences=script_sentences,
    shots=shots,
    chapters=chapters,
)
print(f"Scaffolded successfully at {proj_dir}")
