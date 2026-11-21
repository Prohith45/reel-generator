import json
from pathlib import Path

# Load timeline to get exact shot timestamps
timeline_path = Path("projects/cpu_ram_fetch/timeline.json")
with open(timeline_path, "r", encoding="utf-8") as f:
    timeline = json.load(f)

duration = timeline["duration"]
fps = timeline["fps"]
shots_json = json.dumps(timeline["shots"])

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>How a CPU Fetches Data from RAM - Style A Studio</title>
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

      <!-- Full-Stage Floating Visual Stage (Strictly Bounded to 960x940) -->
      <div class="stage-container">
        
        <!-- ==================== SHOT 1: THE SPEED GAP ==================== -->
        <div id="shot_01" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <defs>
              <filter id="glow-cyan" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="8" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
              <filter id="glow-amber" x="-20%" y="-20%" width="140%" height="140%">
                <feGaussianBlur stdDeviation="8" result="blur" />
                <feComposite in="SourceGraphic" in2="blur" operator="over" />
              </filter>
              <linearGradient id="ihs-grad" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#3A4454" />
                <stop offset="50%" stop-color="#252D3A" />
                <stop offset="100%" stop-color="#181D26" />
              </linearGradient>
              <linearGradient id="ram-pcb-grad" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="#0E1A16" />
                <stop offset="50%" stop-color="#142620" />
                <stop offset="100%" stop-color="#0E1A16" />
              </linearGradient>
            </defs>

            <!-- CPU Package (Top) -->
            <g transform="translate(240, 25)">
              <rect x="0" y="0" width="480" height="280" rx="16" fill="#1C2330" stroke="#00E5FF" stroke-width="2" />
              <circle cx="24" cy="24" r="8" fill="#F5A623" />
              <rect x="40" y="25" width="400" height="230" rx="12" fill="url(#ihs-grad)" stroke="#4A566A" stroke-width="3" />
              
              <rect x="110" y="55" width="260" height="135" rx="8" fill="#0C121A" stroke="#00E5FF" stroke-width="2" />
              
              <path id="shot1-core-wave" d="M 120 120 Q 150 95, 180 120 T 240 120 T 300 120 T 360 120" fill="none" stroke="#00E5FF" stroke-width="4" filter="url(#glow-cyan)" />
              
              <text x="240" y="85" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700" text-anchor="middle" letter-spacing="3">CPU HIGH-PERFORMANCE DIE</text>
              <text id="shot1-clock-text" x="240" y="160" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="800" text-anchor="middle">4.80 GHz</text>
              <text x="240" y="230" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700" text-anchor="middle" letter-spacing="2">0.2 ns CYCLE TIME</text>
            </g>

            <!-- Bus Link Traces (Center) -->
            <g stroke="#00E5FF" stroke-width="2" opacity="0.4">
              <line x1="380" y1="310" x2="380" y2="350" stroke-dasharray="6,4" />
              <line x1="480" y1="310" x2="480" y2="350" stroke-dasharray="6,4" />
              <line x1="580" y1="310" x2="580" y2="350" stroke-dasharray="6,4" />
            </g>

            <!-- Latency Comparison Gauge (Middle) -->
            <g transform="translate(140, 350)">
              <rect x="0" y="0" width="680" height="175" rx="14" fill="#090D14" stroke="#252F3F" stroke-width="2" />
              
              <!-- Metric 1: CPU -->
              <text x="30" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700">CPU CYCLE LATENCY</text>
              <text x="650" y="42" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800" text-anchor="end">0.2 ns</text>
              <rect x="30" y="55" width="620" height="12" rx="6" fill="#151C28" />
              <rect x="30" y="55" width="28" height="12" rx="6" fill="#00E5FF" filter="url(#glow-cyan)" />

              <!-- Metric 2: RAM -->
              <text x="30" y="112" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700">RAM ACCESS LATENCY</text>
              <text id="shot1-ram-latency-text" x="650" y="112" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="20" font-weight="800" text-anchor="end">60.0 ns</text>
              <rect x="30" y="125" width="620" height="12" rx="6" fill="#151C28" />
              <rect id="shot1-ram-bar" x="30" y="125" width="0" height="12" rx="6" fill="#FF9500" filter="url(#glow-amber)" />

              <rect x="250" y="148" width="180" height="20" rx="4" fill="#1E1408" stroke="#FF9500" stroke-width="1" />
              <text x="340" y="162" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="12" font-weight="800" text-anchor="middle">300x SPEED GAP</text>
            </g>

            <!-- DDR5 RAM DIMM Stick (Bottom) -->
            <g transform="translate(120, 560)">
              <rect x="0" y="0" width="720" height="230" rx="8" fill="url(#ram-pcb-grad)" stroke="#1F4A38" stroke-width="2" />
              
              <rect x="20" y="20" width="680" height="55" rx="6" fill="#18221E" stroke="#2B4E3E" stroke-width="1.5" />
              <text x="360" y="53" fill="#E0F7EF" font-family="'Space Grotesk', sans-serif" font-size="20" font-weight="700" text-anchor="middle" letter-spacing="4">DDR5 6400 MT/s DRAM MODULE</text>
              
              <g transform="translate(30, 90)">
                <rect x="0" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
                <rect x="85" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
                <rect x="170" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
                <rect x="255" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
                <rect x="340" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
                <rect x="425" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
                <rect x="510" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
                <rect x="595" y="0" width="65" height="80" rx="4" fill="#0A0E0C" stroke="#2B4E3E" stroke-width="1.5" />
              </g>

              <g transform="translate(20, 195)">
                <rect x="0" y="0" width="680" height="30" fill="#0C1410" />
                <rect x="320" y="10" width="40" height="20" fill="#0c0e12" />
                <line x1="10" y1="0" x2="310" y2="0" stroke="#F5A623" stroke-width="6" stroke-dasharray="6,4" />
                <line x1="370" y1="0" x2="670" y2="0" stroke="#F5A623" stroke-width="6" stroke-dasharray="6,4" />
              </g>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 2: ADDRESS BUS ==================== -->
        <div id="shot_02" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Top: CPU Memory Address Register (MAR) -->
            <g transform="translate(140, 25)">
              <rect x="0" y="0" width="680" height="200" rx="14" fill="#121822" stroke="#00E5FF" stroke-width="3" filter="url(#glow-cyan)" />
              <text x="40" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700">CPU REGISTER ARCHITECTURE</text>
              <rect x="510" y="22" width="130" height="28" rx="6" fill="#00E5FF" opacity="0.15" />
              <text x="575" y="41" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="800" text-anchor="middle">BROADCASTING</text>
              
              <rect x="40" y="60" width="600" height="70" rx="8" fill="#080C12" stroke="#1F2E44" stroke-width="2" />
              <text x="60" y="106" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="20">MAR:</text>
              <text x="140" y="109" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="36" font-weight="800" letter-spacing="4">0x7F4A</text>
              
              <text x="40" y="168" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="700" letter-spacing="6">0111 1111 0100 1010</text>
            </g>

            <!-- Center: 6 Parallel Address Bus Traces -->
            <g id="address-bus-traces" transform="translate(180, 235)">
              <g stroke="#203040" stroke-width="4">
                <line x1="50" y1="0" x2="50" y2="480" />
                <line x1="150" y1="0" x2="150" y2="480" />
                <line x1="250" y1="0" x2="250" y2="480" />
                <line x1="350" y1="0" x2="350" y2="480" />
                <line x1="450" y1="0" x2="450" y2="480" />
                <line x1="550" y1="0" x2="550" y2="480" />
              </g>

              <text x="50" y="-10" fill="#6B7C92" font-family="'JetBrains Mono', monospace" font-size="14" text-anchor="middle">A0</text>
              <text x="150" y="-10" fill="#6B7C92" font-family="'JetBrains Mono', monospace" font-size="14" text-anchor="middle">A1</text>
              <text x="250" y="-10" fill="#6B7C92" font-family="'JetBrains Mono', monospace" font-size="14" text-anchor="middle">A2</text>
              <text x="350" y="-10" fill="#6B7C92" font-family="'JetBrains Mono', monospace" font-size="14" text-anchor="middle">A3</text>
              <text x="450" y="-10" fill="#6B7C92" font-family="'JetBrains Mono', monospace" font-size="14" text-anchor="middle">A4</text>
              <text x="550" y="-10" fill="#6B7C92" font-family="'JetBrains Mono', monospace" font-size="14" text-anchor="middle">A5</text>

              <rect x="170" y="215" width="260" height="40" rx="8" fill="#0C1420" stroke="#00E5FF" stroke-width="1.5" />
              <text x="300" y="241" fill="#00E5FF" font-family="'Space Grotesk', sans-serif" font-size="16" font-weight="700" text-anchor="middle" letter-spacing="2">64-BIT ADDRESS BUS</text>

              <!-- Glowing Traveling Pulses -->
              <g id="shot2-pulses">
                <circle cx="50" cy="30" r="14" fill="#00E5FF" filter="url(#glow-cyan)" />
                <circle cx="150" cy="30" r="14" fill="#00E5FF" filter="url(#glow-cyan)" />
                <circle cx="250" cy="30" r="14" fill="#00E5FF" filter="url(#glow-cyan)" />
                <circle cx="350" cy="30" r="14" fill="#00E5FF" filter="url(#glow-cyan)" />
                <circle cx="450" cy="30" r="14" fill="#00E5FF" filter="url(#glow-cyan)" />
                <circle cx="550" cy="30" r="14" fill="#00E5FF" filter="url(#glow-cyan)" />
              </g>
            </g>

            <!-- Bottom: RAM Memory Controller Latch -->
            <g transform="translate(140, 720)">
              <rect x="0" y="0" width="680" height="190" rx="14" fill="#0D1612" stroke="#1F4A38" stroke-width="2" />
              <text x="40" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700">RAM CONTROLLER INTERFACE</text>
              
              <rect id="shot2-latch-badge" x="480" y="22" width="160" height="30" rx="6" fill="#1C2822" stroke="#2B4E3E" stroke-width="1" />
              <text id="shot2-latch-status" x="560" y="42" fill="#718A7D" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="800" text-anchor="middle">RECEIVING...</text>

              <rect x="40" y="65" width="600" height="75" rx="8" fill="#060A08" stroke="#1F3628" stroke-width="2" />
              <text x="60" y="112" fill="#718A7D" font-family="'JetBrains Mono', monospace" font-size="18">LATCHED ADDR:</text>
              <text id="shot2-ram-addr" x="240" y="115" fill="#586E63" font-family="'JetBrains Mono', monospace" font-size="32" font-weight="800">--</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 3: READ SIGNAL ==================== -->
        <div id="shot_03" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Logic Analyzer Grid Display (Top) -->
            <g transform="translate(80, 25)">
              <rect x="0" y="0" width="800" height="420" rx="16" fill="#080C14" stroke="#1B283C" stroke-width="2" />
              
              <rect x="30" y="20" width="220" height="30" rx="6" fill="#0C1A2E" stroke="#00E5FF" stroke-width="1.5" />
              <text x="140" y="40" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="800" text-anchor="middle">CH 1: CTRL_BUS / READ_EN</text>
              <text x="770" y="40" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700" text-anchor="end">10 ns / DIV</text>

              <g stroke="#152030" stroke-width="1.5" stroke-dasharray="4,6">
                <line x1="40" y1="100" x2="760" y2="100" />
                <line x1="40" y1="190" x2="760" y2="190" />
                <line x1="40" y1="280" x2="760" y2="280" />
                <line x1="40" y1="370" x2="760" y2="370" />
                <line x1="220" y1="70" x2="220" y2="380" />
                <line x1="400" y1="70" x2="400" y2="380" />
                <line x1="580" y1="70" x2="580" y2="380" />
              </g>

              <text x="50" y="120" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700">3.3V (HIGH)</text>
              <text x="50" y="365" fill="#6A7A90" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700">0.0V (LOW)</text>

              <path id="shot3-wave" d="M 40 370 L 320 370 L 330 110 L 760 110" fill="none" stroke="#00E5FF" stroke-width="5" filter="url(#glow-cyan)" />
              
              <circle cx="330" cy="110" r="8" fill="#FFFFFF" stroke="#00E5FF" stroke-width="3" filter="url(#glow-cyan)" />
              <text x="345" y="100" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800">EDGE TRIGGER (READ_EN)</text>

              <line id="shot3-cursor" x1="40" y1="60" x2="40" y2="390" stroke="#FFFFFF" stroke-width="2" opacity="0.8" />
            </g>

            <!-- RAM Controller IC Chip (Bottom) -->
            <g transform="translate(140, 480)">
              <rect x="0" y="0" width="680" height="420" rx="16" fill="#101820" stroke="#00E5FF" stroke-width="2.5" />
              
              <g fill="#4A5B70">
                <rect x="-15" y="60" width="15" height="20" rx="3" />
                <rect x="-15" y="130" width="15" height="20" rx="3" />
                <rect x="-15" y="200" width="15" height="20" rx="3" />
                <rect x="-15" y="270" width="15" height="20" rx="3" />
                <rect x="680" y="60" width="15" height="20" rx="3" />
                <rect x="680" y="130" width="15" height="20" rx="3" />
                <rect x="680" y="200" width="15" height="20" rx="3" />
                <rect x="680" y="270" width="15" height="20" rx="3" />
              </g>

              <text x="340" y="50" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700" text-anchor="middle">DRAM MEMORY CONTROLLER ASIC</text>
              
              <rect id="shot3-state-pill" x="140" y="80" width="400" height="55" rx="12" fill="#18202A" stroke="#2D3B4E" stroke-width="2" />
              <text id="shot3-state-text" x="340" y="115" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="19" font-weight="800" text-anchor="middle">STATE: STANDBY (0V)</text>

              <g transform="translate(60, 165)">
                <rect x="0" y="0" width="260" height="110" rx="8" fill="#090E14" stroke="#1D2A3A" stroke-width="1.5" />
                <text x="130" y="35" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700" text-anchor="middle">ROW DECODER</text>
                <text id="shot3-row-stat" x="130" y="75" fill="#6A7A8E" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800" text-anchor="middle">WAITING</text>
              </g>

              <g transform="translate(360, 165)">
                <rect x="0" y="0" width="260" height="110" rx="8" fill="#090E14" stroke="#1D2A3A" stroke-width="1.5" />
                <text x="130" y="35" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="700" text-anchor="middle">COLUMN DECODER</text>
                <text id="shot3-col-stat" x="130" y="75" fill="#6A7A8E" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800" text-anchor="middle">WAITING</text>
              </g>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 4: ROW & COLUMN (VERTICALLY CENTERED, 75% STAGE HEIGHT) ==================== -->
        <div id="shot_04" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Left: 8x8 DRAM Capacitor Matrix (Height = 700px, y = 120..820) -->
            <g transform="translate(50, 120)">
              <!-- Outer frame (700px tall) -->
              <rect x="0" y="0" width="540" height="700" rx="16" fill="#0B1017" stroke="#1A2534" stroke-width="2" />
              <text x="270" y="45" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700" text-anchor="middle">DRAM CAPACITOR ARRAY (8x8)</text>

              <!-- Active Row Highlight Bar -->
              <rect id="shot4-row-highlight" x="15" y="372" width="510" height="72" rx="6" fill="#00E5FF" opacity="0.0" />
              <!-- Active Col Highlight Bar -->
              <rect id="shot4-col-highlight" x="335" y="75" width="60" height="610" rx="6" fill="#FF9500" opacity="0.0" />

              <!-- 64 Matrix Cells (Nodes) -->
              <g id="shot4-matrix-nodes">
                <!-- Programmatically populated in JS -->
              </g>

              <!-- Locked Intersection Burst (row 4, col 5 at x=365, y=408) -->
              <g id="shot4-target-cell" transform="translate(365, 408)" opacity="0">
                <circle cx="0" cy="0" r="34" fill="none" stroke="#00E5FF" stroke-width="4" filter="url(#glow-cyan)" />
                <circle cx="0" cy="0" r="16" fill="#00E5FF" filter="url(#glow-cyan)" />
              </g>

              <!-- Row and Col Header Tags -->
              <text x="20" y="360" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800">ROW 0x7F</text>
              <text x="365" y="70" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800" text-anchor="middle">COL 0x4A</text>
            </g>

            <!-- Right: Isolated Telemetry & Value Readout Box (Height = 700px, y = 120..820) -->
            <g transform="translate(615, 120)">
              <rect x="0" y="0" width="300" height="700" rx="16" fill="#0E1622" stroke="#00E5FF" stroke-width="2" />
              <text x="150" y="55" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="800" text-anchor="middle" letter-spacing="1">CELL TELEMETRY</text>

              <!-- Decode status -->
              <g transform="translate(25, 110)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">ROW DECODE:</text>
                <text id="shot4-stat-row" x="0" y="32" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">SCANNING...</text>
              </g>

              <g transform="translate(25, 210)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">COL DECODE:</text>
                <text id="shot4-stat-col" x="0" y="32" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">SCANNING...</text>
              </g>

              <!-- Stored Byte Readout -->
              <g transform="translate(25, 320)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">STORED BYTE:</text>
                <rect x="0" y="18" width="250" height="90" rx="10" fill="#070B10" stroke="#1D2A3A" stroke-width="2" />
                <text id="shot4-bits" x="125" y="72" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="800" text-anchor="middle" letter-spacing="3">????????</text>
              </g>

              <g transform="translate(25, 475)">
                <text x="0" y="0" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="13">CAPACITANCE:</text>
                <text id="shot4-cap" x="0" y="32" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800">-- fF</text>
              </g>

              <g transform="translate(25, 580)">
                <rect id="shot4-lock-badge" x="0" y="0" width="250" height="60" rx="10" fill="#15202D" stroke="#253549" stroke-width="1.5" />
                <text id="shot4-lock-text" x="125" y="36" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="800" text-anchor="middle">LOCATING CELL...</text>
              </g>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 5: DATA BUS ==================== -->
        <div id="shot_05" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Top: CPU Registers & L1 Cache Block -->
            <g transform="translate(100, 25)">
              <rect x="0" y="0" width="760" height="210" rx="16" fill="#121822" stroke="#00E5FF" stroke-width="2.5" />
              <text x="40" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700">CPU CACHE SUBSYSTEM</text>
              
              <rect id="shot5-loaded-badge" x="520" y="22" width="200" height="34" rx="8" fill="#0A1820" stroke="#00E5FF" stroke-width="1.5" />
              <text id="shot5-loaded-text" x="620" y="45" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800" text-anchor="middle">L1 CACHE READY</text>

              <rect x="40" y="70" width="680" height="95" rx="10" fill="#080C12" stroke="#1F2F44" stroke-width="2" />
              <text x="60" y="108" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16">MDR REGISTER (L1 CACHE INGEST):</text>
              
              <g transform="translate(60, 122)">
                <g id="shot5-reg-slots">
                  <!-- 8 slots for bits -->
                </g>
              </g>
            </g>

            <!-- Center: 8 High-Speed Parallel DATA BUS PCB Traces -->
            <g transform="translate(140, 245)">
              <g stroke="#1F2E40" stroke-width="3">
                <line x1="40" y1="0" x2="40" y2="480" />
                <line x1="120" y1="0" x2="120" y2="480" />
                <line x1="200" y1="0" x2="200" y2="480" />
                <line x1="280" y1="0" x2="280" y2="480" />
                <line x1="360" y1="0" x2="360" y2="480" />
                <line x1="440" y1="0" x2="440" y2="480" />
                <line x1="520" y1="0" x2="520" y2="480" />
                <line x1="600" y1="0" x2="600" y2="480" />
              </g>

              <rect x="180" y="220" width="320" height="42" rx="8" fill="#0C1420" stroke="#00E5FF" stroke-width="1.5" />
              <text x="340" y="247" fill="#00E5FF" font-family="'Space Grotesk', sans-serif" font-size="16" font-weight="700" text-anchor="middle" letter-spacing="2">64-BIT DATA BUS (INBOUND)</text>

              <g id="shot5-racing-bits">
                <!-- Positioned via updateShot5(p) -->
              </g>
            </g>

            <!-- Bottom: RAM Sense Amplifiers & Output Latches -->
            <g transform="translate(100, 740)">
              <rect x="0" y="0" width="760" height="175" rx="16" fill="#0D1612" stroke="#1F4A38" stroke-width="2" />
              <text x="40" y="42" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700">DRAM SENSE AMPLIFIERS / OUTPUT DRIVERS</text>
              <rect x="40" y="65" width="680" height="75" rx="8" fill="#060A08" stroke="#1A3426" stroke-width="2" />
              <text x="380" y="112" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="28" font-weight="800" text-anchor="middle" letter-spacing="6">1 0 1 1 0 0 1 0</text>
            </g>
          </svg>
        </div>

        <!-- ==================== SHOT 6: BILLIONS PER SEC ==================== -->
        <div id="shot_06" class="shot-scene">
          <svg viewBox="0 0 960 940" width="100%" height="100%">
            <!-- Top: Synchronized Micro-Architecture Map -->
            <g transform="translate(120, 25)">
              <rect x="0" y="0" width="720" height="240" rx="16" fill="#0C121A" stroke="#1F2F44" stroke-width="2" />
              
              <rect x="40" y="30" width="180" height="170" rx="10" fill="#141E2B" stroke="#00E5FF" stroke-width="2" />
              <text x="130" y="105" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="800" text-anchor="middle">CPU</text>
              <text x="130" y="135" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="700" text-anchor="middle">4.8 GHz</text>

              <rect x="500" y="30" width="180" height="170" rx="10" fill="#0D1B16" stroke="#1F4A38" stroke-width="2" />
              <text x="590" y="105" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="22" font-weight="800" text-anchor="middle">DDR5</text>
              <text x="590" y="135" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="15" font-weight="700" text-anchor="middle">RAM</text>

              <g stroke="#00E5FF" stroke-width="3">
                <line x1="220" y1="70" x2="500" y2="70" stroke-dasharray="10,6" />
                <line x1="220" y1="120" x2="500" y2="120" stroke-dasharray="10,6" stroke="#FF9500" />
                <line x1="220" y1="170" x2="500" y2="170" stroke-dasharray="10,6" />
              </g>
              <text x="360" y="60" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="12" text-anchor="middle">ADDRESS</text>
              <text x="360" y="110" fill="#FF9500" font-family="'JetBrains Mono', monospace" font-size="12" text-anchor="middle">CONTROL</text>
              <text x="360" y="160" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="12" text-anchor="middle">DATA BUS</text>
            </g>

            <!-- Center / Bottom: Bold Throughput Dial and Counter -->
            <g transform="translate(120, 290)">
              <rect x="0" y="0" width="720" height="600" rx="20" fill="#080C14" stroke="#00E5FF" stroke-width="2" filter="url(#glow-cyan)" />
              
              <g transform="translate(360, 200)">
                <circle cx="0" cy="0" r="130" fill="none" stroke="#151E2B" stroke-width="20" />
                <circle id="shot6-progress-ring" cx="0" cy="0" r="130" fill="none" stroke="#00E5FF" stroke-width="20" 
                        stroke-linecap="round" stroke-dasharray="816.81" stroke-dashoffset="816.81" transform="rotate(-90)" filter="url(#glow-cyan)" />
                <text x="0" y="-15" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="16" font-weight="700" text-anchor="middle">FETCH CYCLE</text>
                <text id="shot6-percent-text" x="0" y="30" fill="#FFFFFF" font-family="'JetBrains Mono', monospace" font-size="44" font-weight="800" text-anchor="middle">0%</text>
              </g>

              <text x="360" y="390" fill="#8E9DAE" font-family="'Space Grotesk', sans-serif" font-size="18" font-weight="700" text-anchor="middle" letter-spacing="3">THROUGHPUT VOLUME</text>
              <text id="shot6-counter-text" x="360" y="445" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="38" font-weight="800" text-anchor="middle">0 / SEC</text>

              <g transform="translate(60, 490)">
                <rect x="0" y="0" width="180" height="42" rx="8" fill="#101824" stroke="#1E2C3E" stroke-width="1.5" />
                <text x="90" y="27" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="800" text-anchor="middle">BANDWIDTH: 51 GB/s</text>

                <rect x="210" y="0" width="180" height="42" rx="8" fill="#101824" stroke="#1E2C3E" stroke-width="1.5" />
                <text x="300" y="27" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="800" text-anchor="middle">CLOCK: 4.8 GHz</text>

                <rect x="420" y="0" width="180" height="42" rx="8" fill="#0E1A16" stroke="#1F4A38" stroke-width="1.5" />
                <text x="510" y="27" fill="#00F5D4" font-family="'JetBrains Mono', monospace" font-size="13" font-weight="800" text-anchor="middle">FETCH: COMPLETE</text>
              </g>
            </g>
          </svg>
        </div>

      </div>

      <!-- Persistent Bottom-Right Cartoon Host (SVG with PNG Fallback) -->
      <div id="host-container" data-pose="explaining" data-host-mode="svg">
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

            <!-- Smile -->
            <path d="M 175 295 Q 200 315 225 295" stroke="#333" stroke-width="4" fill="none" stroke-linecap="round" />

            <!-- Poses -->
            <g id="pose-explaining" class="avatar-pose">
              <path d="M 100 380 Q 40 410 60 460" stroke="#FF9500" stroke-width="20" stroke-linecap="round" fill="none" />
              <path d="M 300 380 Q 360 410 340 460" stroke="#FF9500" stroke-width="20" stroke-linecap="round" fill="none" />
            </g>
            <g id="pose-pointing" class="avatar-pose" style="display:none;">
              <path d="M 100 380 Q 60 420 80 470" stroke="#FF9500" stroke-width="20" stroke-linecap="round" fill="none" />
              <path d="M 300 380 Q 340 300 260 190" stroke="#00E5FF" stroke-width="22" stroke-linecap="round" fill="none" />
              <circle cx="250" cy="180" r="10" fill="#00E5FF" filter="url(#glow-cyan)" />
            </g>
            <g id="pose-shocked" class="avatar-pose" style="display:none;">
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

    // Populate Shot 4 matrix nodes programmatically (8 rows x 8 cols in 540x700 frame)
    const matrixContainer = document.getElementById('shot4-matrix-nodes');
    if (matrixContainer) {{
      let nodesSvg = '';
      for (let r = 0; r < 8; r++) {{
        for (let c = 0; c < 8; c++) {{
          const cx = 65 + c * 60;
          const cy = 120 + r * 72;
          nodesSvg += `<circle cx="${{cx}}" cy="${{cy}}" r="9" fill="#162232" stroke="#253549" stroke-width="2" />`;
        }}
      }}
      matrixContainer.innerHTML = nodesSvg;
    }}

    // Populate Shot 5 register slots
    const regSlots = document.getElementById('shot5-reg-slots');
    if (regSlots) {{
      let rSvg = '';
      const bits = ['1','0','1','1','0','0','1','0'];
      for (let i = 0; i < 8; i++) {{
        const x = i * 78;
        rSvg += `
          <rect id="shot5-slot-${{i}}" x="${{x}}" y="0" width="70" height="40" rx="6" fill="#0C141C" stroke="#1F2F44" stroke-width="1.5" />
          <text id="shot5-slot-text-${{i}}" x="${{x + 35}}" y="26" fill="#8E9DAE" font-family="'JetBrains Mono', monospace" font-size="18" font-weight="800" text-anchor="middle">?</text>
        `;
      }}
      regSlots.innerHTML = rSvg;
    }}

    // Populate Shot 5 racing bits
    const racingBitsContainer = document.getElementById('shot5-racing-bits');
    if (racingBitsContainer) {{
      let bSvg = '';
      const bits = ['1','0','1','1','0','0','1','0'];
      for (let i = 0; i < 8; i++) {{
        const x = 40 + i * 80;
        bSvg += `
          <g id="shot5-bit-pkg-${{i}}" transform="translate(${{x}}, 480)">
            <circle cx="0" cy="0" r="16" fill="#0C1A28" stroke="#00E5FF" stroke-width="2" filter="url(#glow-cyan)" />
            <text cx="0" cy="5" fill="#00E5FF" font-family="'JetBrains Mono', monospace" font-size="14" font-weight="800" text-anchor="middle">${{bits[i]}}</text>
          </g>
        `;
      }}
      racingBitsContainer.innerHTML = bSvg;
    }}

    // SHOT ANIMATIONS
    function updateShot1(p, t) {{
      const coreWave = document.getElementById('shot1-core-wave');
      if (coreWave) {{
        const freq = 12;
        const w1 = 120 + Math.sin(t * freq) * 15;
        const w2 = 120 - Math.sin(t * freq + 1) * 15;
        coreWave.setAttribute('d', `M 120 120 Q 180 ${{w1}}, 240 120 T 360 ${{w2}}`);
      }}
      const ramBar = document.getElementById('shot1-ram-bar');
      const ramText = document.getElementById('shot1-ram-latency-text');
      const barP = easeOutCubic(clamp(p / 0.85, 0, 1));
      if (ramBar) {{
        ramBar.setAttribute('width', (barP * 620).toFixed(1));
      }}
      if (ramText) {{
        ramText.textContent = (barP * 60.0).toFixed(1) + ' ns';
      }}
    }}

    function updateShot2(p) {{
      const pulses = document.getElementById('shot2-pulses');
      const travelP = clamp(p / 0.80, 0, 1);
      const curY = travelP * 480;
      if (pulses) {{
        pulses.setAttribute('transform', `translate(0, ${{curY}})`);
      }}
      const latchStat = document.getElementById('shot2-latch-status');
      const latchBadge = document.getElementById('shot2-latch-badge');
      const ramAddr = document.getElementById('shot2-ram-addr');
      if (p >= 0.55) {{
        if (latchStat) {{ latchStat.textContent = 'LATCHED'; latchStat.setAttribute('fill', '#00E5FF'); }}
        if (latchBadge) {{ latchBadge.setAttribute('fill', 'rgba(0, 229, 255, 0.2)'); latchBadge.setAttribute('stroke', '#00E5FF'); }}
        if (ramAddr) {{ ramAddr.textContent = '0x7F4A'; ramAddr.setAttribute('fill', '#00E5FF'); }}
      }} else {{
        if (latchStat) {{ latchStat.textContent = 'RECEIVING...'; latchStat.setAttribute('fill', '#718A7D'); }}
        if (ramAddr) {{ ramAddr.textContent = '--'; ramAddr.setAttribute('fill', '#586E63'); }}
      }}
    }}

    function updateShot3(p) {{
      const cursor = document.getElementById('shot3-cursor');
      const curX = 40 + clamp(p / 0.90, 0, 1) * 720;
      if (cursor) cursor.setAttribute('x1', curX);
      if (cursor) cursor.setAttribute('x2', curX);

      const statePill = document.getElementById('shot3-state-pill');
      const stateText = document.getElementById('shot3-state-text');
      const rowStat = document.getElementById('shot3-row-stat');
      const colStat = document.getElementById('shot3-col-stat');

      if (p >= 0.35) {{
        if (statePill) {{ statePill.setAttribute('fill', '#0C2028'); statePill.setAttribute('stroke', '#00E5FF'); }}
        if (stateText) {{ stateText.textContent = 'ACTIVE (READ SEQUENCE)'; stateText.setAttribute('fill', '#00E5FF'); }}
        if (rowStat) {{ rowStat.textContent = 'DECODING'; rowStat.setAttribute('fill', '#00E5FF'); }}
        if (colStat) {{ colStat.textContent = 'DECODING'; colStat.setAttribute('fill', '#00E5FF'); }}
      }} else {{
        if (statePill) {{ statePill.setAttribute('fill', '#18202A'); statePill.setAttribute('stroke', '#2D3B4E'); }}
        if (stateText) {{ stateText.textContent = 'STATE: STANDBY (0V)'; stateText.setAttribute('fill', '#8E9DAE'); }}
      }}
    }}

    function updateShot4(p) {{
      const rowH = document.getElementById('shot4-row-highlight');
      const colH = document.getElementById('shot4-col-highlight');
      const targetCell = document.getElementById('shot4-target-cell');
      const statRow = document.getElementById('shot4-stat-row');
      const statCol = document.getElementById('shot4-stat-col');
      const bitsText = document.getElementById('shot4-bits');
      const capText = document.getElementById('shot4-cap');
      const lockBadge = document.getElementById('shot4-lock-badge');
      const lockText = document.getElementById('shot4-lock-text');

      const rowP = clamp(p / 0.40, 0, 1);
      if (rowH) rowH.setAttribute('opacity', rowP * 0.45);
      if (rowP > 0.5 && statRow) {{ statRow.textContent = 'ROW 0x7F LOCKED'; statRow.setAttribute('fill', '#00E5FF'); }}

      const colP = clamp((p - 0.30) / 0.35, 0, 1);
      if (colH) colH.setAttribute('opacity', colP * 0.45);
      if (colP > 0.5 && statCol) {{ statCol.textContent = 'COL 0x4A LOCKED'; statCol.setAttribute('fill', '#FF9500'); }}

      if (p >= 0.65) {{
        if (targetCell) targetCell.setAttribute('opacity', '1');
        if (bitsText) {{ bitsText.textContent = '10110010'; bitsText.setAttribute('fill', '#00E5FF'); }}
        if (capText) {{ capText.textContent = '28.4 fF (CHARGED)'; capText.setAttribute('fill', '#00F5D4'); }}
        if (lockBadge) {{ lockBadge.setAttribute('fill', 'rgba(0, 229, 255, 0.2)'); lockBadge.setAttribute('stroke', '#00E5FF'); }}
        if (lockText) {{ lockText.textContent = 'CELL LOCKED'; lockText.setAttribute('fill', '#00E5FF'); }}
      }} else {{
        if (targetCell) targetCell.setAttribute('opacity', '0');
        if (bitsText) {{ bitsText.textContent = '????????'; bitsText.setAttribute('fill', '#8E9DAE'); }}
      }}
    }}

    function updateShot5(p) {{
      const travelP = easeInOutQuad(clamp(p / 0.75, 0, 1));
      const curY = 480 - travelP * 480;
      const bits = ['1','0','1','1','0','0','1','0'];

      for (let i = 0; i < 8; i++) {{
        const pkg = document.getElementById(`shot5-bit-pkg-${{i}}`);
        const x = 40 + i * 80;
        if (pkg) {{
          pkg.setAttribute('transform', `translate(${{x}}, ${{curY}})`);
        }}
        if (p >= 0.75) {{
          const slot = document.getElementById(`shot5-slot-${{i}}`);
          const sText = document.getElementById(`shot5-slot-text-${{i}}`);
          if (slot) {{ slot.setAttribute('fill', '#0C2028'); slot.setAttribute('stroke', '#00E5FF'); }}
          if (sText) {{ sText.textContent = bits[i]; sText.setAttribute('fill', '#00E5FF'); }}
        }}
      }}

      const badge = document.getElementById('shot5-loaded-badge');
      const bText = document.getElementById('shot5-loaded-text');
      if (p >= 0.75) {{
        if (badge) {{ badge.setAttribute('fill', '#00E5FF'); }}
        if (bText) {{ bText.textContent = '64-BIT LOADED'; bText.setAttribute('fill', '#080C14'); }}
      }}
    }}

    function updateShot6(p) {{
      const ring = document.getElementById('shot6-progress-ring');
      const pText = document.getElementById('shot6-percent-text');
      const counter = document.getElementById('shot6-counter-text');
      const circ = 816.81;

      const fillP = easeOutCubic(clamp(p / 0.85, 0, 1));
      if (ring) {{
        ring.setAttribute('stroke-dashoffset', circ * (1 - fillP));
      }}
      if (pText) {{
        pText.textContent = Math.round(fillP * 100) + '%';
      }}
      if (counter) {{
        const countVal = Math.round(fillP * 4800000000);
        counter.textContent = countVal.toLocaleString() + ' / SEC';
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

            if (s.id === 'shot_01') updateShot1(p, timeInSeconds);
            else if (s.id === 'shot_02') updateShot2(p);
            else if (s.id === 'shot_03') updateShot3(p);
            else if (s.id === 'shot_04') updateShot4(p);
            else if (s.id === 'shot_05') updateShot5(p);
            else if (s.id === 'shot_06') updateShot6(p);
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

out_html = Path("projects/cpu_ram_fetch/index.html")
out_html.write_text(html, encoding="utf-8")
print(f"index.html successfully written to {out_html} ({len(html)} bytes)")
