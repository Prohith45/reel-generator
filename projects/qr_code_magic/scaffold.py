import json
from pathlib import Path

# Load timeline
timeline_p = Path("projects/qr_code_magic/timeline.json")
with open(timeline_p, "r", encoding="utf-8") as f:
    tl = json.load(f)

duration = tl["duration"]
fps = tl["fps"]
shots_json = json.dumps(tl["shots"])

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>How QR Codes Still Scan When 30% Is Destroyed - Style A Studio</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=Inter:wght@400;600;800&family=JetBrains+Mono:wght@700;800&display=swap" rel="stylesheet">
  <style>
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    body {{
      width: 1080px;
      height: 1920px;
      background-color: #0c0e12;
      color: #ffffff;
      font-family: 'Inter', sans-serif;
      overflow: hidden;
      position: relative;
    }}

    .clip {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
    }}

    /* TECH GRID BACKGROUND & GLOW */
    .tech-bg {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      background-image: 
        linear-gradient(rgba(0, 229, 255, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 229, 255, 0.05) 1px, transparent 1px);
      background-size: 60px 60px;
      background-position: center center;
      z-index: 1;
    }}
    .glow-radial {{
      position: absolute;
      top: 25%;
      left: 50%;
      transform: translate(-50%, -50%);
      width: 900px;
      height: 900px;
      background: radial-gradient(circle, rgba(0, 229, 255, 0.12) 0%, rgba(0, 114, 255, 0.04) 50%, transparent 70%);
      pointer-events: none;
      z-index: 2;
    }}

    /* STRICT BOUNDED SAFE BOX STAGE CONTAINER (y = 280px to 1220px) */
    .stage-container {{
      position: absolute;
      top: 280px;
      left: 60px;
      width: 960px;
      height: 940px;
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      z-index: 5;
      pointer-events: none;
    }}

    .shot-scene {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      opacity: 0;
      pointer-events: none;
      filter: drop-shadow(0 25px 60px rgba(0, 0, 0, 0.9));
    }}

    /* PERSISTENT BOTTOM-RIGHT CARTOON HOST (safe zone: bottom 160px, right 25px) */
    #host-container {{
      position: absolute;
      bottom: 160px;
      right: 25px;
      width: 310px;
      height: 390px;
      z-index: 20;
      pointer-events: none;
      filter: drop-shadow(0 20px 40px rgba(0, 0, 0, 0.85));
      transition: transform 0.2s ease;
    }}

    .host-wrapper {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
    }}

    .host-png-img {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      object-fit: contain;
      display: none;
    }}

    [data-host-mode="png"] .host-svg-wrapper {{ display: none; }}
    [data-host-mode="svg"] .host-png-wrapper {{ display: none; }}

    [data-host-mode="png"][data-pose="explaining"] #host-png-explaining {{ display: block; }}
    [data-host-mode="png"][data-pose="pointing"] #host-png-pointing {{ display: block; }}
    [data-host-mode="png"][data-pose="shocked"] #host-png-shocked {{ display: block; }}
    [data-host-mode="png"][data-pose="celebrating"] #host-png-celebrating {{ display: block; }}
  </style>
