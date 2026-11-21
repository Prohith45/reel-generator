#!/usr/bin/env python3
"""
3-Tier Visual Asset Resolver for Style A Reels.
Tiers:
  Tier 1 - Existing Topic Library Lookup (Zero Cost, Instant)
  Tier 2 - Project Cache Check
  Tier 3 - Image Generation Fallback (Gemini / Nano Banana with seamless dark-matte feathering)
           + Auto-grow library cache for future reels.
"""

import os
import io
import re
import json
import shutil
import logging
import urllib.parse
from pathlib import Path
from typing import Dict, Any, Optional, List, Union

import numpy as np
from PIL import Image

logger = logging.getLogger("visual_resolver")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LIB_DIR = REPO_ROOT / "assets" / "visual_library"

BRANCH_ALIASES = {
    "cs": "cs_systems",
    "systems": "cs_systems",
    "computer_science": "cs_systems",
    "software": "cs_systems",
    "space": "cs_systems",
    "electronics": "electronics_embedded",
    "embedded": "electronics_embedded",
    "hardware": "electronics_embedded",
    "circuit": "electronics_embedded",
    "ai": "ai_ml",
    "ml": "ai_ml",
    "machine_learning": "ai_ml",
    "deep_learning": "ai_ml",
    "network": "networking_cloud",
    "networking": "networking_cloud",
    "cloud": "networking_cloud",
    "infra": "networking_cloud",
}


def normalize_branch(branch: str) -> str:
    """Normalize branch string to canonical visual_library domain folder."""
    b_clean = re.sub(r"[^a-zA-Z0-9_]", "_", branch.lower()).strip("_")
    return BRANCH_ALIASES.get(b_clean, b_clean)


def tokenize(text: str) -> List[str]:
    """Tokenize query string into normalized lowercase alphanumeric tokens."""
    return [t for t in re.split(r"[^a-zA-Z0-9]+", text.lower()) if len(t) >= 2]


def apply_dark_matte_feather(
    img: Image.Image,
    bg_rgb: tuple = (12, 14, 18),
    tolerance: float = 28.0,
    edge_fade_pct: float = 0.15,
) -> Image.Image:
    """
    Feathers image edges and alpha-keys near-#0c0e12 dark background pixels
    so the image melts invisibly onto the HyperFrames dark canvas (#0c0e12)
    with zero harsh rectangular box edges.
    """
    # 1. Try rembg if available
    try:
        import rembg
        return rembg.remove(img)
    except Exception:
        pass

    # 2. Native PIL + numpy dark-matte & edge feathering
    img = img.convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]

    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    bg_r, bg_g, bg_b = bg_rgb

    # Distance to canvas dark background
    color_dist = np.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)
    luma = 0.299 * r + 0.587 * g + 0.114 * b

    # Soft alpha ramp for near-background pixels
    dark_mask = np.clip((color_dist - 8.0) / max(1.0, (tolerance - 8.0)), 0.0, 1.0)
    luma_mask = np.clip((luma - 6.0) / 22.0, 0.0, 1.0)
    alpha_key = np.maximum(dark_mask, luma_mask)

    # 3. Outer rectangular edge feathering
    y_coords = np.linspace(-1.0, 1.0, h)[:, None]
    x_coords = np.linspace(-1.0, 1.0, w)[None, :]
    dx = np.abs(x_coords)
    dy = np.abs(y_coords)

    edge_x = np.clip((1.0 - dx) / edge_fade_pct, 0.0, 1.0)
    edge_y = np.clip((1.0 - dy) / edge_fade_pct, 0.0, 1.0)
    edge_fade = edge_x * edge_y
    # Smoothstep cosine curve
    edge_fade = 0.5 * (1.0 - np.cos(np.pi * edge_fade))

    new_alpha = a * alpha_key * edge_fade
    arr[:, :, 3] = np.clip(new_alpha, 0.0, 255.0)

    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def _search_library_file(query: str, branch_dir: Path) -> Optional[Path]:
    """Search for matching asset in branch_dir by name or token overlap."""
    if not branch_dir.exists():
        return None

    q_tokens = set(tokenize(query))
    valid_exts = {".png", ".svg", ".webp", ".jpg", ".jpeg"}

    best_match = None
    best_score = 0

    for f in branch_dir.iterdir():
        if not f.is_file() or f.suffix.lower() not in valid_exts:
            continue

        f_tokens = set(tokenize(f.stem))
        if not f_tokens:
            continue

        # Exact stem match
        if f.stem.lower() == query.lower().replace(" ", "_"):
            return f

        # Token intersection score
        overlap = len(q_tokens.intersection(f_tokens))
        if overlap > 0:
            score = overlap / len(f_tokens)
            # Prefer png/svg over others
            if f.suffix.lower() in [".png", ".svg"]:
                score += 0.2
            if score > best_score and score >= 0.4:
                best_score = score
                best_match = f

    return best_match


