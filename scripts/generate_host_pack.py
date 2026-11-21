#!/usr/bin/env python3
"""
CLI helper to generate or verify a consistent 4-pose reusable host pack
into assets/host/ (host_explaining.png, host_pointing.png, host_shocked.png, host_celebrating.png).
Applies seamless dark-matte edge feathering so the character blends invisibly
into the HyperFrames #0c0e12 tech canvas.
"""

import sys
import logging
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src.visual_resolver import resolve_visual

logger = logging.getLogger("host_pack_generator")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

POSES = {
    "host_explaining": "friendly minimalist tech educator character in dark cyber hoodie with neon cyan piping, open hand explaining pose facing camera",
    "host_pointing": "friendly minimalist tech educator character in dark cyber hoodie with neon cyan piping, sharp hand pointing gesture toward left visual stage",
    "host_shocked": "friendly minimalist tech educator character in dark cyber hoodie with neon cyan piping, wide eyes surprised shocked expression with raised hands",
    "host_celebrating": "friendly minimalist tech educator character in dark cyber hoodie with neon cyan piping, excited victorious thumbs up celebrating gesture",
}


def generate_host_pack(force: bool = False):
    host_dir = REPO_ROOT / "assets" / "host"
    host_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"=== Generating / Verifying Host Pack in {host_dir} ===")
    
    results = {}
    for pose_name, desc in POSES.items():
        target_png = host_dir / f"{pose_name}.png"
        if target_png.exists() and target_png.stat().st_size > 0 and not force:
            logger.info(f"[Host Pack] Using existing host pose: {target_png.name} ({target_png.stat().st_size} bytes)")
            results[pose_name] = str(target_png)
            continue
            
        logger.info(f"[Host Pack] Generating consistent pose: {pose_name}...")
        res = resolve_visual(
            query=desc,
            branch="characters",
            asset_name=pose_name,
            project_assets_dir=host_dir,
            allow_generate=True,
            save_to_library=False,
        )
        results[pose_name] = res.get("path")
        
    logger.info("=== Host Pack Generation Complete ===")
    for k, v in results.items():
        logger.info(f"  {k}: {v}")


if __name__ == "__main__":
    force_gen = "--force" in sys.argv
    generate_host_pack(force=force_gen)
