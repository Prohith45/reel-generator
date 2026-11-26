"""
Search Engine - Local SearXNG (Docker) primary + Gemini Search Grounding fallback.
Replaces DuckDuckGo scraping with clean JSON results for both web facts and image search.
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

import httpx
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DEFAULT_SEARXNG_URL = "http://127.0.0.1:8888"


def _resolve_searxng_search_endpoint(searxng_url: Optional[str] = None) -> str:
    """Normalize SEARXNG_URL into the /search endpoint URL."""
    raw = (searxng_url or os.getenv("SEARXNG_URL") or DEFAULT_SEARXNG_URL).strip()
    if not raw:
        raw = DEFAULT_SEARXNG_URL
    # Strip trailing slash or existing ?format=json query
    base = raw.split("?")[0].rstrip("/")
    if not base.endswith("/search"):
        base = f"{base}/search"
    return base


def _query_searxng(
    query: str,
    categories: str = "general",
    max_results: int = 6,
    timeout: float = 10.0,
) -> Optional[List[Dict[str, Any]]]:
    """Query local SearXNG JSON endpoint. Returns None if unreachable or failed."""
    endpoint = _resolve_searxng_search_endpoint()
    params = {
        "q": query,
        "format": "json",
        "categories": categories,
        "language": "en",
        "safesearch": 0,
    }
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            resp = client.get(endpoint, params=params)
            resp.raise_for_status()
            payload = resp.json()
        raw_results = payload.get("results") or []
        return raw_results[: max_results * 2] if categories == "images" else raw_results[:max_results]
    except Exception as exc:
        logger.warning(f"[SearchEngine] SearXNG unavailable at {endpoint} ({exc}); triggering fallback.")
        return None


def _gemini_grounded_fallback(
    query: str,
    mode: str = "web",
    max_results: int = 6,
) -> List[Dict[str, Any]]:
    """
    Tier 2 fallback using Gemini Search Grounding (google-genai + GEMINI_API_KEY).
    Used automatically when local SearXNG Docker is unreachable.
    """
    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if not api_key:
        logger.warning("[SearchEngine] GEMINI_API_KEY not set; cannot run Gemini grounding fallback.")
        return []

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        prompt = (
            f"Find factual, authoritative web sources and key details for: {query}"
            if mode == "web"
            else f"Find authoritative technical diagram/image pages for: {query}"
        )
        response = None
        last_exc = None
        for model_name in ("gemini-3.8-flash", "gemini-flash-latest"):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        tools=[types.Tool(google_search=types.GoogleSearch())],
                        temperature=0.2,
                    ),
                )
                break
            except Exception as model_exc:
                last_exc = model_exc
                logger.warning(f"[SearchEngine] Gemini grounding model '{model_name}' failed: {model_exc}")
        if response is None:
            raise last_exc or RuntimeError("All Gemini grounding models failed")

        results: List[Dict[str, Any]] = []
        candidates = getattr(response, "candidates", None) or []
        if candidates:
            gm = getattr(candidates[0], "grounding_metadata", None)
            chunks = getattr(gm, "grounding_chunks", None) or []
            for chunk in chunks:
                web_info = getattr(chunk, "web", None)
                if not web_info:
                    continue
                uri = getattr(web_info, "uri", "") or ""
                title = getattr(web_info, "title", "") or query
                if uri:
                    item: Dict[str, Any] = {
                        "title": title,
                        "url": uri,
                        "content": (response.text or "")[:300],
                        "source": "gemini_grounding",
                    }
                    if mode == "images":
                        item["image"] = uri
                    results.append(item)
                if len(results) >= max_results:
                    break

        if not results and getattr(response, "text", None):
            results.append({
                "title": query,
                "url": "",
                "content": response.text.strip(),
                "source": "gemini_grounding",
            })
        return results[:max_results]
    except Exception as exc:
        logger.warning(f"[SearchEngine] Gemini Search Grounding fallback failed: {exc}")
        return []


def search_web(query: str, max_results: int = 6) -> List[Dict[str, Any]]:
    """
    Search web facts via local SearXNG Docker (Tier 1) with Gemini Search Grounding fallback (Tier 2).

    Returns list of dicts with keys: title, url, content, engine/source.
    """
    raw = _query_searxng(query, categories="general", max_results=max_results)
    if raw is not None:
        normalized: List[Dict[str, Any]] = []
        for r in raw[:max_results]:
            normalized.append({
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", ""),
                "engine": r.get("engine", "searxng"),
                "source": "searxng",
            })
        return normalized

    return _gemini_grounded_fallback(query, mode="web", max_results=max_results)


def search_images(query: str, max_results: int = 6) -> List[Dict[str, Any]]:
    """
    Search images/diagrams via local SearXNG Docker (Tier 1) with Gemini Search Grounding fallback (Tier 2).

    Returns list of dicts with keys: title, image, url, thumbnail, source.
    """
    raw = _query_searxng(query, categories="images", max_results=max_results)
    if raw is not None:
        normalized: List[Dict[str, Any]] = []
        for r in raw:
            img_url = r.get("img_src") or r.get("image") or r.get("url") or ""
            if not img_url:
                continue
            normalized.append({
                "title": r.get("title", ""),
                "image": img_url,
                "url": r.get("url", img_url),
                "thumbnail": r.get("thumbnail_src") or r.get("thumbnail") or "",
                "engine": r.get("engine", "searxng"),
                "source": "searxng",
            })
            if len(normalized) >= max_results:
                break
        return normalized

    return _gemini_grounded_fallback(query, mode="images", max_results=max_results)


if __name__ == "__main__":
    import json
    logging.basicConfig(level=logging.INFO)
    print("=== WEB SEARCH TEST ===")
    w = search_web("stepper motor working principle", max_results=3)
    print(json.dumps(w, indent=2))
    print("=== IMAGE SEARCH TEST ===")
    im = search_images("stepper motor diagram", max_results=3)
    print(json.dumps(im, indent=2))
