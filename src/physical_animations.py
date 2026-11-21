"""
Physical Semiconductor & Circuit Working-Principle Animations.

Provides mathematically grounded, visual animations of physical working principles:
- Electron and charge carrier flows (.current-path, <animateMotion>)
- Depletion region expansion and collapse
- Inversion channel formation (MOSFET)
- Armature mechanical rotation and contact spark (Relays)
- Magnetic flux circulation (Transformers, Inductors)
- Dielectric charge accumulation (Capacitors)
- Virtual ground and phase inversion (Op-Amps)
"""

import re
from typing import Optional, Dict, Any, List, Tuple

COMPONENT_MAP = {
    "n_channel_mosfet": [
        "mosfet", "nmos", "n-channel mosfet", "fet", "metal oxide semiconductor",
        "enhancement mosfet", "igfet"
    ],
    "pnp_bjt_transistor": [
        "pnp", "pnp transistor", "pnp bjt", "p-n-p"
    ],
    "npn_bjt_transistor": [
        "npn", "npn transistor", "npn bjt", "n-p-n", "bipolar junction transistor"
    ],
    "pn_junction_diode": [
        "diode", "p-n junction", "pn junction", "rectifier diode", "semiconductor diode", "zener"
    ],
    "electromechanical_relay": [
        "relay", "electromechanical relay", "magnetic relay", "solenoid switch"
    ],
    "opamp_inverting_amplifier": [
        "opamp", "op-amp", "operational amplifier", "inverting amplifier", "comparator"
    ],
    "transformer_step_down": [
        "transformer", "step down transformer", "step-down transformer", "mutual induction"
    ],
    "capacitor_charging": [
        "capacitor", "dielectric", "capacitance", "charging capacitor", "rc circuit"
    ]
}


def match_component_key(topic: str, sentence_text: str = "") -> Optional[str]:
    """Match topic and text to one of the 8 canonical physical animation components."""
    combined = f"{topic} {sentence_text}".lower()

    # Exact prioritize
    if re.search(r"\b(pnp\s*(?:transistor|bjt)?|p-n-p)\b", combined):
        return "pnp_bjt_transistor"
    if re.search(r"\b(nmos|n-channel\s*(?:mosfet|fet)?|mosfet|fet)\b", combined):
        return "n_channel_mosfet"
    if re.search(r"\b(npn\s*(?:transistor|bjt)?|n-p-n|bjt)\b", combined):
        return "npn_bjt_transistor"
    if re.search(r"\b(diode|p-n\s*junction|rectifier|zener)\b", combined):
        return "pn_junction_diode"
    if re.search(r"\b(relay|solenoid\s*switch)\b", combined):
        return "electromechanical_relay"
    if re.search(r"\b(op-amp|opamp|operational\s*amplifier|inverting\s*amp)\b", combined):
        return "opamp_inverting_amplifier"
    if re.search(r"\b(transformer|mutual\s*induction)\b", combined):
        return "transformer_step_down"
    if re.search(r"\b(capacitor|dielectric|capacitance)\b", combined):
        return "capacitor_charging"

    return None