def _generate_via_gemini_or_fallback(prompt: str) -> Optional[bytes]:
    """Generate image using Gemini/Nano Banana API with graceful fallback to Pollinations."""
    from dotenv import load_dotenv
    load_dotenv(str(REPO_ROOT / ".env"))

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

    # 1. Attempt Gemini developer API if key is set
    if api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            for model_name in ["gemini-2.5-flash-image", "gemini-3.1-flash-image", "gemini-3.1-flash-lite-image"]:
                try:
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=f"Generate image: {prompt}",
                    )
                    if resp and resp.candidates:
                        for part in resp.candidates[0].content.parts:
                            if hasattr(part, "inline_data") and part.inline_data:
                                logger.info(f"[Visual Resolver] Gemini ({model_name}) image generated ({len(part.inline_data.data)} bytes)")
                                return part.inline_data.data
                except Exception as model_err:
                    err_msg = str(model_err)
                    if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                        logger.warning(f"[Visual Resolver] Gemini {model_name} quota exceeded (429). Trying fallback.")
                        break
                    else:
                        logger.debug(f"[Visual Resolver] Gemini {model_name} note: {err_msg[:120]}")
        except Exception as e:
            logger.warning(f"[Visual Resolver] Gemini API call exception: {e}")

    # 2. Fast robust secondary fallback: Pollinations direct REST
    try:
        import requests
        logger.info("[Visual Resolver] Engaging fast zero-auth generation fallback (Pollinations)...")
        encoded_prompt = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=768&nologo=true&seed=42"
        res = requests.get(url, timeout=25)
        if res.status_code == 200 and len(res.content) > 1000:
            logger.info(f"[Visual Resolver] Fallback image generated successfully ({len(res.content)} bytes)")
            return res.content
        else:
            logger.warning(f"[Visual Resolver] Fallback returned status {res.status_code}")
    except Exception as e:
        logger.warning(f"[Visual Resolver] Fallback generation failed: {e}")

    return None