</head>
<body data-fps="{fps}" data-duration="{duration:.2f}">
  <div id="root" data-composition-id="style-a-stage" data-no-timeline data-width="1080" data-height="1920" data-fps="{fps}" data-duration="{duration:.2f}">
    <div id="clip-main" class="clip" data-start="0" data-duration="{duration:.2f}" data-track-index="0">
      <div class="tech-bg"></div>
      <div class="glow-radial"></div>

      <!-- Full-Stage Floating Visual Stage (Strictly Bounded 960x940) -->
      <div class="stage-container">
        
        <!-- ==================== SHOT 1: 30% DESTROYED ==================== -->
        <div id="shot_01" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <defs>
              <filter id="glow-cyan" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="8" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
              <filter id="glow-red" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="8" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
              <filter id="glow-green" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="8" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
            </defs>

            <!-- Centered 21x21 QR Matrix Base Frame -->
            <g id="shot1-qr-group" transform="translate(230, 80)">
              <!-- Outer White/Dark Border Plate -->
              <rect x="0" y="0" width="500" height="500" rx="16" fill="#0C1420" stroke="#1F2F44" stroke-width="3" />
              
              <!-- 3 Corner Finder Patterns (7x7 modules each) -->
              <!-- Top-Left Finder -->
              <g transform="translate(30, 30)">
                <rect x="0" y="0" width="105" height="105" rx="8" fill="#FFFFFF" />
                <rect x="15" y="15" width="75" height="75" rx="4" fill="#0C1420" />
                <rect x="30" y="30" width="45" height="45" rx="2" fill="#FFFFFF" />
              </g>
              <!-- Top-Right Finder -->
              <g transform="translate(365, 30)">
                <rect x="0" y="0" width="105" height="105" rx="8" fill="#FFFFFF" />
                <rect x="15" y="15" width="75" height="75" rx="4" fill="#0C1420" />
                <rect x="30" y="30" width="45" height="45" rx="2" fill="#FFFFFF" />
              </g>
              <!-- Bottom-Left Finder -->
              <g transform="translate(30, 365)">
                <rect x="0" y="0" width="105" height="105" rx="8" fill="#FFFFFF" />
                <rect x="15" y="15" width="75" height="75" rx="4" fill="#0C1420" />
                <rect x="30" y="30" width="45" height="45" rx="2" fill="#FFFFFF" />
              </g>

              <!-- QR Data Grid (Simulated high-density modules) -->
              <g id="shot1-modules">
                <!-- Programmatically generated -->
              </g>

              <!-- Jagged Damage Tear Overlay (Right 30%) -->
              <path id="shot1-tear-mask" d="M 340 0 L 370 120 L 330 240 L 360 360 L 330 500 L 500 500 L 500 0 Z" 
                    fill="rgba(255, 59, 48, 0.45)" stroke="#FF3B30" stroke-width="3" filter="url(#glow-red)" opacity="0" />
              <text id="shot1-damage-label" x="420" y="260" fill="#FF3B30" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="800" text-anchor="middle" opacity="0">30% DAMAGED</text>

              <!-- Glowing Cyan Laser Scanner Line -->
              <g id="shot1-laser-group" transform="translate(0, 0)" opacity="0">
                <line x1="10" y1="0" x2="490" y2="0" stroke="#00E5FF" stroke-width="4" filter="url(#glow-cyan)" />
                <rect x="10" y="-15" width="480" height="15" fill="url(#laser-glow)" opacity="0.3" />
              </g>
            </g>

            <!-- Bottom Scan Success Badge Pill -->
            <g id="shot1-success-badge" transform="translate(230, 640)" opacity="0">
              <rect x="0" y="0" width="500" height="70" rx="14" fill="#0A1E14" stroke="#00F5D4" stroke-width="2.5" filter="url(#glow-green)" />
              <circle cx="50" cy="35" r="18" fill="#00F5D4" />
              <path d="M 42 35 L 48 41 L 58 29" stroke="#0A1E14" stroke-width="4" fill="none" stroke-linecap="round" />
              <text x="85" y="43" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800">SCAN SUCCESS: 100% RECOVERED</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 2: FINDER SQUARES ==================== -->
        <div id="shot_02" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Rotating QR Code with Glowing Corner Brackets -->
            <g id="shot2-qr-rotator" transform="translate(480, 360)">
              <!-- QR Base plate 440x440 centered at 0,0 -->
              <g transform="translate(-220, -220)">
                <rect x="0" y="0" width="440" height="440" rx="16" fill="#0B121C" stroke="#1F2F44" stroke-width="2" />
                
                <!-- 3 Cyan Finder Squares with Corner Brackets -->
                <!-- Top-Left -->
                <g transform="translate(25, 25)">
                  <rect x="0" y="0" width="90" height="90" rx="6" fill="#0C1A28" stroke="#00E5FF" stroke-width="3" filter="url(#glow-cyan)" />
                  <rect x="25" y="25" width="40" height="40" rx="3" fill="#00E5FF" filter="url(#glow-cyan)" />
                  <!-- Target Brackets -->
                  <path d="M -8 15 L -8 -8 L 15 -8" stroke="#00E5FF" stroke-width="3" fill="none" />
                  <path d="M 98 15 L 98 -8 L 75 -8" stroke="#00E5FF" stroke-width="3" fill="none" />
                  <path d="M -8 75 L -8 98 L 15 98" stroke="#00E5FF" stroke-width="3" fill="none" />
                </g>

                <!-- Top-Right -->
                <g transform="translate(325, 25)">
                  <rect x="0" y="0" width="90" height="90" rx="6" fill="#0C1A28" stroke="#00E5FF" stroke-width="3" filter="url(#glow-cyan)" />
                  <rect x="25" y="25" width="40" height="40" rx="3" fill="#00E5FF" filter="url(#glow-cyan)" />
                  <path d="M -8 15 L -8 -8 L 15 -8" stroke="#00E5FF" stroke-width="3" fill="none" />
                  <path d="M 98 15 L 98 -8 L 75 -8" stroke="#00E5FF" stroke-width="3" fill="none" />
                  <path d="M 98 75 L 98 98 L 75 98" stroke="#00E5FF" stroke-width="3" fill="none" />
                </g>

                <!-- Bottom-Left -->
                <g transform="translate(25, 325)">
                  <rect x="0" y="0" width="90" height="90" rx="6" fill="#0C1A28" stroke="#00E5FF" stroke-width="3" filter="url(#glow-cyan)" />
                  <rect x="25" y="25" width="40" height="40" rx="3" fill="#00E5FF" filter="url(#glow-cyan)" />
                  <path d="M -8 15 L -8 -8 L 15 -8" stroke="#00E5FF" stroke-width="3" fill="none" />
                  <path d="M -8 75 L -8 98 L 15 98" stroke="#00E5FF" stroke-width="3" fill="none" />
                  <path d="M 98 75 L 98 98 L 75 98" stroke="#00E5FF" stroke-width="3" fill="none" />
                </g>

                <g id="shot2-inner-dots">
                  <!-- Generated dots -->
                </g>
              </g>
            </g>

            <!-- Bottom Telemetry HUD -->
            <g transform="translate(140, 680)">
              <rect x="0" y="0" width="680" height="150" rx="16" fill="#090E16" stroke="#00E5FF" stroke-width="2" />
              <text x="35" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="700">CAMERA POSE ESTIMATION (ORIENTATION MATRIX)</text>
              
              <rect x="35" y="60" width="280" height="65" rx="8" fill="#05080E" stroke="#1B283A" stroke-width="1.5" />
              <text x="50" y="90" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">TILT ANGLE (θ):</text>
              <text id="shot2-angle-text" x="50" y="115" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="800">28.0°</text>

              <rect x="345" y="60" width="300" height="65" rx="8" fill="#05080E" stroke="#1B283A" stroke-width="1.5" />
              <text x="360" y="90" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">FINDER DETECTION:</text>
              <text id="shot2-finder-status" x="360" y="115" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800">3 / 3 LOCKED (0°)</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 3: WARP CORRECTION ==================== -->
        <div id="shot_03" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Skewed / Warping QR Grid -->
            <g id="shot3-warp-group" transform="translate(230, 80)">
              <rect x="0" y="0" width="500" height="500" rx="16" fill="#0C131D" stroke="#1F2F44" stroke-width="2.5" />
              
              <!-- Regular Finders -->
              <rect x="30" y="30" width="90" height="90" rx="6" fill="#0C1A28" stroke="#FFFFFF" stroke-width="2" />
              <rect x="380" y="30" width="90" height="90" rx="6" fill="#0C1A28" stroke="#FFFFFF" stroke-width="2" />
              <rect x="30" y="380" width="90" height="90" rx="6" fill="#0C1A28" stroke="#FFFFFF" stroke-width="2" />

              <!-- Bottom-Right Alignment Pattern (Amber Pulsing) -->
              <g id="shot3-align-sq" transform="translate(380, 380)">
                <rect x="0" y="0" width="70" height="70" rx="4" fill="#1C1408" stroke="#FF9500" stroke-width="3" filter="url(#glow-amber)" />
                <rect x="15" y="15" width="40" height="40" rx="2" fill="#0C131D" stroke="#FF9500" stroke-width="2" />
                <rect x="25" y="25" width="20" height="20" rx="1" fill="#FF9500" filter="url(#glow-amber)" />
                <!-- Pulsing ring -->
                <circle id="shot3-align-pulse" cx="35" cy="35" r="45" fill="none" stroke="#FF9500" stroke-width="2" opacity="0.8" />
              </g>

              <g id="shot3-grid-lines">
                <!-- Distorted / straightened grid lines -->
              </g>
            </g>

            <!-- Bottom Telemetry HUD -->
            <g transform="translate(140, 680)">
              <rect x="0" y="0" width="680" height="150" rx="16" fill="#090E16" stroke="#FF9500" stroke-width="2" />
              <text x="35" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="700">PERSPECTIVE CORRECTION ENGINE</text>
              
              <rect x="35" y="60" width="280" height="65" rx="8" fill="#05080E" stroke="#251C0C" stroke-width="1.5" />
              <text x="50" y="88" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">ALIGNMENT PATTERN:</text>
              <text x="50" y="114" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800">5x5 ANCHOR LOCKED</text>

              <rect x="345" y="60" width="300" height="65" rx="8" fill="#05080E" stroke="#1F2F44" stroke-width="1.5" />
              <text x="360" y="88" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">HOMOGRAPHY MESH:</text>
              <text id="shot3-warp-status" x="360" y="114" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800">WARPING ➔ 100% PLANAR</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 4: ZIGZAG BYTES ==================== -->
        <div id="shot_04" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- QR Grid with 2-Column Serpentine Path -->
            <g transform="translate(230, 60)">
              <rect x="0" y="0" width="500" height="500" rx="16" fill="#0A0E14" stroke="#1A2534" stroke-width="2.5" />
              
              <!-- 3 Finders -->
              <rect x="25" y="25" width="90" height="90" fill="#FFFFFF" opacity="0.3" />
              <rect x="385" y="25" width="90" height="90" fill="#FFFFFF" opacity="0.3" />
              <rect x="25" y="385" width="90" height="90" fill="#FFFFFF" opacity="0.3" />

              <!-- Serpentine Zigzag Path (Column 20-21 up, Column 18-19 down) -->
              <path id="shot4-snake-path" d="M 460 480 L 460 130 L 415 130 L 415 480 L 370 480 L 370 130" 
                    fill="none" stroke="#00E5FF" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" opacity="0.25" />
              
              <!-- Active Glowing Snake Head (progress p) -->
              <circle id="shot4-snake-head" cx="460" cy="480" r="16" fill="#00E5FF" filter="url(#glow-cyan)" />

              <!-- Labeled 8-bit byte clusters -->
              <g id="shot4-byte-clusters">
                <!-- Rendered in JS -->
              </g>
            </g>

            <!-- Bottom Live Binary Byte Stream Readout -->
            <g transform="translate(140, 620)">
              <rect x="0" y="0" width="680" height="210" rx="16" fill="#070C12" stroke="#00E5FF" stroke-width="2" />
              <text x="35" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="700">INTERLEAVED 8-BIT BYTE STREAM (ZIGZAG ORDER)</text>
              
              <rect x="35" y="60" width="610" height="60" rx="8" fill="#03060A" stroke="#1A2636" stroke-width="1.5" />
              <text id="shot4-byte-stream" x="50" y="98" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="800" letter-spacing="4">01101000 01110100 01110100 01110000</text>
              
              <text x="35" y="155" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14">ENCODED PAYLOAD:</text>
              <text id="shot4-decoded-str" x="195" y="155" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">"http..."</text>
              <text x="35" y="185" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="700">READ DIRECTION: 2-COLUMN BOTTOM-RIGHT ➔ UPWARD ZIGZAG</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 5: PIXEL MASKING ==================== -->
        <div id="shot_05" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Left: Clumped QR code being unmasked -->
            <g transform="translate(70, 100)">
              <rect x="0" y="0" width="460" height="460" rx="14" fill="#0B1018" stroke="#1E2A3C" stroke-width="2" />
              
              <!-- 3 Finders -->
              <rect x="20" y="20" width="80" height="80" fill="#FFFFFF" />
              <rect x="360" y="20" width="80" height="80" fill="#FFFFFF" />
              <rect x="20" y="360" width="80" height="80" fill="#FFFFFF" />

              <!-- Problematic Black Clump (Center) -->
              <rect id="shot5-solid-blob" x="160" y="160" width="140" height="140" fill="#000000" stroke="#FF3B30" stroke-width="2" />
              <text id="shot5-blob-tag" x="230" y="235" fill="#FF3B30" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800" text-anchor="middle">SOLID BLOB</text>

              <!-- Sliding XOR Mask Grid Overlay -->
              <g id="shot5-mask-sweep" transform="translate(0, 0)">
                <rect id="shot5-mask-rect" x="0" y="0" width="0" height="460" fill="rgba(0, 229, 255, 0.25)" stroke="#00E5FF" stroke-width="3" />
              </g>
            </g>

            <!-- Right: XOR Mask Telemetry & Balance Meter -->
            <g transform="translate(560, 100)">
              <rect x="0" y="0" width="330" height="460" rx="14" fill="#090E16" stroke="#00E5FF" stroke-width="2" />
              <text x="30" y="45" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="800">XOR MASK EVALUATION</text>
              
              <g transform="translate(25, 80)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">ACTIVE PATTERN:</text>
                <text x="0" y="25" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">MASK 011 · XOR</text>
              </g>

              <g transform="translate(25, 160)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">FORMULA:</text>
                <text x="0" y="25" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700">(row + col) % 3 == 0</text>
              </g>

              <g transform="translate(25, 240)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">CONTRAST SCORE:</text>
                <text id="shot5-contrast-score" x="0" y="32" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="800">41%</text>
              </g>

              <g transform="translate(25, 340)">
                <rect id="shot5-status-pill" x="0" y="0" width="280" height="50" rx="8" fill="#1C1014" stroke="#FF3B30" stroke-width="1.5" />
                <text id="shot5-status-text" x="140" y="31" fill="#FF3B30" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800" text-anchor="middle">BLOB PENALTY: HIGH</text>
              </g>
            </g>

            <!-- Bottom Explanation Banner -->
            <g transform="translate(70, 600)">
              <rect x="0" y="0" width="820" height="110" rx="14" fill="#0A121A" stroke="#1F2F44" stroke-width="2" />
              <text x="40" y="45" fill="#FFFFFF" font-family="'Space Grotesk', sans-serif" font-size="18" font-weight="700">Optical Camera Sensor Protection</text>
              <text x="40" y="78" fill="#8E9DAE" font-family="'Inter', sans-serif" font-size="15">XOR masking prevents large white or black islands, guaranteeing 50/50 light distribution.</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 6: BACKUP MATH ==================== -->
        <div id="shot_06" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Color-Split QR Matrix (70% Cyan Data / 30% Amber Parity) -->
            <g transform="translate(240, 60)">
              <rect x="0" y="0" width="480" height="480" rx="16" fill="#0C121A" stroke="#1F2E40" stroke-width="2.5" />
              
              <!-- 3 Finders -->
              <rect x="25" y="25" width="80" height="80" fill="#FFFFFF" />
              <rect x="375" y="25" width="80" height="80" fill="#FFFFFF" />
              <rect x="25" y="375" width="80" height="80" fill="#FFFFFF" />

              <!-- Modules divided programmatically into Cyan Data vs Amber ECC -->
              <g id="shot6-split-modules">
                <!-- Rendered in JS -->
              </g>
            </g>

            <!-- Split Ratio Meter (Bottom) -->
            <g transform="translate(140, 580)">
              <rect x="0" y="0" width="680" height="230" rx="16" fill="#080C14" stroke="#1F2F44" stroke-width="2" />
              <text x="40" y="45" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="700">QR MODULE STORAGE ALLOCATION (LEVEL H)</text>
              
              <!-- Dual Color Progress Bar -->
              <g transform="translate(40, 70)">
                <rect x="0" y="0" width="600" height="40" rx="8" fill="#0C141E" />
                <rect id="shot6-bar-data" x="0" y="0" width="420" height="40" rx="8" fill="#00E5FF" filter="url(#glow-cyan)" />
                <rect id="shot6-bar-ecc" x="420" y="0" width="180" height="40" rx="8" fill="#FF9500" filter="url(#glow-amber)" />
              </g>

              <!-- Labels -->
              <text x="40" y="145" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800">70% PAYLOAD DATA</text>
              <text x="640" y="145" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800" text-anchor="end">30% BACKUP PARITY</text>

              <g transform="translate(40, 170)">
                <rect x="0" y="0" width="600" height="38" rx="6" fill="#0F1622" stroke="#1E2C3E" stroke-width="1.5" />
                <text x="300" y="24" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="700" text-anchor="middle">EVERY 70 DATA BYTES ARE PROTECTED BY 30 POLYNOMIAL BYTES</text>
              </g>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 7: REED-SOLOMON ==================== -->
        <div id="shot_07" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Voyager 1 Probe Vector Diagram -->
            <g transform="translate(80, 50)">
              <rect x="0" y="0" width="800" height="520" rx="16" fill="#05080E" stroke="#152030" stroke-width="2" />
              
              <!-- Starfield background dots -->
              <g fill="#FFFFFF" opacity="0.4">
                <circle cx="50" cy="80" r="1.5" /><circle cx="180" cy="40" r="1" /><circle cx="340" cy="90" r="2" />
                <circle cx="700" cy="120" r="1.5" /><circle cx="620" cy="450" r="1" /><circle cx="120" cy="460" r="2" />
              </g>

              <!-- Voyager 1 Probe (Left) -->
              <g transform="translate(60, 160)">
                <!-- High-gain reflector dish -->
                <ellipse cx="90" cy="100" rx="70" ry="90" fill="#1C2534" stroke="#4A5C74" stroke-width="3" />
                <circle cx="90" cy="100" r="18" fill="#FFD700" />
                <!-- Feed horns -->
                <line x1="90" y1="100" x2="160" y2="100" stroke="#8E9DAE" stroke-width="4" />
                <circle cx="160" cy="100" r="8" fill="#00E5FF" />
                <!-- Bus chassis -->
                <rect x="20" y="70" width="60" height="60" fill="#243042" stroke="#00E5FF" stroke-width="2" />
                <!-- Golden record -->
                <circle cx="50" cy="100" r="22" fill="#D4AF37" stroke="#85681A" stroke-width="2" />
                <text x="90" y="215" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700" text-anchor="middle">VOYAGER 1 (1977)</text>
              </g>

              <!-- Space Cosmic Noise Transmission Beam -->
              <g transform="translate(300, 240)">
                <line x1="0" y1="20" x2="220" y2="20" stroke="#FF3B30" stroke-width="4" stroke-dasharray="10,6" filter="url(#glow-red)" />
                <text x="110" y="5" fill="#FF3B30" font-family="'JetBrains Mono', monospace" font-size="12" font-weight="800" text-anchor="middle">NOISY SPACE BEAM</text>
              </g>

              <!-- Reed-Solomon Decoder Chip Block (Right) -->
              <g transform="translate(540, 150)">
                <rect x="0" y="0" width="200" height="220" rx="14" fill="#0D1824" stroke="#00E5FF" stroke-width="3" filter="url(#glow-cyan)" />
                <text x="100" y="45" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800" text-anchor="middle">REED-SOLOMON</text>
                <text x="100" y="70" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700" text-anchor="middle">DECODER ASIC</text>
                <rect x="25" y="100" width="150" height="80" rx="8" fill="#060C14" stroke="#1F2F44" stroke-width="1.5" />
                <text x="100" y="135" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800" text-anchor="middle">GF(256)</text>
                <text x="100" y="165" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="12" text-anchor="middle">GALOIS FIELD MATH</text>
              </g>
            </g>

            <!-- Bottom Historic Continuity Badge -->
            <g transform="translate(80, 600)">
              <rect x="0" y="0" width="800" height="150" rx="16" fill="#0A121C" stroke="#1E2F44" stroke-width="2" />
              <text x="40" y="45" fill="#00E5FF" font-family="'Space Grotesk', sans-serif" font-size="20" font-weight="700">NASA Voyager Math Inside Every Smartphone</text>
              <text x="40" y="80" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="15">Invented by Irving Reed & Gustave Solomon (1960).</text>
              <text x="40" y="112" fill="#8E9DAE" font-family="'Inter', sans-serif" font-size="14">Recovers lost interstellar telemetry packets and obscured QR restaurant menus alike.</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 8: LIVE RECOVERY ==================== -->
        <div id="shot_08" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Left: Zoomed 6x6 QR Macro Grid with Damaged '?' Cells -->
            <g transform="translate(80, 80)">
              <rect x="0" y="0" width="460" height="460" rx="16" fill="#0A0E16" stroke="#1E2A3A" stroke-width="2" />
              <text x="230" y="40" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700" text-anchor="middle">DAMAGED QR SECTOR (6x6 MACRO)</text>
              
              <!-- 36 Grid Cells -->
              <g id="shot8-macro-cells" transform="translate(50, 70)">
                <!-- Generated in JS -->
              </g>
            </g>

            <!-- Right: Live Polynomial Solver HUD -->
            <g transform="translate(570, 80)">
              <rect x="0" y="0" width="310" height="460" rx="16" fill="#0C1420" stroke="#00E5FF" stroke-width="2" />
              <text x="30" y="45" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="800">POLYNOMIAL SOLVER</text>
              
              <g transform="translate(25, 80)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">ERROR LOCATOR:</text>
                <text id="shot8-poly-eq" x="0" y="30" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="800">Λ(x) = 1 + λ₁x + λ₂x²</text>
              </g>

              <g transform="translate(25, 170)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">SYNDROME MATRIX:</text>
                <text id="shot8-syndrome" x="0" y="30" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">S₀..S₁₅ CALCULATED</text>
              </g>

              <g transform="translate(25, 260)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">ERASURE STATUS:</text>
                <text id="shot8-erasure-count" x="0" y="32" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="800">5 MISSING BITS</text>
              </g>

              <g transform="translate(25, 350)">
                <rect id="shot8-solve-badge" x="0" y="0" width="260" height="55" rx="8" fill="#1C140A" stroke="#FF9500" stroke-width="1.5" />
                <text id="shot8-solve-text" x="130" y="34" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800" text-anchor="middle">SOLVING FOR ROOTS...</text>
              </g>
            </g>

            <!-- Bottom Restored Status Badge -->
            <g transform="translate(80, 580)">
              <rect x="0" y="0" width="800" height="150" rx="16" fill="#080F16" stroke="#00F5D4" stroke-width="2" />
              <text x="40" y="45" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800">100% BIT-PERFECT RECONSTRUCTION</text>
              <text x="40" y="80" fill="#FFFFFF" font-family="'Space Grotesk', sans-serif" font-size="16">Your camera does not guess missing pixels.</text>
              <text x="40" y="112" fill="#8E9DAE" font-family="'Inter', sans-serif" font-size="14">It mathematically deduces the exact missing bytes from polynomial redundancy.</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 9: NASA IN YOUR POCKET ==================== -->
        <div id="shot_09" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Phone Viewfinder Frame (Top) -->
            <g transform="translate(200, 30)">
              <rect x="0" y="0" width="560" height="480" rx="20" fill="#070B10" stroke="#1F2F44" stroke-width="2.5" />
              
              <!-- 4 Viewfinder Corner Reticles -->
              <path d="M 20 60 L 20 20 L 60 20" stroke="#00E5FF" stroke-width="4" fill="none" />
              <path d="M 540 60 L 540 20 L 500 20" stroke="#00E5FF" stroke-width="4" fill="none" />
              <path d="M 20 420 L 20 460 L 60 460" stroke="#00E5FF" stroke-width="4" fill="none" />
              <path d="M 540 420 L 540 460 L 500 460" stroke="#00E5FF" stroke-width="4" fill="none" />

              <!-- Restored Pristine QR Code inside Viewfinder -->
              <g transform="translate(105, 65)">
                <rect x="0" y="0" width="350" height="350" rx="12" fill="#0C1420" stroke="#00E5FF" stroke-width="2" filter="url(#glow-cyan)" />
                <rect x="25" y="25" width="70" height="70" fill="#FFFFFF" />
                <rect x="255" y="25" width="70" height="70" fill="#FFFFFF" />
                <rect x="25" y="255" width="70" height="70" fill="#FFFFFF" />
                <g id="shot9-final-dots">
                  <!-- Generated dots -->
                </g>
              </g>

              <!-- Central Cyan Scan Lock Beam -->
              <line x1="40" y1="240" x2="520" y2="240" stroke="#00F5D4" stroke-width="3" filter="url(#glow-green)" />
            </g>

            <!-- Bottom Telemetry HUD & Latency Dial -->
            <g transform="translate(140, 540)">
              <rect x="0" y="0" width="680" height="280" rx="18" fill="#070C14" stroke="#00E5FF" stroke-width="2" filter="url(#glow-cyan)" />
              
              <!-- Left: Radial Progress Ring -->
              <g transform="translate(150, 140)">
                <circle cx="0" cy="0" r="75" fill="none" stroke="#121C2A" stroke-width="14" />
                <circle id="shot9-radial-ring" cx="0" cy="0" r="75" fill="none" stroke="#00F5D4" stroke-width="14"
                        stroke-linecap="round" stroke-dasharray="471.24" stroke-dashoffset="471.24" transform="rotate(-90)" filter="url(#glow-green)" />
                <text id="shot9-ring-text" x="0" y="10" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="800" text-anchor="middle">0%</text>
              </g>

              <!-- Right: Decode Telemetry -->
              <g transform="translate(270, 50)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700">SOLVER SPEED:</text>
                <text id="shot9-latency-text" x="0" y="38" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="34" font-weight="800">0.0 ms</text>

                <text x="0" y="90" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">RESOLVED TARGET:</text>
                <rect x="0" y="102" width="370" height="42" rx="6" fill="#0A1624" stroke="#1F334E" stroke-width="1.5" />
                <text x="15" y="129" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800">https://menu.restaurant.com</text>

                <text x="0" y="175" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="12">DEEP-SPACE ALGORITHM EXECUTED ON EMBEDDED ARM SOC</text>
              </g>
            </g>
          </svg>
        </div>

      </div>

      <!-- Persistent Bottom-Right Cartoon Host (SVG with PNG Fallback) -->
      <div id="host-container" data-pose="shocked" data-host-mode="svg">
        <div class="host-png-wrapper">
          <img id="host-png-explaining" class="host-png-img" src="assets/host_explaining.png" alt="explaining" onerror="window.__hostPngFailed=true;" />
          <img id="host-png-pointing" class="host-png-img" src="assets/host_pointing.png" alt="pointing" />
          <img id="host-png-shocked" class="host-png-img" src="assets/host_shocked.png" alt="shocked" />
          <img id="host-png-celebrating" class="host-png-img" src="assets/host_celebrating.png" alt="celebrating" />
        </div>
        <div class="host-svg-wrapper">
          <svg viewBox="0 0 400 500" width="100%" height="100%">
            <defs>
              <linearGradient id="host-skin" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#FFDFC4" />
                <stop offset="100%" stop-color="#E2B18A" />
              </linearGradient>
              <linearGradient id="host-suit" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#1B263B" />
                <stop offset="100%" stop-color="#0D1522" />
              </linearGradient>
            </defs>

            <!-- Torso / Shoulders -->
            <path d="M 100 370 Q 200 350 300 370 L 340 500 L 60 500 Z" fill="url(#host-suit)" stroke="#00E5FF" stroke-width="2" />
            <path d="M 160 370 L 200 420 L 240 370 Z" fill="#0C121A" />
            
            <!-- Neck & Head -->
            <rect x="175" y="320" width="50" height="55" rx="6" fill="url(#host-skin)" />
            <circle cx="120" cy="250" r="18" fill="url(#host-skin)" />
            <circle cx="280" cy="250" r="18" fill="url(#host-skin)" />
            <ellipse cx="200" cy="240" rx="80" ry="95" fill="url(#host-skin)" />
            
            <!-- Hair -->
            <path d="M 115 210 C 100 120 180 100 200 100 C 220 100 300 120 285 210 C 270 150 250 140 200 140 C 150 140 130 150 115 210 Z" fill="#2B1E16" />

            <!-- Cyan Visor Sunglasses -->
            <path d="M 135 220 Q 200 210 265 220 L 260 255 Q 200 270 140 255 Z" fill="#09101A" stroke="#00E5FF" stroke-width="4" filter="url(#glow-cyan)" />
            <line x1="195" y1="225" x2="205" y2="225" stroke="#00E5FF" stroke-width="4" />

            <!-- Mouth -->
            <path d="M 175 295 Q 200 315 225 295" stroke="#333" stroke-width="4" fill="none" stroke-linecap="round" />

            <!-- Poses -->
            <g id="pose-explaining" class="avatar-pose" style="display:none;">
              <path d="M 100 380 Q 40 410 60 460" stroke="#FF9500" stroke-width="20" stroke-linecap="round" fill="none" />
              <path d="M 300 380 Q 360 410 340 460" stroke="#FF9500" stroke-width="20" stroke-linecap="round" fill="none" />
            </g>
            <g id="pose-pointing" class="avatar-pose" style="display:none;">
              <path d="M 100 380 Q 60 420 80 470" stroke="#FF9500" stroke-width="20" stroke-linecap="round" fill="none" />
              <path d="M 300 380 Q 340 300 260 190" stroke="#00E5FF" stroke-width="22" stroke-linecap="round" fill="none" />
              <circle cx="250" cy="180" r="10" fill="#00E5FF" filter="url(#glow-cyan)" />
            </g>
            <g id="pose-shocked" class="avatar-pose">
              <path d="M 100 380 Q 50 320 80 240" stroke="#FF3B30" stroke-width="20" stroke-linecap="round" fill="none" />
              <path d="M 300 380 Q 350 320 320 240" stroke="#FF3B30" stroke-width="20" stroke-linecap="round" fill="none" />
              <circle cx="200" cy="305" r="10" fill="#222" />
            </g>
            <g id="pose-celebrating" class="avatar-pose" style="display:none;">
              <path d="M 100 380 Q 40 340 30 270" stroke="#00F5D4" stroke-width="20" stroke-linecap="round" fill="none" />
              <path d="M 300 380 Q 360 340 370 270" stroke="#00F5D4" stroke-width="20" stroke-linecap="round" fill="none" />
            </g>
          </svg>
        </div>
      </div>

    </div>
  </div>

  <script>
    const shots = {shots_json};

    function clamp(val, min, max) {{
      return Math.max(min, Math.min(max, val));
    }}
    function easeOutCubic(x) {{
      return 1 - Math.pow(1 - x, 3);
    }}
    function easeInOutQuad(x) {{
      return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
    }}

    // Populate Shot 1 simulated modules
    const s1Mod = document.getElementById('shot1-modules');
    if (s1Mod) {{
      let mSvg = '';
      for (let r = 0; r < 21; r++) {{
        for (let c = 0; c < 21; c++) {{
          if ((r < 7 && c < 7) || (r < 7 && c > 13) || (r > 13 && c < 7)) continue;
          if ((r * 7 + c * 13) % 3 === 0) {{
            const x = 30 + c * 21;
            const y = 30 + r * 21;
            mSvg += `<rect x="${{x}}" y="${{y}}" width="17" height="17" rx="2" fill="#FFFFFF" opacity="0.85" />`;
          }}
        }}
      }}
      s1Mod.innerHTML = mSvg;
    }}

    // Populate Shot 6 split modules (70% Cyan vs 30% Amber)
    const s6Mod = document.getElementById('shot6-split-modules');
    if (s6Mod) {{
      let mSvg = '';
      for (let r = 0; r < 21; r++) {{
        for (let c = 0; c < 21; c++) {{
          if ((r < 7 && c < 7) || (r < 7 && c > 13) || (r > 13 && c < 7)) continue;
          const x = 30 + c * 20;
          const y = 30 + r * 20;
          const isEcc = c >= 14; // right 30% is ECC parity
          const col = isEcc ? '#FF9500' : '#00E5FF';
          const op = ((r * 11 + c * 7) % 2 === 0) ? 0.9 : 0.2;
          mSvg += `<rect x="${{x}}" y="${{y}}" width="16" height="16" rx="2" fill="${{col}}" opacity="${{op}}" />`;
        }}
      }}
      s6Mod.innerHTML = mSvg;
    }}

    // Populate Shot 8 macro 6x6 damaged cells
    const s8Cells = document.getElementById('shot8-macro-cells');
    if (s8Cells) {{
      let cSvg = '';
      const damaged = [7, 14, 15, 22, 27];
      for (let i = 0; i < 36; i++) {{
        const r = Math.floor(i / 6);
        const c = i % 6;
        const x = c * 60;
        const y = r * 60;
        if (damaged.includes(i)) {{
          cSvg += `
            <g id="shot8-cell-${{i}}" transform="translate(${{x}}, ${{y}})">
              <rect class="s8-rect" x="0" y="0" width="52" height="52" rx="6" fill="#2A1014" stroke="#FF3B30" stroke-width="2" />
              <text class="s8-txt" x="26" y="34" fill="#FF3B30" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="800" text-anchor="middle">?</text>
            </g>
          `;
        }} else {{
          const isBlack = (i % 2 === 0);
          const f = isBlack ? '#00E5FF' : '#1A2534';
          cSvg += `<rect x="${{x}}" y="${{y}}" width="52" height="52" rx="6" fill="${{f}}" />`;
        }}
      }}
      s8Cells.innerHTML = cSvg;
    }}

    // Populate Shot 9 final dots
    const s9Dots = document.getElementById('shot9-final-dots');
    if (s9Dots) {{
      let dSvg = '';
      for (let r = 0; r < 14; r++) {{
        for (let c = 0; c < 14; c++) {{
          if ((r * 5 + c * 9) % 3 === 0) {{
            dSvg += `<rect x="${{25 + c * 21}}" y="${{25 + r * 21}}" width="16" height="16" rx="3" fill="#00E5FF" opacity="0.8" />`;
          }}
        }}
      }}
      s9Dots.innerHTML = dSvg;
    }}

    // ==================== SHOT ANIMATION TICK FUNCTIONS ====================
    function updateShot1(p) {{
      const tear = document.getElementById('shot1-tear-mask');
      const dmgLabel = document.getElementById('shot1-damage-label');
      const laser = document.getElementById('shot1-laser-group');
      const badge = document.getElementById('shot1-success-badge');

      // Tear wipe (p: 0.10 -> 0.45)
      if (p >= 0.10) {{
        const tP = easeOutCubic(clamp((p - 0.10) / 0.35, 0, 1));
        if (tear) {{ tear.style.opacity = tP; }}
        if (dmgLabel) {{ dmgLabel.style.opacity = tP; }}
      }} else {{
        if (tear) {{ tear.style.opacity = 0; }}
        if (dmgLabel) {{ dmgLabel.style.opacity = 0; }}
      }}

      // Laser sweep (p: 0.40 -> 0.75)
      if (p >= 0.40 && p <= 0.85) {{
        const lP = clamp((p - 0.40) / 0.35, 0, 1);
        const lY = lP * 500;
        if (laser) {{
          laser.style.opacity = 1;
          laser.setAttribute('transform', `translate(0, ${{lY}})`);
        }}
      }} else if (laser) {{
        laser.style.opacity = 0;
      }}

      // Scan success badge snaps in at p >= 0.72
      if (p >= 0.72) {{
        if (badge) badge.style.opacity = 1;
      }} else {{
        if (badge) badge.style.opacity = 0;
      }}
    }}

    function updateShot2(p) {{
      const rotator = document.getElementById('shot2-qr-rotator');
      const angleText = document.getElementById('shot2-angle-text');
      const rotP = easeOutCubic(clamp(p / 0.75, 0, 1));
      const curAngle = (1 - rotP) * 28.0;

      if (rotator) {{
        rotator.setAttribute('transform', `translate(480, 360) rotate(${{curAngle}})`);
      }}
      if (angleText) {{
        angleText.textContent = curAngle.toFixed(1) + '°';
      }}
    }}

    function updateShot3(p) {{
      const warpGroup = document.getElementById('shot3-warp-group');
      const pulse = document.getElementById('shot3-align-pulse');
      const warpP = easeOutCubic(clamp(p / 0.80, 0, 1));
      const skew = (1 - warpP) * 14;

      if (warpGroup) {{
        warpGroup.setAttribute('transform', `translate(230, 80) skewY(${{skew}}) scale(${{1 + (1 - warpP) * 0.08}})`);
      }}
      if (pulse) {{
        pulse.setAttribute('r', 35 + Math.sin(p * 15) * 12);
      }}
    }}

    function updateShot4(p) {{
      const snakeHead = document.getElementById('shot4-snake-head');
      const sP = clamp(p / 0.85, 0, 1);
      
      // Snake traces down/up
      let curX = 460;
      let curY = 480 - sP * 350;
      if (sP > 0.5) {{
        curX = 415;
        curY = 130 + (sP - 0.5) * 700;
      }}
      if (snakeHead) {{
        snakeHead.setAttribute('cx', curX);
        snakeHead.setAttribute('cy', curY);
      }}

      const streamText = document.getElementById('shot4-byte-stream');
      const decStr = document.getElementById('shot4-decoded-str');
      if (p >= 0.6) {{
        if (decStr) decStr.textContent = '"https://menu..."';
      }}
    }}

    function updateShot5(p) {{
      const maskRect = document.getElementById('shot5-mask-rect');
      const blob = document.getElementById('shot5-solid-blob');
      const score = document.getElementById('shot5-contrast-score');
      const pill = document.getElementById('shot5-status-pill');
      const statText = document.getElementById('shot5-status-text');

      const sweepP = clamp((p - 0.15) / 0.65, 0, 1);
      if (maskRect) {{
        maskRect.setAttribute('width', sweepP * 460);
      }}

      if (sweepP >= 0.5) {{
        if (blob) {{ blob.setAttribute('fill', '#00E5FF'); blob.setAttribute('stroke', '#00E5FF'); }}
        if (score) {{ score.textContent = '98.6%'; score.setAttribute('fill', '#00F5D4'); }}
        if (pill) {{ pill.setAttribute('fill', '#0A1E14'); pill.setAttribute('stroke', '#00F5D4'); }}
        if (statText) {{ statText.textContent = 'MASK APPLIED: OPTIMAL'; statText.setAttribute('fill', '#00F5D4'); }}
      }} else {{
        if (blob) {{ blob.setAttribute('fill', '#000000'); blob.setAttribute('stroke', '#FF3B30'); }}
        if (score) {{ score.textContent = (41 + sweepP * 50).toFixed(0) + '%'; }}
      }}
    }}

    function updateShot6(p) {{
      const barData = document.getElementById('shot6-bar-data');
      const barEcc = document.getElementById('shot6-bar-ecc');
      const fillP = easeOutCubic(clamp(p / 0.80, 0, 1));
      
      if (barData) barData.setAttribute('width', (fillP * 420).toFixed(1));
      if (barEcc) {{
        barEcc.setAttribute('x', (fillP * 420).toFixed(1));
        barEcc.setAttribute('width', (fillP * 180).toFixed(1));
      }}
    }}

    function updateShot7(p) {{
      // Voyager cosmic radio beam oscillation
      // Handled via smooth continuous rendering
    }}

    function updateShot8(p) {{
      const damaged = [7, 14, 15, 22, 27];
      const solveBadge = document.getElementById('shot8-solve-badge');
      const solveText = document.getElementById('shot8-solve-text');
      const erCount = document.getElementById('shot8-erasure-count');

      if (p >= 0.65) {{
        damaged.forEach(idx => {{
          const cell = document.getElementById(`shot8-cell-${{idx}}`);
          if (cell) {{
            const r = cell.querySelector('.s8-rect');
            const t = cell.querySelector('.s8-txt');
            if (r) {{ r.setAttribute('fill', '#00F5D4'); r.setAttribute('stroke', '#00F5D4'); }}
            if (t) {{ t.textContent = '✓'; t.setAttribute('fill', '#0A1E14'); }}
          }}
        }});
        if (solveBadge) {{ solveBadge.setAttribute('fill', '#0A1E14'); solveBadge.setAttribute('stroke', '#00F5D4'); }}
        if (solveText) {{ solveText.textContent = 'SYSTEM RESOLVED: 0 ERRORS'; solveText.setAttribute('fill', '#00F5D4'); }}
        if (erCount) {{ erCount.textContent = '0 MISSING BITS (SOLVED)'; erCount.setAttribute('fill', '#00F5D4'); }}
      }} else {{
        damaged.forEach(idx => {{
          const cell = document.getElementById(`shot8-cell-${{idx}}`);
          if (cell) {{
            const r = cell.querySelector('.s8-rect');
            const t = cell.querySelector('.s8-txt');
            if (r) {{ r.setAttribute('fill', '#2A1014'); r.setAttribute('stroke', '#FF3B30'); }}
            if (t) {{ t.textContent = '?'; t.setAttribute('fill', '#FF3B30'); }}
          }}
        }});
      }}
    }}

    function updateShot9(p) {{
      const ring = document.getElementById('shot9-radial-ring');
      const ringText = document.getElementById('shot9-ring-text');
      const latText = document.getElementById('shot9-latency-text');
      const circ = 471.24;

      const fillP = easeOutCubic(clamp(p / 0.85, 0, 1));
      if (ring) {{
        ring.setAttribute('stroke-dashoffset', circ * (1 - fillP));
      }}
      if (ringText) {{
        ringText.textContent = Math.round(fillP * 100) + '%';
      }}
      if (latText) {{
        latText.textContent = (fillP * 14.2).toFixed(1) + ' ms';
      }}
    }}

    // Master updateFrame
    function updateFrame(timeInSeconds) {{
      const host = document.getElementById('host-container');
      if (host) {{
        host.style.transform = `translateY(${{Math.sin(timeInSeconds * 2.5) * 6}}px)`;
      }}

      shots.forEach(s => {{
        const el = document.getElementById(s.id);
        if (el) {{
          if (timeInSeconds >= s.start && timeInSeconds < s.end) {{
            const p = clamp((timeInSeconds - s.start) / (s.end - s.start), 0, 1);
            const inP = clamp((timeInSeconds - s.start) / 0.25, 0, 1);
            const outP = clamp((s.end - timeInSeconds) / 0.15, 0, 1);
            const op = Math.min(inP, outP);
            const transY = (1 - easeOutCubic(inP)) * 25;

            el.style.display = 'flex';
            el.style.opacity = op;
            el.style.transform = `translateY(${{transY}}px)`;

            // Host Pose switching
            const targetPose = s.host_pose || 'explaining';
            if (host && host.getAttribute('data-pose') !== targetPose) {{
              host.setAttribute('data-pose', targetPose);
              const poses = host.querySelectorAll('.avatar-pose');
              poses.forEach(pEl => pEl.style.display = 'none');
              const activeP = document.getElementById('pose-' + targetPose);
              if (activeP) activeP.style.display = 'inline';
            }}

            if (s.id === 'shot_01') updateShot1(p);
            else if (s.id === 'shot_02') updateShot2(p);
            else if (s.id === 'shot_03') updateShot3(p);
            else if (s.id === 'shot_04') updateShot4(p);
            else if (s.id === 'shot_05') updateShot5(p);
            else if (s.id === 'shot_06') updateShot6(p);
            else if (s.id === 'shot_07') updateShot7(p);
            else if (s.id === 'shot_08') updateShot8(p);
            else if (s.id === 'shot_09') updateShot9(p);
          }} else {{
            el.style.opacity = 0;
            el.style.display = 'none';
          }}
        }}
      }});
    }}

    window.__hf_seek = function(t) {{
      updateFrame(t);
    }};

    if (!window.__HYPERFRAMES_CAPTURE__) {{
      let startTime = performance.now();
      function tick() {{
        let elapsed = (performance.now() - startTime) / 1000;
        if (elapsed > {duration}) startTime = performance.now();
        updateFrame(elapsed);
        requestAnimationFrame(tick);
      }}
      requestAnimationFrame(tick);
    }}
  </script>
</body>
</html>
"""

out_html = Path("projects/qr_code_magic/index.html")
out_html.write_text(html, encoding="utf-8")
print(f"index.html successfully written to {out_html} ({len(html)} bytes)")