def get_physical_animation(component_key: str, duration: float = 3.0) -> Dict[str, Any]:
    """Generate the SVG markup, CSS animations, badges, and physics specs for a component."""
    dur = f"{duration:.2f}"

    # ─────────────────────────────────────────────────────────────────────────
    # 1. N-CHANNEL MOSFET (ENHANCEMENT MODE)
    # ─────────────────────────────────────────────────────────────────────────
    if component_key == "n_channel_mosfet":
        title = "N-Channel Enhancement MOSFET"
        badge = "SEMICONDUCTOR PHYSICS · INVERSION CHANNEL"
        summary = "Positive gate voltage creates electric field across oxide, forming inversion channel for electron conduction."
        
        css_styles = f"""
        /* MOSFET Dynamic Behavior */
        .gate-pulse {{
          animation: gateVoltageRise {dur}s ease-in-out infinite;
        }}
        @keyframes gateVoltageRise {{
          0%, 25% {{ fill: #334155; stroke: #64748B; }}
          35%, 100% {{ fill: rgba(0, 245, 212, 0.25); stroke: #00F5D4; filter: drop-shadow(0 0 14px #00F5D4); }}
        }}
        .gate-badge-val::after {{
          content: '0V (OFF)';
          animation: badgeTextSwitch {dur}s step-end infinite;
        }}
        @keyframes badgeTextSwitch {{
          0%, 30% {{ content: '0V (CUTOFF)'; color: #94A3B8; }}
          31%, 100% {{ content: '+10V (CONDUCTION)'; color: #00F5D4; }}
        }}
        .inversion-channel {{
          animation: channelExpand {dur}s cubic-bezier(0.16, 1, 0.3, 1) infinite;
        }}
        @keyframes channelExpand {{
          0%, 28% {{ opacity: 0; transform: scaleY(0.1); }}
          38%, 100% {{ opacity: 0.95; transform: scaleY(1); }}
        }}
        .efield-line {{
          animation: efieldAppear {dur}s ease-in-out infinite;
        }}
        @keyframes efieldAppear {{
          0%, 28% {{ opacity: 0; transform: translateY(-8px); }}
          38%, 100% {{ opacity: 1; transform: translateY(0); }}
        }}
        .current-path {{
          stroke-dasharray: 8 14;
          animation: flowParticles 0.75s linear infinite;
        }}
        @keyframes flowParticles {{
          to {{ stroke-dashoffset: -22; }}
        }}
        .electron-stream {{
          animation: streamActivate {dur}s ease-in infinite;
        }}
        @keyframes streamActivate {{
          0%, 32% {{ opacity: 0; }}
          40%, 100% {{ opacity: 1; }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <linearGradient id="pSubGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#1E1B4B" />
              <stop offset="100%" stop-color="#0F172A" />
            </linearGradient>
            <linearGradient id="nWellGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#0D9488" />
              <stop offset="100%" stop-color="#042F2E" />
            </linearGradient>
            <filter id="glowCyan" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- P-Type Substrate Body -->
          <rect x="60" y="150" width="760" height="230" rx="18" fill="url(#pSubGrad)" stroke="#4338CA" stroke-width="3" />
          <text x="440" y="340" fill="#818CF8" font-size="20" font-weight="700" letter-spacing="2" text-anchor="middle">P-TYPE SILICON SUBSTRATE (HOLES)</text>

          <!-- Source N+ Well -->
          <rect x="100" y="150" width="180" height="130" rx="14" fill="url(#nWellGrad)" stroke="#14B8A6" stroke-width="3" />
          <text x="190" y="215" fill="#5EEAD4" font-size="22" font-weight="800" text-anchor="middle">SOURCE (N+)</text>
          <text x="190" y="245" fill="#99F6E4" font-size="14" font-weight="600" text-anchor="middle">CARRIER INJECTION</text>

          <!-- Drain N+ Well -->
          <rect x="600" y="150" width="180" height="130" rx="14" fill="url(#nWellGrad)" stroke="#14B8A6" stroke-width="3" />
          <text x="690" y="215" fill="#5EEAD4" font-size="22" font-weight="800" text-anchor="middle">DRAIN (N+)</text>
          <text x="690" y="245" fill="#99F6E4" font-size="14" font-weight="600" text-anchor="middle">CARRIER COLLECTION</text>

          <!-- Gate Oxide (SiO2 Insulator) -->
          <rect x="250" y="132" width="380" height="18" rx="4" fill="#F59E0B" opacity="0.9" stroke="#D97706" stroke-width="1.5" />
          <text x="440" y="145" fill="#000000" font-size="11" font-weight="800" letter-spacing="1.5" text-anchor="middle">SiO2 DIELECTRIC INSULATOR</text>

          <!-- Gate Electrode (Polysilicon / Metal) -->
          <rect class="gate-pulse" x="250" y="85" width="380" height="42" rx="8" stroke-width="3" />
          <text x="440" y="112" fill="#FFFFFF" font-size="18" font-weight="800" letter-spacing="2" text-anchor="middle">GATE ELECTRODE (G)</text>

          <!-- Electric Field Vectors (Pointing Down) -->
          <g class="efield-line">
            <path d="M 310 128 L 310 152" stroke="#FBBF24" stroke-width="2.5" stroke-dasharray="3 3" marker-end="url(#arrow)" />
            <path d="M 370 128 L 370 152" stroke="#FBBF24" stroke-width="2.5" stroke-dasharray="3 3" />
            <path d="M 440 128 L 440 152" stroke="#FBBF24" stroke-width="2.5" stroke-dasharray="3 3" />
            <path d="M 510 128 L 510 152" stroke="#FBBF24" stroke-width="2.5" stroke-dasharray="3 3" />
            <path d="M 570 128 L 570 152" stroke="#FBBF24" stroke-width="2.5" stroke-dasharray="3 3" />
            <text x="440" y="172" fill="#FBBF24" font-size="13" font-weight="700" text-anchor="middle">E-FIELD (INDUCING INVERSION)</text>
          </g>

          <!-- Induced Inversion Channel (N-Channel between Source and Drain) -->
          <g class="inversion-channel" style="transform-origin: 440px 150px;">
            <rect x="270" y="152" width="340" height="32" rx="6" fill="rgba(0, 245, 212, 0.45)" stroke="#00F5D4" stroke-width="2.5" filter="url(#glowCyan)" />
            <text x="440" y="174" fill="#00F5D4" font-size="15" font-weight="800" letter-spacing="1.5" text-anchor="middle">INVERTED N-CHANNEL FORMED</text>
          </g>

          <!-- Metal Terminal Leads -->
          <!-- Source Terminal Lead -->
          <path d="M 190 150 L 190 40" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" />
          <circle cx="190" cy="40" r="10" fill="#0284C7" stroke="#38BDF8" stroke-width="3" />
          <text x="190" y="24" fill="#38BDF8" font-size="18" font-weight="800" text-anchor="middle">S (SOURCE)</text>

          <!-- Gate Terminal Lead -->
          <path d="M 440 85 L 440 30" stroke="#FBBF24" stroke-width="6" stroke-linecap="round" />
          <circle cx="440" cy="30" r="10" fill="#D97706" stroke="#FBBF24" stroke-width="3" />
          <text x="440" y="16" fill="#FBBF24" font-size="18" font-weight="800" text-anchor="middle">G (GATE)</text>

          <!-- Drain Terminal Lead -->
          <path d="M 690 150 L 690 40" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" />
          <circle cx="690" cy="40" r="10" fill="#0284C7" stroke="#38BDF8" stroke-width="3" />
          <text x="690" y="24" fill="#38BDF8" font-size="18" font-weight="800" text-anchor="middle">D (DRAIN)</text>

          <!-- Electron Current Stream (Source -> Channel -> Drain) -->
          <g class="electron-stream">
            <path id="mosfetPath" class="current-path" d="M 190 150 L 190 170 L 690 170 L 690 150" stroke="#00F5D4" stroke-width="6" stroke-linecap="round" />
            <!-- Animated Particle Packets -->
            <circle r="6" fill="#FFFFFF" filter="url(#glowCyan)">
              <animateMotion dur="1.0s" repeatCount="indefinite" path="M 190 150 L 190 170 L 690 170 L 690 150" />
            </circle>
            <circle r="6" fill="#00F5D4" filter="url(#glowCyan)">
              <animateMotion dur="1.0s" begin="0.33s" repeatCount="indefinite" path="M 190 150 L 190 170 L 690 170 L 690 150" />
            </circle>
            <circle r="6" fill="#38BDF8" filter="url(#glowCyan)">
              <animateMotion dur="1.0s" begin="0.66s" repeatCount="indefinite" path="M 190 150 L 190 170 L 690 170 L 690 150" />
            </circle>
          </g>
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #38BDF8; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #FFFFFF;">
            V<sub>GS</sub>: <span class="gate-badge-val"></span>
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #00F5D4; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #00F5D4;">
            I<sub>DS</sub>: HIGH-SPEED CARRIER FLOW
          </div>
        </div>
        """

    # ─────────────────────────────────────────────────────────────────────────
    # 2. PNP BJT TRANSISTOR
    # ─────────────────────────────────────────────────────────────────────────
    elif component_key == "pnp_bjt_transistor":
        title = "PNP Bipolar Junction Transistor (BJT)"
        badge = "SEMICONDUCTOR PHYSICS · HOLE INJECTION & GAIN"
        summary = "Small Base exit current (I_B) collapses depletion barrier, driving amplified Emitter-to-Collector hole current."

        css_styles = f"""
        .depletion-barrier {{
          animation: barrierShrink {dur}s ease-in-out infinite;
        }}
        @keyframes barrierShrink {{
          0%, 25% {{ width: 60px; opacity: 0.85; }}
          40%, 100% {{ width: 14px; opacity: 0.3; }}
        }}
        .base-current {{
          stroke-dasharray: 6 10;
          animation: flowParticles 0.8s linear infinite;
        }}
        .amplified-stream {{
          stroke-dasharray: 10 16;
          animation: flowParticles 0.5s linear infinite;
        }}
        @keyframes flowParticles {{
          to {{ stroke-dashoffset: -26; }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glowPink" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- Emitter (P+) -->
          <rect x="80" y="110" width="220" height="220" rx="16" fill="#831843" stroke="#F43F5E" stroke-width="3" />
          <text x="190" y="205" fill="#FDA4AF" font-size="24" font-weight="800" text-anchor="middle">EMITTER (P+)</text>
          <text x="190" y="235" fill="#FECDD3" font-size="14" font-weight="600" text-anchor="middle">HOLE INJECTION</text>

          <!-- Base (N) Ultra-thin -->
          <rect x="330" y="110" width="160" height="220" rx="12" fill="#0C4A6E" stroke="#0284C7" stroke-width="3" />
          <text x="410" y="205" fill="#7DD3FC" font-size="22" font-weight="800" text-anchor="middle">BASE (N)</text>
          <text x="410" y="235" fill="#BAE6FD" font-size="13" font-weight="600" text-anchor="middle">THIN CONTROL</text>

          <!-- Collector (P) -->
          <rect x="520" y="110" width="280" height="220" rx="16" fill="#4C0519" stroke="#E11D48" stroke-width="3" />
          <text x="660" y="205" fill="#FDA4AF" font-size="24" font-weight="800" text-anchor="middle">COLLECTOR (P)</text>
          <text x="660" y="235" fill="#FECDD3" font-size="14" font-weight="600" text-anchor="middle">COLLECTION ZONE</text>

          <!-- Dynamic Depletion Barriers -->
          <rect class="depletion-barrier" x="300" y="110" width="30" height="220" fill="rgba(244, 63, 94, 0.3)" />
          <rect class="depletion-barrier" x="490" y="110" width="30" height="220" fill="rgba(2, 132, 199, 0.3)" />

          <!-- Terminal Leads -->
          <path d="M 190 110 L 190 40" stroke="#F43F5E" stroke-width="6" stroke-linecap="round" />
          <text x="190" y="26" fill="#F43F5E" font-size="18" font-weight="800" text-anchor="middle">E (+V)</text>

          <path d="M 410 330 L 410 400" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" />
          <text x="410" y="426" fill="#38BDF8" font-size="18" font-weight="800" text-anchor="middle">B (I_B EXIT)</text>

          <path d="M 660 110 L 660 40" stroke="#F43F5E" stroke-width="6" stroke-linecap="round" />
          <text x="660" y="26" fill="#F43F5E" font-size="18" font-weight="800" text-anchor="middle">C (GND)</text>

          <!-- Small Base Current Flow -->
          <path class="base-current" d="M 410 250 L 410 390" stroke="#38BDF8" stroke-width="4" />

          <!-- Massive Amplified Hole Stream E -> B -> C -->
          <path class="amplified-stream" d="M 190 220 L 660 220" stroke="#F43F5E" stroke-width="8" stroke-linecap="round" filter="url(#glowPink)" />
          <circle r="7" fill="#FFFFFF" filter="url(#glowPink)">
            <animateMotion dur="0.8s" repeatCount="indefinite" path="M 190 220 L 660 220" />
          </circle>
          <circle r="7" fill="#F43F5E" filter="url(#glowPink)">
            <animateMotion dur="0.8s" begin="0.25s" repeatCount="indefinite" path="M 190 220 L 660 220" />
          </circle>
          <circle r="7" fill="#FDA4AF" filter="url(#glowPink)">
            <animateMotion dur="0.8s" begin="0.5s" repeatCount="indefinite" path="M 190 220 L 660 220" />
          </circle>
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #38BDF8; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #38BDF8;">
            I<sub>B</sub> TRIGGER: 100 µA
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #F43F5E; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #F43F5E;">
            AMPLIFIED I<sub>C</sub>: 12.0 mA (&beta; = 120)
          </div>
        </div>
        """

    # ─────────────────────────────────────────────────────────────────────────
    # 3. NPN BJT TRANSISTOR
    # ─────────────────────────────────────────────────────────────────────────
    elif component_key == "npn_bjt_transistor":
        title = "NPN Bipolar Junction Transistor (BJT)"
        badge = "SEMICONDUCTOR PHYSICS · ELECTRON INJECTION & GAIN"
        summary = "Positive Base-Emitter bias injects electrons across thin P-Base, collected into high Collector current (I_C)."

        css_styles = f"""
        .current-path {{
          stroke-dasharray: 8 14;
          animation: flowParticles 0.65s linear infinite;
        }}
        @keyframes flowParticles {{
          to {{ stroke-dashoffset: -22; }}
        }}
        .base-drive {{
          animation: baseDrivePulse {dur}s ease-in-out infinite;
        }}
        @keyframes baseDrivePulse {{
          0%, 25% {{ fill: #334155; stroke: #64748B; }}
          35%, 100% {{ fill: rgba(56, 189, 248, 0.3); stroke: #38BDF8; }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glowCyan" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- Emitter (N+) -->
          <rect x="80" y="110" width="220" height="220" rx="16" fill="#042F2E" stroke="#14B8A6" stroke-width="3" />
          <text x="190" y="205" fill="#5EEAD4" font-size="24" font-weight="800" text-anchor="middle">EMITTER (N+)</text>
          <text x="190" y="235" fill="#99F6E4" font-size="14" font-weight="600" text-anchor="middle">ELECTRON INJECTION</text>

          <!-- Base (P) Thin -->
          <rect class="base-drive" x="330" y="110" width="160" height="220" rx="12" stroke-width="3" />
          <text x="410" y="205" fill="#F472B6" font-size="22" font-weight="800" text-anchor="middle">BASE (P)</text>
          <text x="410" y="235" fill="#FBCFE8" font-size="13" font-weight="600" text-anchor="middle">V_BE &gt; 0.7V</text>

          <!-- Collector (N) -->
          <rect x="520" y="110" width="280" height="220" rx="16" fill="#082F49" stroke="#0284C7" stroke-width="3" />
          <text x="660" y="205" fill="#38BDF8" font-size="24" font-weight="800" text-anchor="middle">COLLECTOR (N)</text>
          <text x="660" y="235" fill="#BAE6FD" font-size="14" font-weight="600" text-anchor="middle">HIGH VOLTAGE COLLECT</text>

          <!-- Leads -->
          <path d="M 190 330 L 190 400" stroke="#14B8A6" stroke-width="6" stroke-linecap="round" />
          <text x="190" y="426" fill="#14B8A6" font-size="18" font-weight="800" text-anchor="middle">E (GND)</text>

          <path d="M 410 110 L 410 40" stroke="#F472B6" stroke-width="6" stroke-linecap="round" />
          <text x="410" y="26" fill="#F472B6" font-size="18" font-weight="800" text-anchor="middle">B (+0.75V)</text>

          <path d="M 660 110 L 660 40" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" />
          <text x="660" y="26" fill="#38BDF8" font-size="18" font-weight="800" text-anchor="middle">C (+VCC)</text>

          <!-- Electron Surge Stream -->
          <path class="current-path" d="M 190 220 L 660 220" stroke="#00F5D4" stroke-width="8" stroke-linecap="round" filter="url(#glowCyan)" />
          <circle r="7" fill="#FFFFFF" filter="url(#glowCyan)">
            <animateMotion dur="0.7s" repeatCount="indefinite" path="M 190 220 L 660 220" />
          </circle>
          <circle r="7" fill="#00F5D4" filter="url(#glowCyan)">
            <animateMotion dur="0.7s" begin="0.23s" repeatCount="indefinite" path="M 190 220 L 660 220" />
          </circle>
          <circle r="7" fill="#38BDF8" filter="url(#glowCyan)">
            <animateMotion dur="0.7s" begin="0.46s" repeatCount="indefinite" path="M 190 220 L 660 220" />
          </circle>
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #F472B6; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #F472B6;">
            BASE-EMITTER: FORWARD BIASED
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #00F5D4; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #00F5D4;">
            I<sub>C</sub>: 100x INJECTION GAIN
          </div>
        </div>
        """

    # ─────────────────────────────────────────────────────────────────────────
    # 4. PN JUNCTION DIODE
    # ─────────────────────────────────────────────────────────────────────────
    elif component_key == "pn_junction_diode":
        title = "P-N Junction Diode"
        badge = "SEMICONDUCTOR PHYSICS · DEPLETION MODULATION"
        summary = "Forward bias (>0.7V) collapses the internal depletion barrier, enabling massive charge recombination and current flow."

        css_styles = f"""
        .depletion-zone {{
          animation: depletionCollapse {dur}s ease-in-out infinite;
        }}
        @keyframes depletionCollapse {{
          0%, 30% {{ width: 180px; x: 350px; fill: rgba(148, 163, 184, 0.25); stroke: #94A3B8; }}
          45%, 100% {{ width: 24px; x: 428px; fill: rgba(0, 245, 212, 0.2); stroke: #00F5D4; }}
        }}
        .diode-conduction {{
          animation: diodeStreamActivate {dur}s ease-in infinite;
        }}
        @keyframes diodeStreamActivate {{
          0%, 35% {{ opacity: 0; }}
          45%, 100% {{ opacity: 1; }}
        }}
        .current-path {{
          stroke-dasharray: 8 14;
          animation: flowParticles 0.7s linear infinite;
        }}
        @keyframes flowParticles {{
          to {{ stroke-dashoffset: -22; }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glowCyan" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- P-Type Anode -->
          <rect x="80" y="110" width="360" height="220" rx="16" fill="#4C0519" stroke="#E11D48" stroke-width="3" />
          <text x="220" y="200" fill="#FDA4AF" font-size="26" font-weight="800" text-anchor="middle">P-TYPE (ANODE)</text>
          <text x="220" y="235" fill="#FECDD3" font-size="15" font-weight="600" text-anchor="middle">MAJORITY HOLES (+)</text>

          <!-- N-Type Cathode -->
          <rect x="440" y="110" width="360" height="220" rx="16" fill="#042F2E" stroke="#14B8A6" stroke-width="3" />
          <text x="660" y="200" fill="#5EEAD4" font-size="26" font-weight="800" text-anchor="middle">N-TYPE (CATHODE)</text>
          <text x="660" y="235" fill="#99F6E4" font-size="15" font-weight="600" text-anchor="middle">MAJORITY ELECTRONS (-)</text>

          <!-- Dynamic Depletion Barrier -->
          <rect class="depletion-zone" y="110" height="220" rx="6" stroke-width="2" stroke-dasharray="4 4" />

          <!-- Terminal Leads -->
          <path d="M 80 220 L 20 220" stroke="#E11D48" stroke-width="6" stroke-linecap="round" />
          <circle cx="20" cy="220" r="10" fill="#E11D48" />
          <text x="40" y="195" fill="#E11D48" font-size="18" font-weight="800">ANODE (+)</text>

          <path d="M 800 220 L 860 220" stroke="#14B8A6" stroke-width="6" stroke-linecap="round" />
          <circle cx="860" cy="220" r="10" fill="#14B8A6" />
          <text x="820" y="195" fill="#14B8A6" font-size="18" font-weight="800">CATHODE (-)</text>

          <!-- Conduction Carrier Stream -->
          <g class="diode-conduction">
            <path class="current-path" d="M 80 220 L 800 220" stroke="#00F5D4" stroke-width="8" stroke-linecap="round" filter="url(#glowCyan)" />
            <circle r="7" fill="#FFFFFF" filter="url(#glowCyan)">
              <animateMotion dur="0.8s" repeatCount="indefinite" path="M 80 220 L 800 220" />
            </circle>
            <circle r="7" fill="#00F5D4" filter="url(#glowCyan)">
              <animateMotion dur="0.8s" begin="0.25s" repeatCount="indefinite" path="M 80 220 L 800 220" />
            </circle>
            <circle r="7" fill="#38BDF8" filter="url(#glowCyan)">
              <animateMotion dur="0.8s" begin="0.5s" repeatCount="indefinite" path="M 80 220 L 800 220" />
            </circle>
          </g>
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #38BDF8; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #38BDF8;">
            FORWARD BIAS: V<sub>D</sub> &gt; 0.7V
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #00F5D4; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #00F5D4;">
            DEPLETION BARRIER: COLLAPSED
          </div>
        </div>
        """

    # ─────────────────────────────────────────────────────────────────────────
    # 5. ELECTROMECHANICAL RELAY
    # ─────────────────────────────────────────────────────────────────────────
    elif component_key == "electromechanical_relay":
        title = "Electromechanical Relay"
        badge = "ELECTROMAGNETIC SWITCHING · ISOLATED LOAD"
        summary = "Coil current energizes iron core electromagnet, magnetically pulling armature to close high-power NO contacts."

        css_styles = f"""
        .armature-lever {{
          transform-origin: 380px 210px;
          animation: armatureSnap {dur}s cubic-bezier(0.34, 1.56, 0.64, 1) infinite;
        }}
        @keyframes armatureSnap {{
          0%, 30% {{ transform: rotate(0deg); }}
          40%, 90% {{ transform: rotate(14deg); }}
          100% {{ transform: rotate(0deg); }}
        }}
        .flux-ring {{
          animation: fluxPulse 0.9s ease-out infinite;
        }}
        @keyframes fluxPulse {{
          0% {{ opacity: 0.2; transform: scale(0.85); }}
          50% {{ opacity: 0.9; transform: scale(1.08); }}
          100% {{ opacity: 0.2; transform: scale(0.85); }}
        }}
        .contact-spark {{
          animation: sparkFlash {dur}s ease-in-out infinite;
        }}
        @keyframes sparkFlash {{
          0%, 38% {{ opacity: 0; transform: scale(0.2); }}
          40%, 46% {{ opacity: 1; transform: scale(1.6); }}
          50%, 100% {{ opacity: 0; }}
        }}
        .lamp-glow {{
          animation: lampIlluminate {dur}s ease-in-out infinite;
        }}
        @keyframes lampIlluminate {{
          0%, 38% {{ fill: #334155; filter: none; }}
          42%, 92% {{ fill: #FBBF24; filter: drop-shadow(0 0 25px #FBBF24); }}
          100% {{ fill: #334155; }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glowGold" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- Electromagnet Iron Core -->
          <rect x="100" y="140" width="180" height="140" rx="12" fill="#334155" stroke="#94A3B8" stroke-width="3" />
          <text x="190" y="215" fill="#E2E8F0" font-size="18" font-weight="800" text-anchor="middle">IRON CORE</text>

          <!-- Coil Windings (Copper loops) -->
          <path d="M 80 160 Q 190 120 300 160" stroke="#F59E0B" stroke-width="6" fill="none" />
          <path d="M 80 190 Q 190 150 300 190" stroke="#F59E0B" stroke-width="6" fill="none" />
          <path d="M 80 220 Q 190 180 300 220" stroke="#F59E0B" stroke-width="6" fill="none" />
          <path d="M 80 250 Q 190 210 300 250" stroke="#F59E0B" stroke-width="6" fill="none" />

          <!-- Magnetic Flux Rings (Expanded) -->
          <g style="transform-origin: 190px 210px;">
            <ellipse class="flux-ring" cx="190" cy="210" rx="140" ry="90" stroke="#38BDF8" stroke-width="2.5" stroke-dasharray="6 6" />
          </g>

          <!-- Movable Armature Pivot & Arm -->
          <circle cx="380" cy="210" r="14" fill="#64748B" stroke="#94A3B8" stroke-width="3" />
          <text x="380" y="245" fill="#94A3B8" font-size="13" font-weight="700" text-anchor="middle">PIVOT</text>

          <g class="armature-lever">
            <!-- Armature Blade -->
            <rect x="380" y="202" width="220" height="16" rx="4" fill="#E2E8F0" stroke="#FFFFFF" stroke-width="2" />
            <circle cx="600" cy="210" r="8" fill="#FBBF24" />
          </g>

          <!-- Stationary Contacts (COM, NC, NO) -->
          <!-- COM Lead -->
          <path d="M 380 210 L 380 360" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" />
          <text x="380" y="390" fill="#38BDF8" font-size="18" font-weight="800" text-anchor="middle">COM</text>

          <!-- NC (Normally Closed) Contact -->
          <rect x="590" y="140" width="24" height="24" rx="4" fill="#475569" stroke="#94A3B8" stroke-width="2" />
          <text x="650" y="156" fill="#94A3B8" font-size="16" font-weight="700">NC (OPEN LOOP)</text>

          <!-- NO (Normally Open) Contact -->
          <rect x="590" y="270" width="24" height="24" rx="4" fill="#0D9488" stroke="#14B8A6" stroke-width="2" />
          <text x="650" y="286" fill="#14B8A6" font-size="16" font-weight="800">NO (LOAD LOOP)</text>

          <!-- Contact Arc Spark -->
          <circle class="contact-spark" cx="602" cy="275" r="14" fill="#FFFFFF" filter="url(#glowGold)" />

          <!-- Output Secondary Load (Lamp) -->
          <path d="M 614 282 L 720 282 L 720 330" stroke="#14B8A6" stroke-width="5" fill="none" />
          <circle class="lamp-glow" cx="720" cy="360" r="28" stroke="#F59E0B" stroke-width="3" />
          <text x="720" y="367" fill="#000000" font-size="16" font-weight="900" text-anchor="middle">LOAD</text>
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #F59E0B; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #F59E0B;">
            COIL: 12V ENERGIZED
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #14B8A6; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #14B8A6;">
            NO CONTACT: CLOSED (LOAD ON)
          </div>
        </div>
        """

    # ─────────────────────────────────────────────────────────────────────────
    # 6. OP-AMP INVERTING AMPLIFIER
    # ─────────────────────────────────────────────────────────────────────────
    elif component_key == "opamp_inverting_amplifier":
        title = "Inverting Operational Amplifier"
        badge = "ANALOG ELECTRONICS · VIRTUAL GROUND & GAIN"
        summary = "Negative feedback holds inverting terminal at 0V virtual ground, inverting and amplifying the input signal by -Rf/Rin."

        css_styles = f"""
        .current-path {{
          stroke-dasharray: 8 12;
          animation: flowParticles 0.7s linear infinite;
        }}
        @keyframes flowParticles {{
          to {{ stroke-dashoffset: -20; }}
        }}
        .virtual-gnd-pulse {{
          animation: gndPulse 1.2s ease-in-out infinite;
        }}
        @keyframes gndPulse {{
          0%, 100% {{ r: 8; fill: #00F5D4; }}
          50% {{ r: 13; fill: #FFFFFF; filter: drop-shadow(0 0 10px #00F5D4); }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glowCyan" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- Op-Amp Triangle -->
          <polygon points="360,100 360,320 580,210" fill="#1E293B" stroke="#38BDF8" stroke-width="4" />
          <text x="390" y="165" fill="#F43F5E" font-size="28" font-weight="900">-</text>
          <text x="390" y="275" fill="#10B981" font-size="26" font-weight="900">+</text>

          <!-- Non-Inverting Terminal Tied to Ground -->
          <path d="M 360 265 L 290 265 L 290 320" stroke="#10B981" stroke-width="4" />
          <!-- Ground symbol -->
          <path d="M 270 320 L 310 320 M 278 328 L 302 328 M 285 336 L 295 336" stroke="#10B981" stroke-width="3" />
          <text x="290" y="360" fill="#10B981" font-size="14" font-weight="700" text-anchor="middle">GROUND (0V)</text>

          <!-- Input Branch (Vin -> R_in -> Inverting Pin) -->
          <path d="M 80 155 L 180 155" stroke="#38BDF8" stroke-width="4" />
          <!-- Resistor R_in -->
          <rect x="180" y="140" width="80" height="30" rx="4" fill="#334155" stroke="#38BDF8" stroke-width="2" />
          <text x="220" y="160" fill="#FFFFFF" font-size="14" font-weight="700" text-anchor="middle">R_in (10k)</text>
          <path d="M 260 155 L 360 155" stroke="#38BDF8" stroke-width="4" />

          <!-- Virtual Ground Node at Inverting Terminal -->
          <circle class="virtual-gnd-pulse" cx="310" cy="155" r="9" />
          <text x="310" y="130" fill="#00F5D4" font-size="14" font-weight="800" text-anchor="middle">VIRTUAL GND (0V)</text>

          <!-- Negative Feedback Loop (Rf) -->
          <path d="M 310 155 L 310 60 L 410 60" stroke="#F59E0B" stroke-width="4" />
          <rect x="410" y="45" width="80" height="30" rx="4" fill="#334155" stroke="#F59E0B" stroke-width="2" />
          <text x="450" y="65" fill="#FFFFFF" font-size="14" font-weight="700" text-anchor="middle">R_f (50k)</text>
          <path d="M 490 60 L 640 60 L 640 210" stroke="#F59E0B" stroke-width="4" />

          <!-- Output Terminal -->
          <path d="M 580 210 L 760 210" stroke="#F43F5E" stroke-width="6" stroke-linecap="round" />
          <circle cx="760" cy="210" r="10" fill="#F43F5E" />
          <text x="760" y="185" fill="#F43F5E" font-size="20" font-weight="800" text-anchor="middle">V_OUT</text>

          <!-- Signal Waveforms In / Out -->
          <path d="M 90 280 Q 115 250 140 280 T 190 280" stroke="#38BDF8" stroke-width="3" fill="none" />
          <text x="140" y="315" fill="#38BDF8" font-size="14" font-weight="700" text-anchor="middle">V_IN (+1V Peak)</text>

          <path d="M 680 320 Q 715 370 750 320 T 820 320" stroke="#F43F5E" stroke-width="4" fill="none" />
          <text x="750" y="375" fill="#F43F5E" font-size="14" font-weight="700" text-anchor="middle">V_OUT (-5V Inverted)</text>

          <!-- Animated Particle Stream along Input and Feedback Loop -->
          <path class="current-path" d="M 80 155 L 310 155 L 310 60 L 640 60 L 640 210 L 760 210" stroke="#00F5D4" stroke-width="5" />
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #00F5D4; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #00F5D4;">
            V<sub>(-)</sub> = 0.0V (VIRTUAL GROUND)
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #F43F5E; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #F43F5E;">
            VOLTAGE GAIN A<sub>v</sub> = -R<sub>f</sub> / R<sub>in</sub> = -5.0
          </div>
        </div>
        """

    # ─────────────────────────────────────────────────────────────────────────
    # 7. TRANSFORMER (STEP DOWN)
    # ─────────────────────────────────────────────────────────────────────────
    elif component_key == "transformer_step_down":
        title = "Step-Down Transformer"
        badge = "ELECTROMAGNETIC INDUCTION · MUTUAL COUPLING"
        summary = "AC primary current drives oscillating magnetic flux through laminated core, inducing stepped-down voltage on secondary."

        css_styles = f"""
        .flux-loop {{
          stroke-dasharray: 12 12;
          animation: loopFlow 1.2s linear infinite;
        }}
        @keyframes loopFlow {{
          to {{ stroke-dashoffset: -48; }}
        }}
        .current-primary {{
          stroke-dasharray: 8 14;
          animation: flowParticles 0.9s linear infinite;
        }}
        .current-secondary {{
          stroke-dasharray: 12 10;
          animation: flowParticles 0.5s linear infinite;
        }}
        @keyframes flowParticles {{
          to {{ stroke-dashoffset: -22; }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glowFlux" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- Laminated Iron Core Frame -->
          <rect x="180" y="70" width="520" height="300" rx="20" fill="#1E293B" stroke="#64748B" stroke-width="8" />
          <rect x="290" y="140" width="300" height="160" rx="12" fill="#090D16" stroke="#475569" stroke-width="4" />

          <!-- Continuous Core Magnetic Flux Loop -->
          <rect class="flux-loop" x="235" y="105" width="410" height="230" rx="16" stroke="#F59E0B" stroke-width="4" fill="none" filter="url(#glowFlux)" />
          <text x="440" y="225" fill="#F59E0B" font-size="18" font-weight="800" letter-spacing="2" text-anchor="middle">MUTUAL MAGNETIC FLUX &Phi;(t)</text>

          <!-- Primary Windings (Left: Many turns, N_p = 10) -->
          <g>
            <rect x="140" y="120" width="50" height="20" rx="4" fill="#38BDF8" stroke="#0284C7" stroke-width="2" />
            <rect x="140" y="150" width="50" height="20" rx="4" fill="#38BDF8" stroke="#0284C7" stroke-width="2" />
            <rect x="140" y="180" width="50" height="20" rx="4" fill="#38BDF8" stroke="#0284C7" stroke-width="2" />
            <rect x="140" y="210" width="50" height="20" rx="4" fill="#38BDF8" stroke="#0284C7" stroke-width="2" />
            <rect x="140" y="240" width="50" height="20" rx="4" fill="#38BDF8" stroke="#0284C7" stroke-width="2" />
            <rect x="140" y="270" width="50" height="20" rx="4" fill="#38BDF8" stroke="#0284C7" stroke-width="2" />
            <text x="110" y="215" fill="#38BDF8" font-size="16" font-weight="800" text-anchor="middle">PRIMARY (N_p=10)</text>
          </g>

          <!-- Secondary Windings (Right: Fewer turns, thick copper, N_s = 4) -->
          <g>
            <rect x="690" y="145" width="55" height="32" rx="6" fill="#10B981" stroke="#059669" stroke-width="2" />
            <rect x="690" y="195" width="55" height="32" rx="6" fill="#10B981" stroke="#059669" stroke-width="2" />
            <rect x="690" y="245" width="55" height="32" rx="6" fill="#10B981" stroke="#059669" stroke-width="2" />
            <text x="785" y="215" fill="#10B981" font-size="16" font-weight="800" text-anchor="middle">SECONDARY (N_s=3)</text>
          </g>

          <!-- Primary AC Current Stream -->
          <path class="current-primary" d="M 80 130 L 140 130" stroke="#38BDF8" stroke-width="5" />
          <path class="current-primary" d="M 140 280 L 80 280" stroke="#38BDF8" stroke-width="5" />

          <!-- Secondary High Current Stream -->
          <path class="current-secondary" d="M 745 160 L 820 160" stroke="#10B981" stroke-width="8" />
          <path class="current-secondary" d="M 820 260 L 745 260" stroke="#10B981" stroke-width="8" />
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #38BDF8; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #38BDF8;">
            INPUT: 240V AC (1.0A)
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #10B981; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #10B981;">
            OUTPUT: 24V AC (10.0A)
          </div>
        </div>
        """

    # ─────────────────────────────────────────────────────────────────────────
    # 8. CAPACITOR CHARGING & DISCHARGING
    # ─────────────────────────────────────────────────────────────────────────
    else:  # capacitor_charging
        title = "Capacitor Electrostatic Charging"
        badge = "ELECTROSTATICS · DIELECTRIC FIELD DYNAMICS"
        summary = "Accumulation of opposing charges along parallel plates establishes an intensifying internal electric field."

        css_styles = f"""
        .charge-pos {{
          animation: chargeInPos {dur}s ease-in-out infinite;
        }}
        .charge-neg {{
          animation: chargeInNeg {dur}s ease-in-out infinite;
        }}
        @keyframes chargeInPos {{
          0%, 20% {{ opacity: 0; transform: translateX(-15px); }}
          40%, 100% {{ opacity: 1; transform: translateX(0); }}
        }}
        @keyframes chargeInNeg {{
          0%, 20% {{ opacity: 0; transform: translateX(15px); }}
          40%, 100% {{ opacity: 1; transform: translateX(0); }}
        }}
        .efield-vector {{
          animation: efieldRamp {dur}s ease-in-out infinite;
        }}
        @keyframes efieldRamp {{
          0%, 22% {{ opacity: 0.1; stroke: #475569; }}
          50%, 100% {{ opacity: 1; stroke: #F59E0B; filter: drop-shadow(0 0 8px #F59E0B); }}
        }}
        .current-path {{
          stroke-dasharray: 8 14;
          animation: flowParticles 0.8s linear infinite;
        }}
        @keyframes flowParticles {{
          to {{ stroke-dashoffset: -22; }}
        }}
        """

        svg_html = f"""
        <svg viewBox="0 0 880 440" width="100%" height="100%" fill="none" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glowE" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="6" result="blur" />
              <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
            </filter>
          </defs>

          <!-- Top Positive Plate -->
          <rect x="260" y="100" width="36" height="240" rx="6" fill="#E11D48" stroke="#F43F5E" stroke-width="3" />
          <text x="220" y="225" fill="#F43F5E" font-size="20" font-weight="800" text-anchor="middle">ANODE (+)</text>

          <!-- Bottom Negative Plate -->
          <rect x="580" y="100" width="36" height="240" rx="6" fill="#0284C7" stroke="#38BDF8" stroke-width="3" />
          <text x="660" y="225" fill="#38BDF8" font-size="20" font-weight="800" text-anchor="middle">CATHODE (-)</text>

          <!-- Dielectric Gap Region -->
          <rect x="296" y="100" width="284" height="240" fill="rgba(30, 41, 59, 0.4)" stroke="#475569" stroke-width="1.5" stroke-dasharray="6 6" />
          <text x="438" y="315" fill="#94A3B8" font-size="14" font-weight="700" letter-spacing="1.5" text-anchor="middle">DIELECTRIC MEDIUM</text>

          <!-- Accumulating Charge Symbols (+ and -) -->
          <g class="charge-pos">
            <circle cx="278" cy="130" r="9" fill="#FFFFFF" /><text x="278" y="135" fill="#E11D48" font-size="16" font-weight="900" text-anchor="middle">+</text>
            <circle cx="278" cy="170" r="9" fill="#FFFFFF" /><text x="278" y="175" fill="#E11D48" font-size="16" font-weight="900" text-anchor="middle">+</text>
            <circle cx="278" cy="210" r="9" fill="#FFFFFF" /><text x="278" y="215" fill="#E11D48" font-size="16" font-weight="900" text-anchor="middle">+</text>
            <circle cx="278" cy="250" r="9" fill="#FFFFFF" /><text x="278" y="255" fill="#E11D48" font-size="16" font-weight="900" text-anchor="middle">+</text>
            <circle cx="278" cy="290" r="9" fill="#FFFFFF" /><text x="278" y="295" fill="#E11D48" font-size="16" font-weight="900" text-anchor="middle">+</text>
          </g>

          <g class="charge-neg">
            <circle cx="598" cy="130" r="9" fill="#FFFFFF" /><text x="598" y="134" fill="#0284C7" font-size="18" font-weight="900" text-anchor="middle">-</text>
            <circle cx="598" cy="170" r="9" fill="#FFFFFF" /><text x="598" y="174" fill="#0284C7" font-size="18" font-weight="900" text-anchor="middle">-</text>
            <circle cx="598" cy="210" r="9" fill="#FFFFFF" /><text x="598" y="214" fill="#0284C7" font-size="18" font-weight="900" text-anchor="middle">-</text>
            <circle cx="598" cy="250" r="9" fill="#FFFFFF" /><text x="598" y="254" fill="#0284C7" font-size="18" font-weight="900" text-anchor="middle">-</text>
            <circle cx="598" cy="290" r="9" fill="#FFFFFF" /><text x="598" y="294" fill="#0284C7" font-size="18" font-weight="900" text-anchor="middle">-</text>
          </g>

          <!-- Electric Field Lines Across Plates -->
          <g class="efield-vector">
            <path d="M 296 140 L 580 140" stroke-width="3" stroke-dasharray="6 4" />
            <path d="M 296 180 L 580 180" stroke-width="3" stroke-dasharray="6 4" />
            <path d="M 296 220 L 580 220" stroke-width="3.5" stroke-dasharray="6 4" />
            <path d="M 296 260 L 580 260" stroke-width="3" stroke-dasharray="6 4" />
            <path d="M 296 300 L 580 300" stroke-width="3" stroke-dasharray="6 4" />
            <text x="438" y="200" fill="#F59E0B" font-size="16" font-weight="800" text-anchor="middle">ELECTRIC FIELD E(t)</text>
          </g>

          <!-- External Circuit Leads -->
          <path class="current-path" d="M 100 220 L 260 220" stroke="#F43F5E" stroke-width="6" stroke-linecap="round" />
          <path class="current-path" d="M 616 220 L 780 220" stroke="#38BDF8" stroke-width="6" stroke-linecap="round" />
        </svg>
        """

        state_badges_html = """
        <div style="display: flex; gap: 20px; justify-content: center; margin-bottom: 20px;">
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #F59E0B; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #F59E0B;">
            V<sub>C</sub>(t): EXPONENTIAL CHARGE RAMP
          </div>
          <div style="padding: 10px 24px; background: rgba(30, 41, 59, 0.85); border: 2px solid #38BDF8; border-radius: 9999px; font-size: 20px; font-weight: 800; color: #38BDF8;">
            DIELECTRIC FIELD: E<sub>max</sub> AT SATURATION
          </div>
        </div>
        """

    return {
        "component_key": component_key,
        "title": title,
        "badge": badge,
        "summary": summary,
        "css_styles": css_styles,
        "svg_html": svg_html,
        "state_badges_html": state_badges_html
    }



