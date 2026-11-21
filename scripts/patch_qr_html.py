#!/usr/bin/env python3
"""
Patches projects/qr_code_magic/index.html:
1. Adds image-proof-stage CSS
2. Upgrades #shot_07 to use the resolved dark-matted assets/voyager_spacecraft.png
3. Adds 30fps animation for Beat 7 in updateShot7(p)
4. Upgrades all sub-24px SVG text font sizes to at least 24px across Beats 1-9
5. Enhances host PNG loader with global host pack fallback
"""

import re
from pathlib import Path

HTML_PATH = Path("projects/qr_code_magic/index.html")
html = HTML_PATH.read_text(encoding="utf-8")

# 1. Add CSS for image-proof-stage if not present
if ".image-proof-stage" not in html:
    css_insert = """
    /* REUSABLE IMAGE PROOF STAGE (Hero Raster Visuals) */
    .image-proof-stage {
      position: relative;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }
    .image-proof-wrapper {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      transform-origin: center center;
      will-change: transform;
    }
    .hero-raster-img {
      max-width: 780px;
      max-height: 780px;
      object-fit: contain;
      filter: drop-shadow(0 0 35px rgba(0, 229, 255, 0.28));
    }
    .hero-overlay-svg {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
    }
"""
    html = html.replace(".shot-scene {", css_insert + "\n    .shot-scene {", 1)

# 2. Global host fallback
html = re.sub(
    r'<img id="host-png-explaining" class="host-png-img" src="assets/host_explaining.png"[^>]*>',
    '<img id="host-png-explaining" class="host-png-img" src="assets/host_explaining.png" onerror="if(!this.dataset.globalTried){this.dataset.globalTried=true;this.src=\'../../assets/host/host_explaining.png\';}else{window.__hostPngFailed=true;}" alt="explaining" />',
    html
)
html = re.sub(
    r'<img id="host-png-pointing" class="host-png-img" src="assets/host_pointing.png"[^>]*>',
    '<img id="host-png-pointing" class="host-png-img" src="assets/host_pointing.png" onerror="if(!this.dataset.globalTried){this.dataset.globalTried=true;this.src=\'../../assets/host/host_pointing.png\';}" alt="pointing" />',
    html
)
html = re.sub(
    r'<img id="host-png-shocked" class="host-png-img" src="assets/host_shocked.png"[^>]*>',
    '<img id="host-png-shocked" class="host-png-img" src="assets/host_shocked.png" onerror="if(!this.dataset.globalTried){this.dataset.globalTried=true;this.src=\'../../assets/host/host_shocked.png\';}" alt="shocked" />',
    html
)
html = re.sub(
    r'<img id="host-png-celebrating" class="host-png-img" src="assets/host_celebrating.png"[^>]*>',
    '<img id="host-png-celebrating" class="host-png-img" src="assets/host_celebrating.png" onerror="if(!this.dataset.globalTried){this.dataset.globalTried=true;this.src=\'../../assets/host/host_celebrating.png\';}" alt="celebrating" />',
    html
)

# 3. Replace #shot_07 with bespoke image-proof-stage for Voyager Spacecraft
new_shot_07 = """        <!-- ==================== SHOT 7: REED-SOLOMON (VOYAGER HERO STAGE) ==================== -->
        <div id="shot_07" class="shot-scene">
          <div class="image-proof-stage" id="shot7-proof-stage">
            <div class="image-proof-wrapper" id="shot7-img-wrapper">
              <img src="assets/voyager_spacecraft.png" class="hero-raster-img" id="shot7-hero-img" alt="NASA Voyager Deep Space Probe" />
            </div>
            <svg class="hero-overlay-svg" id="shot7-overlay-svg" viewBox="0 0 960 940" width="100%" height="100%">
              <defs>
                <filter id="glow-cyan-7" x="-20%" y="-20%" width="140%" height="140%">
                  <feGaussianBlur stdDeviation="8" result="blur" />
                  <feComposite in="SourceGraphic" in2="blur" operator="over" />
                </filter>
                <filter id="glow-red-7" x="-20%" y="-20%" width="140%" height="140%">
                  <feGaussianBlur stdDeviation="6" result="blur" />
                  <feComposite in="SourceGraphic" in2="blur" operator="over" />
                </filter>
              </defs>

              <!-- Top Technical Badge (Bold 28px) -->
              <g transform="translate(480, 55)">
                <rect x="-240" y="-30" width="480" height="60" rx="30" fill="rgba(0, 229, 255, 0.14)" stroke="#00E5FF" stroke-width="2" />
                <text x="0" y="10" font-family="'Space Grotesk', sans-serif" font-size="28" font-weight="700" fill="#00E5FF" text-anchor="middle">VOYAGER DEEP SPACE LINK</text>
              </g>

              <!-- Left Antenna Label & Radio Wave Arcs -->
              <g transform="translate(80, 150)">
                <path id="shot7-arc-1" d="M 120 180 A 60 60 0 0 1 120 300" fill="none" stroke="#00E5FF" stroke-width="4" stroke-linecap="round" filter="url(#glow-cyan-7)" />
                <path id="shot7-arc-2" d="M 155 150 A 90 90 0 0 1 155 330" fill="none" stroke="#00E5FF" stroke-width="3" stroke-linecap="round" stroke-dasharray="10 6" opacity="0.8" />
                <path id="shot7-arc-3" d="M 190 120 A 120 120 0 0 1 190 360" fill="none" stroke="#00E5FF" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="8 6" opacity="0.6" />
                
                <rect x="0" y="420" width="280" height="54" rx="12" fill="#0A121C" stroke="#00E5FF" stroke-width="2" />
                <text x="140" y="456" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700" text-anchor="middle">NASA VOYAGER (1977)</text>
              </g>

              <!-- Center: Corrupted Space Transmission Beam -->
              <g transform="translate(360, 360)">
                <line id="shot7-signal-line" x1="0" y1="0" x2="210" y2="0" stroke="#FF3B30" stroke-width="6" stroke-dasharray="14 8" filter="url(#glow-red-7)" />
                <polygon id="shot7-signal-head" points="225,0 205,-9 205,9" fill="#FF3B30" />
                <rect x="15" y="-50" width="190" height="40" rx="10" fill="rgba(255, 59, 48, 0.2)" stroke="#FF3B30" stroke-width="2" />
                <text x="110" y="-22" fill="#FF5252" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="800" text-anchor="middle">NOISY PACKETS</text>
              </g>

              <!-- Right: Reed-Solomon Decoder ASIC Box with GF(2^8) -->
              <g transform="translate(610, 230)">
                <rect x="0" y="0" width="290" height="270" rx="20" fill="#0D1824" stroke="#00E5FF" stroke-width="3" filter="url(#glow-cyan-7)" />
                <text x="145" y="52" fill="#FFFFFF" font-family="'Space Grotesk', sans-serif" font-size="26" font-weight="700" text-anchor="middle">REED-SOLOMON</text>
                <text x="145" y="88" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700" text-anchor="middle">DECODER ASIC</text>
                
                <rect x="25" y="115" width="240" height="85" rx="12" fill="#060C14" stroke="#00F5D4" stroke-width="2" />
                <text x="145" y="162" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="34" font-weight="800" text-anchor="middle">GF(2^8)</text>
                <text id="shot7-decode-status" x="145" y="235" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700" text-anchor="middle">STATUS: REPAIRING</text>
              </g>

              <!-- Bottom Reconstructed Clean Data Stream -->
              <g transform="translate(80, 680)">
                <rect x="0" y="0" width="800" height="100" rx="18" fill="#0A121C" stroke="#1E2F44" stroke-width="2" />
                <text x="40" y="60" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="26" font-weight="700">OUTPUT:</text>
                <text id="shot7-clean-stream" x="190" y="62" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="30" font-weight="800">10110010 11010111 [CLEAN]</text>
              </g>
            </svg>
          </div>
        </div>"""