def resolve_visual(
    query: str,
    branch: str = "cs_systems",
    asset_name: Optional[str] = None,
    project_assets_dir: Optional[Union[str, Path]] = None,
    allow_generate: bool = True,
    save_to_library: bool = True,
    library_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    3-Tier Visual Asset Resolver:
    Tier 1: Existing Topic Library Lookup
    Tier 2: Project Cache Check
    Tier 3: Image Generation Fallback + Library Cache
    """
    lib_path = Path(library_dir) if library_dir else DEFAULT_LIB_DIR
    canon_branch = normalize_branch(branch)
    
    if not asset_name:
        clean_name = re.sub(r"[^a-zA-Z0-9]+", "_", query.lower()).strip("_")
        asset_name = clean_name[:32] if clean_name else "hero_visual"

    proj_assets = Path(project_assets_dir) if project_assets_dir else None
    if proj_assets:
        proj_assets.mkdir(parents=True, exist_ok=True)

    # ─────────────────────────────────────────────────────────────
    # TIER 2 — Project Cache Check (Fastest local reuse)
    # ─────────────────────────────────────────────────────────────
    if proj_assets:
        for ext in [".png", ".svg", ".webp", ".jpg"]:
            cached = proj_assets / f"{asset_name}{ext}"
            if cached.exists() and cached.stat().st_size > 0:
                logger.info(f"[Visual Resolver] [Tier 2: Cache Hit] {cached.name} ({cached.stat().st_size} bytes)")
                return {
                    "path": str(cached),
                    "source": "cache",
                    "branch": canon_branch,
                    "asset_name": asset_name,
                }

    # ─────────────────────────────────────────────────────────────
    # TIER 1 — Existing Topic Library Lookup (Zero Cost, Instant)
    # ─────────────────────────────────────────────────────────────
    if lib_path.exists():
        # A. Check target branch folder
        branch_dir = lib_path / canon_branch
        matched = _search_library_file(query, branch_dir) or _search_library_file(asset_name, branch_dir)
        
        # B. Check across all branches in visual_library if not found in primary
        if not matched:
            for other_dir in lib_path.iterdir():
                if other_dir.is_dir() and other_dir.name != canon_branch:
                    matched = _search_library_file(query, other_dir) or _search_library_file(asset_name, other_dir)
                    if matched:
                        canon_branch = other_dir.name
                        break

        # C. Check manifest.json mapping
        manifest_file = lib_path / "manifest.json"
        if not matched and manifest_file.exists():
            try:
                mf = json.loads(manifest_file.read_text(encoding="utf-8"))
                for k, info in mf.get("assets", {}).items():
                    k_tokens = set(tokenize(k))
                    if k_tokens and k_tokens.issubset(set(tokenize(query))):
                        cand_path = REPO_ROOT / info.get("svg_path", "")
                        if not cand_path.exists():
                            cand_path = REPO_ROOT / info.get("png_path", "")
                        if cand_path.exists():
                            matched = cand_path
                            canon_branch = info.get("domain", canon_branch)
                            break
            except Exception as mf_err:
                logger.debug(f"[Visual Resolver] Manifest search note: {mf_err}")

        if matched and matched.exists() and matched.stat().st_size > 0:
            logger.info(f"[Visual Resolver] [Tier 1: Library Hit] Found {matched.name} in branch '{canon_branch}'")
            if proj_assets:
                dest = proj_assets / f"{asset_name}{matched.suffix}"
                shutil.copy2(matched, dest)
                target_path = str(dest)
            else:
                target_path = str(matched)

            return {
                "path": target_path,
                "source": "library",
                "branch": canon_branch,
                "asset_name": asset_name,
                "original_match": str(matched),
            }

    # ─────────────────────────────────────────────────────────────
    # TIER 3 — Image Generation Fallback (AI Generation)
    # ─────────────────────────────────────────────────────────────
    if not allow_generate:
        logger.info("[Visual Resolver] Image generation disabled (allow_generate=False). Falling back to SVG.")
        return {"path": None, "source": "svg_fallback", "branch": canon_branch, "asset_name": asset_name}

    logger.info(f"[Visual Resolver] [Tier 3: Generating] Creating hero image for '{query}'...")
    
    # Enforce Style A prompt guardrails
    guardrail_prompt = (
        f"{query.strip()}, isolated single technical hero subject centered on a solid flat #0c0e12 dark background, "
        f"sleek minimalist dark-mode tech illustration style, crisp edges, subtle cyan rim lighting, "
        f"NO text, NO letters, NO numbers, NO watermarks, NO labels, NO borders."
    )

    img_bytes = _generate_via_gemini_or_fallback(guardrail_prompt)

    if img_bytes:
        try:
            raw_img = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
            feathered = apply_dark_matte_feather(raw_img, bg_rgb=(12, 14, 18), tolerance=28.0, edge_fade_pct=0.15)
            
            dest_file = (proj_assets / f"{asset_name}.png") if proj_assets else (lib_path / canon_branch / f"{asset_name}.png")
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            feathered.save(str(dest_file), format="PNG")
            logger.info(f"[Visual Resolver] Saved dark-matted PNG: {dest_file} ({dest_file.stat().st_size} bytes)")

            # Auto-grow the library cache
            if save_to_library and lib_path.exists():
                lib_target_dir = lib_path / canon_branch
                lib_target_dir.mkdir(parents=True, exist_ok=True)
                lib_copy = lib_target_dir / f"{asset_name}.png"
                shutil.copy2(dest_file, lib_copy)
                logger.info(f"[Visual Resolver] Auto-cached to library: {lib_copy}")
                
                # Update manifest.json
                mf_path = lib_path / "manifest.json"
                if mf_path.exists():
                    try:
                        mf_data = json.loads(mf_path.read_text(encoding="utf-8"))
                        if "domains" not in mf_data:
                            mf_data["domains"] = {}
                        if canon_branch not in mf_data["domains"]:
                            mf_data["domains"][canon_branch] = []
                        if asset_name not in mf_data["domains"][canon_branch]:
                            mf_data["domains"][canon_branch].append(asset_name)
                        if "assets" not in mf_data:
                            mf_data["assets"] = {}
                        mf_data["assets"][asset_name] = {
                            "key": asset_name,
                            "domain": canon_branch,
                            "title": query.title(),
                            "png_path": str(lib_copy.relative_to(REPO_ROOT)).replace("\\", "/"),
                            "accent_color": "#00E5FF",
                        }
                        mf_data["total_assets"] = len(mf_data["assets"])
                        mf_path.write_text(json.dumps(mf_data, indent=2), encoding="utf-8")
                    except Exception as mf_up_err:
                        logger.debug(f"[Visual Resolver] Manifest update note: {mf_up_err}")

            return {
                "path": str(dest_file),
                "source": "generated",
                "branch": canon_branch,
                "asset_name": asset_name,
            }
        except Exception as proc_err:
            logger.error(f"[Visual Resolver] Post-processing failed: {proc_err}")

    logger.warning(f"[Visual Resolver] Could not resolve or generate visual for '{query}'. Using SVG fallback.")
    return {
        "path": None,
        "source": "svg_fallback",
        "branch": canon_branch,
        "asset_name": asset_name,
    }


if __name__ == "__main__":
    import sys
    test_query = sys.argv[1] if len(sys.argv) > 1 else "cisco router"
    test_branch = sys.argv[2] if len(sys.argv) > 2 else "networking_cloud"
    res = resolve_visual(test_query, branch=test_branch, asset_name="test_output")
    print("\nResult:", json.dumps(res, indent=2))