def generate_slot_headline(sentence_text: str, topic: str = "", max_words: int = 5) -> str:
    """
    Generate a crisp 3-5 word headline from sentence_text for diagram slots.
    Ensures diagram slots do NOT display the global topic.
    """
    if not sentence_text:
        return "Technical Principle"

    text = sentence_text.strip()
    text_lower = text.lower()

    # 1. Capacitor / Dielectric / Physics heuristics
    if any(k in text_lower for k in ["microscopic", "dipole", "align"]) and "lock" not in text_lower:
        return "Microscopic Electric Dipoles"
    if any(k in text_lower for k in ["lock", "frozen", "saturat"]) and any(k in text_lower for k in ["dipole", "bias", "voltage", "field"]):
        return "Dipoles Lock Under DC Bias"
    if any(k in text_lower for k in ["half", "fifty percent", "plummet", "drop", "lose"]) and "capacitance" in text_lower:
        return "Capacitance Drops by 50%"
    if any(k in text_lower for k in ["piezoelectric", "crack", "vibrat", "acoustic"]):
        return "Piezoelectric Acoustic Stress"
    if any(k in text_lower for k in ["dielectric", "permittivity", "polarization", "ferroelectric"]):
        return "Ferroelectric Polarization"

    # 2. Semiconductor / MOSFET heuristics
    if any(k in text_lower for k in ["inversion", "channel", "oxide"]):
        return "Inversion Channel Formation"
    if any(k in text_lower for k in ["zero gate current", "insulated gate", "high impedance"]):
        return "Zero Gate Current Control"
    if any(k in text_lower for k in ["depletion", "barrier", "pn junction"]):
        return "Depletion Barrier Modulation"
    if any(k in text_lower for k in ["drift", "conduction", "electron flow"]):
        return "Carrier Conduction Flow"

    # 3. Inductor / Transformer / Magnetic heuristics
    if any(k in text_lower for k in ["magnetic flux", "core", "mutual"]):
        return "Magnetic Flux Coupling"
    if any(k in text_lower for k in ["back emf", "inductive kick", "flyback"]):
        return "Back EMF Generation"

    # 4. Timer / Oscillator / Digital heuristics
    if any(k in text_lower for k in ["threshold", "comparator", "trigger"]):
        return "Dual Comparator Trigger"
    if any(k in text_lower for k in ["flip-flop", "discharge", "latch"]):
        return "Internal Latch & Discharge"

    # General extraction algorithm:
    # Strip conversational filler starters
    clean = re.sub(
        r"^(?i)(notice\s+(?:how|that)|as\s+you\s+can\s+see|here\s+is\s+why|when\s+you|in\s+fact|essentially|simply\s+put|remember\s+that|this\s+means\s+that|what\s+happens\s+is|inside\s+the|under\s+(?:an?|the))\s+",
        "",
        text
    ).strip()

    clauses = re.split(r"[,;:\.\-\—]", clean)
    primary_clause = clauses[0].strip() if clauses else clean

    stop_words = {
        "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
        "by", "from", "up", "about", "into", "through", "during", "before", "after",
        "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "do",
        "does", "did", "can", "could", "should", "would", "may", "might", "must",
        "this", "that", "these", "those", "it", "its", "you", "your", "we", "our"
    }

    words = re.findall(r"[A-Za-z0-9%]+", primary_clause)
    content_words = [w for w in words if w.lower() not in stop_words]

    if len(content_words) >= 3:
        headline_words = content_words[:max_words]
    elif len(words) >= 3:
        headline_words = words[:max_words]
    elif len(words) > 0:
        headline_words = words
    else:
        headline_words = ["Working", "Principle"]

    while len(headline_words) < 3 and topic:
        topic_words = [w for w in re.findall(r"[A-Za-z0-9%]+", topic) if w.lower() not in stop_words]
        for tw in topic_words:
            if tw.lower() not in [hw.lower() for hw in headline_words]:
                headline_words.append(tw)
                if len(headline_words) >= 3:
                    break
        break

    headline_words = headline_words[:max_words]
    return " ".join(w.capitalize() if not w.isupper() else w for w in headline_words)