html = re.sub(
    r'<div id="shot_07" class="shot-scene">.*?</div>\s*<!-- ==================== SHOT 8',
    new_shot_07 + "\n\n        <!-- ==================== SHOT 8",
    html,
    flags=re.DOTALL
)

# 4. Update updateShot7(p) in JavaScript
js_shot7 = """    function updateShot7(p) {
      // 1. 30fps push-in zoom and floating parallax on Voyager hero image
      const wrapper = document.getElementById('shot7-img-wrapper');
      if (wrapper) {
        const scale = 0.94 + 0.11 * p;
        const translateY = Math.sin(p * Math.PI * 2) * 6;
        wrapper.style.transform = `scale(${scale}) translateY(${translateY}px)`;
      }

      // 2. Pulsing radio waves from Voyager dish
      const arc1 = document.getElementById('shot7-arc-1');
      const arc2 = document.getElementById('shot7-arc-2');
      const arc3 = document.getElementById('shot7-arc-3');
      const wavePhase = (p * 5) % 1;
      if (arc1) arc1.style.opacity = Math.sin(wavePhase * Math.PI) * 0.9 + 0.1;
      if (arc2) arc2.style.opacity = Math.sin(((wavePhase + 0.33) % 1) * Math.PI) * 0.9 + 0.1;
      if (arc3) arc3.style.opacity = Math.sin(((wavePhase + 0.66) % 1) * Math.PI) * 0.9 + 0.1;

      // 3. Corrupted space beam dash animation
      const beam = document.getElementById('shot7-signal-line');
      if (beam) {
        beam.style.strokeDashoffset = -p * 150;
      }

      // 4. Decoder state transition at p >= 0.50
      const statusText = document.getElementById('shot7-decode-status');
      const cleanStream = document.getElementById('shot7-clean-stream');
      if (p >= 0.50) {
        if (statusText) {
          statusText.textContent = 'STATUS: 100% RESTORED';
          statusText.setAttribute('fill', '#00F5D4');
        }
        if (cleanStream) {
          cleanStream.textContent = '10110010 11010111 [RESTORED]';
          cleanStream.setAttribute('fill', '#00F5D4');
        }
      } else {
        if (statusText) {
          statusText.textContent = 'STATUS: REPAIRING BITS...';
          statusText.setAttribute('fill', '#FF9500');
        }
        if (cleanStream) {
          cleanStream.textContent = '1011???? ??010111 [RECONSTRUCTING]';
          cleanStream.setAttribute('fill', '#FF9500');
        }
      }
    }"""

html = re.sub(
    r'function updateShot7\(p\) \{.*?\}',
    js_shot7,
    html,
    flags=re.DOTALL
)

# 5. Upgrade all remaining font-size attributes in SVG that are < 24 to 24
def bump_font_size(match):
    val = int(match.group(1))
    if val < 24:
        return f'font-size="24"'
    return match.group(0)

html = re.sub(r'font-size="([0-9]+)"', bump_font_size, html)

HTML_PATH.write_text(html, encoding="utf-8")
print(f"Successfully patched {HTML_PATH} ({len(html)} bytes)")
