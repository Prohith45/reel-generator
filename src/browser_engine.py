"""
Browser Engine - Headless web proof capture & DOM element inspection
using `agent-browser` CLI with automatic Playwright Chromium fallback.
Replaces all legacy Selenium / undetected-chromedriver usage.
"""

import os
import json
import shutil
import logging
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

LINUX_CHROMIUM_FLAGS = [
    "--use-gl=angle",
    "--use-angle=vulkan",
    "--enable-webgl",
    "--disable-dev-shm-usage",
    "--no-sandbox",
]

LINUX_CHROMIUM_FALLBACK_FLAGS = [
    "--use-gl=egl",
    "--enable-webgl",
    "--disable-dev-shm-usage",
    "--no-sandbox",
]


def _parse_viewport(viewport: str) -> tuple[int, int]:
    try:
        parts = viewport.lower().strip().split("x")
        return int(parts[0]), int(parts[1])
    except Exception:
        return 1080, 940


def _run_agent_browser(args: list[str], timeout: float = 30.0) -> subprocess.CompletedProcess:
    ab_bin = shutil.which("agent-browser")
    if not ab_bin:
        raise FileNotFoundError("agent-browser CLI not found in PATH")
    return subprocess.run(
        [ab_bin, *args],
        capture_output=True,
        text=True,
        timeout=timeout,
        shell=False,
    )


def _playwright_capture_proof(
    url: str,
    out_path: Path,
    width: int,
    height: int,
    wait_ms: int,
    dark_mode: bool,
) -> str:
    from playwright.sync_api import sync_playwright

    color_scheme = "dark" if dark_mode else "light"
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True, args=LINUX_CHROMIUM_FLAGS)
        except Exception:
            browser = p.chromium.launch(headless=True, args=LINUX_CHROMIUM_FALLBACK_FLAGS)

        try:
            context = browser.new_context(
                viewport={"width": width, "height": height},
                color_scheme=color_scheme,
                device_scale_factor=1,
            )
            page = context.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            try:
                page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass
            if wait_ms > 0:
                page.wait_for_timeout(wait_ms)
            page.screenshot(path=str(out_path), full_page=False)
        finally:
            browser.close()

    if not out_path.exists() or out_path.stat().st_size == 0:
        raise RuntimeError(f"Playwright failed to save screenshot to {out_path}")
    return str(out_path)


def capture_web_proof(
    url: str,
    output_png: str,
    viewport: str = "1080x940",
    wait_ms: int = 1500,
    dark_mode: bool = True,
) -> str:
    """
    Capture a Style A real visual web proof screenshot.
    Primary: `agent-browser` CLI (`open` -> `set viewport` -> `wait` -> `screenshot` -> `close`).
    Fallback: Playwright headless Chromium.
    """
    out_path = Path(output_png).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    width, height = _parse_viewport(viewport)
    session_name = f"reel_proof_{os.getpid()}"

    try:
        open_args = ["--args", "--no-sandbox", "--session", session_name]
        if dark_mode:
            open_args += ["--color-scheme", "dark"]
        open_args += ["open", url]
        res = _run_agent_browser(open_args, timeout=30.0)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or res.stdout.strip() or "open failed")

        try:
            _run_agent_browser(
                ["--session", session_name, "set", "viewport", str(width), str(height)],
                timeout=15.0,
            )
            if wait_ms > 0:
                _run_agent_browser(["--session", session_name, "wait", str(wait_ms)], timeout=20.0)
            shot_res = _run_agent_browser(
                ["--session", session_name, "screenshot", str(out_path)],
                timeout=20.0,
            )
            if shot_res.returncode != 0 or not out_path.exists() or out_path.stat().st_size == 0:
                raise RuntimeError(shot_res.stderr.strip() or shot_res.stdout.strip() or "screenshot failed")
            logger.info(f"[BrowserEngine] agent-browser captured proof -> {out_path}")
            return str(out_path)
        finally:
            try:
                _run_agent_browser(["--session", session_name, "close"], timeout=10.0)
            except Exception:
                pass
    except Exception as exc:
        logger.warning(f"[BrowserEngine] agent-browser capture failed ({exc}); falling back to Playwright.")
        return _playwright_capture_proof(url, out_path, width, height, wait_ms, dark_mode)


def inspect_page_elements(url: str, wait_ms: int = 1000) -> Dict[str, Any]:
    """
    Inspect interactive elements on a live page using `agent-browser snapshot -i`.
    Falls back to Playwright DOM query if `agent-browser` fails.
    """
    session_name = f"reel_inspect_{os.getpid()}"
    try:
        res = _run_agent_browser(["--args", "--no-sandbox", "--session", session_name, "open", url], timeout=30.0)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or res.stdout.strip() or "open failed")
        try:
            if wait_ms > 0:
                _run_agent_browser(["--session", session_name, "wait", str(wait_ms)], timeout=15.0)
            snap = _run_agent_browser(["--session", session_name, "snapshot", "-i", "--json"], timeout=20.0)
            if snap.returncode != 0:
                snap = _run_agent_browser(["--session", session_name, "snapshot", "-i"], timeout=20.0)
            if snap.returncode != 0:
                raise RuntimeError(snap.stderr.strip() or "snapshot failed")
            raw = snap.stdout.strip()
            try:
                data = json.loads(raw)
                return {"engine": "agent-browser", "url": url, "snapshot": data}
            except json.JSONDecodeError:
                return {"engine": "agent-browser", "url": url, "snapshot_text": raw}
        finally:
            try:
                _run_agent_browser(["--session", session_name, "close"], timeout=10.0)
            except Exception:
                pass
    except Exception as exc:
        logger.warning(f"[BrowserEngine] agent-browser snapshot failed ({exc}); falling back to Playwright.")
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True, args=LINUX_CHROMIUM_FLAGS)
            except Exception:
                browser = p.chromium.launch(headless=True, args=LINUX_CHROMIUM_FALLBACK_FLAGS)
            try:
                page = browser.new_page()
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                if wait_ms > 0:
                    page.wait_for_timeout(wait_ms)
                elements = page.evaluate(
                    """() => Array.from(document.querySelectorAll('a,button,input,select,textarea,[role]'))
                    .slice(0, 100)
                    .map(el => ({
                        tag: el.tagName.toLowerCase(),
                        role: el.getAttribute('role') || '',
                        text: (el.innerText || el.value || '').trim().slice(0, 80),
                        id: el.id || '',
                        href: el.getAttribute('href') || ''
                    }))"""
                )
                return {"engine": "playwright", "url": url, "elements": elements}
            finally:
                browser.close()


if __name__ == "__main__":
    import sys
    from PIL import Image

    logging.basicConfig(level=logging.INFO)
    target_url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    target_png = sys.argv[2] if len(sys.argv) > 2 else "/tmp/ab_smoke.png"
    out = capture_web_proof(target_url, target_png)
    with Image.open(out) as im:
        print(f"Captured {out}: {im.size[0]}x{im.size[1]} ({Path(out).stat().st_size} bytes)")