def render_full_component_html(
    component_key: str,
    topic: str = "",
    sentence_text: str = "",
    duration: float = 3.0,
    scene_role: str = "hook"
) -> str:
    """
    Render a complete 1080x1920 standalone HTML composition using the physical working principle.
    Complies strictly with the HyperFrames DOM contract (root, clip, top 380px clear for subtitles).
    """
    spec = get_physical_animation(component_key, duration=duration)
    dur_str = f"{duration:.2f}"
    
    if scene_role == "diagram":
        clean_title = generate_slot_headline(sentence_text, topic)
        clean_sub = sentence_text.strip()
        badge_text = f"ANALYSIS · {spec['title'].upper()}"
    else:
        clean_title = topic if topic else spec["title"]
        clean_sub = sentence_text if sentence_text else spec["summary"]
        badge_text = spec["badge"]

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0">
  <title>{clean_title}</title>
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
      background: #090D16;
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      color: #FFFFFF;
      box-sizing: border-box;
    }}
    .clip {{
      position: absolute;
      inset: 0;
      width: 1080px;
      height: 1920px;
      overflow: hidden;
    }}
    /* Strict Top 380px safe zone for subtitles */
    .scene-body {{
      position: absolute;
      top: 0;
      left: 0;
      width: 1080px;
      height: 1920px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-start;
      padding-top: 380px;
      padding-left: 50px;
      padding-right: 50px;
      padding-bottom: 80px;
      gap: 28px;
      text-align: center;
      box-sizing: border-box;
    }}
    /* Background Grid & Ambient Glow */
    .grid-bg {{
      position: absolute;
      inset: 0;
      background-image: 
        linear-gradient(rgba(0, 245, 212, 0.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0, 245, 212, 0.06) 1px, transparent 1px);
      background-size: 60px 60px;
    }}
    .radial-glow {{
      position: absolute;
      width: 800px;
      height: 800px;
      background: radial-gradient(circle, rgba(0, 245, 212, 0.12) 0%, rgba(123, 44, 191, 0.08) 50%, transparent 70%);
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      pointer-events: none;
    }}
    /* Neon Header Badge */
    .neon-badge {{
      display: inline-flex;
      align-items: center;
      gap: 12px;
      padding: 12px 30px;
      border-radius: 9999px;
      background: rgba(0, 245, 212, 0.12);
      border: 2px solid #00F5D4;
      box-shadow: 0 0 20px rgba(0, 245, 212, 0.35);
      font-size: 22px;
      font-weight: 800;
      letter-spacing: 2.5px;
      text-transform: uppercase;
      color: #00F5D4;
      margin-bottom: 24px;
    }}
    .neon-dot {{
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: #00F5D4;
      box-shadow: 0 0 10px #00F5D4;
    }}
    /* Typography */
    .kinetic-title {{
      font-size: 64px;
      font-weight: 900;
      line-height: 1.15;
      letter-spacing: -1px;
      background: linear-gradient(135deg, #FFFFFF 20%, #70A1FF 60%, #00F5D4 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin: 0 0 18px 0;
      max-width: 940px;
    }}
    .kinetic-sub {{
      font-size: 28px;
      font-weight: 500;
      line-height: 1.35;
      color: #94A3B8;
      max-width: 860px;
      margin: 0 0 28px 0;
    }}
    /* Main Simulation Card */
    .simulation-card {{
      width: 940px;
      background: rgba(15, 23, 42, 0.85);
      border: 2px solid rgba(56, 189, 248, 0.4);
      border-radius: 28px;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6), 0 0 35px rgba(56, 189, 248, 0.2);
      padding: 30px 25px 25px 25px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}
    .svg-container {{
      width: 880px;
      height: 440px;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    {spec["css_styles"]}
  </style>
</head>
<body>
  <div id="root" data-composition-id="reel-scene" data-no-timeline data-width="1080" data-height="1920" data-fps="30" data-duration="{dur_str}">
    <div id="clip-bg" class="clip" data-start="0" data-duration="{dur_str}" data-track-index="0">
      <div class="grid-bg"></div>
      <div class="radial-glow"></div>
    </div>
    <div id="clip-main" class="clip" data-start="0" data-duration="{dur_str}" data-track-index="1">
      <div class="scene-body">
        <div class="neon-badge">
          <span class="neon-dot"></span>
          <span>{badge_text}</span>
        </div>
        <h1 class="kinetic-title">{clean_title}</h1>
        <p class="kinetic-sub">{clean_sub}</p>

        <div class="simulation-card">
          {spec["state_badges_html"]}
          <div class="svg-container">
            {spec["svg_html"]}
          </div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""
    return html
