"""
SVG Symbols Generator - Dynamic IEEE 315 / IEC 60617 Standard Schematic Generator.

Powered by the schemdraw library dataset (150+ standard schematic elements).
Dynamically maps engineering and electronics topics to verified standard schematic SVGs.
"""

import re
import logging
from typing import Optional, Tuple, Callable, Any

logger = logging.getLogger(__name__)

# Try importing schemdraw and elements
try:
    import schemdraw
    import schemdraw.elements as elm
    import schemdraw.logic as logic
    HAS_SCHEMDRAW = True
except ImportError:
    HAS_SCHEMDRAW = False
    elm = None
    logic = None
    logger.warning("[svg_symbols] schemdraw is not installed. Standard SVG schematics disabled.")


def _clean_svg_markup(svg_str: str) -> str:
    """
    Strip XML headers, DOCTYPE, and enforce width/height 100% with preserved viewBox.
    """
    # Remove XML header and DOCTYPE declarations
    cleaned = re.sub(r"<\?xml[^>]*\?>", "", svg_str, flags=re.DOTALL)
    cleaned = re.sub(r"<!DOCTYPE[^>]*>", "", cleaned, flags=re.DOTALL)
    cleaned = cleaned.strip()

    # Find the opening <svg ...> tag
    svg_tag_match = re.search(r"<svg([^>]*)>", cleaned, flags=re.IGNORECASE)
    if not svg_tag_match:
        return cleaned

    attrs = svg_tag_match.group(1)

    # Ensure viewBox exists; if missing, extract width/height to make a viewBox
    if "viewBox" not in attrs:
        w_m = re.search(r'width="([^"]+)"', attrs)
        h_m = re.search(r'height="([^"]+)"', attrs)
        if w_m and h_m:
            w_val = re.sub(r"[^\d.]", "", w_m.group(1))
            h_val = re.sub(r"[^\d.]", "", h_m.group(1))
            attrs += f' viewBox="0 0 {w_val} {h_val}"'

    # Replace width="..." and height="..." with 100%
    attrs = re.sub(r'width="[^"]+"', 'width="100%"', attrs)
    attrs = re.sub(r'height="[^"]+"', 'height="100%"', attrs)

    # If width or height wasn't in attrs at all, add them
    if 'width="100%"' not in attrs:
        attrs = f' width="100%"' + attrs
    if 'height="100%"' not in attrs:
        attrs = f' height="100%"' + attrs

    # Reconstruct SVG
    new_tag = f"<svg{attrs}>"
    cleaned = cleaned[: svg_tag_match.start()] + new_tag + cleaned[svg_tag_match.end() :]
    return cleaned


def _render_schemdraw_element(builder_func: Callable[[], Any], stroke_color: str = "#38BDF8") -> Optional[str]:
    """
    Instantiate an element with schemdraw, render to SVG, and post-process.
    """
    if not HAS_SCHEMDRAW:
        return None

    try:
        d = schemdraw.Drawing(show=False)
        # Configure stroke width, color, and font for high-contrast neon dark mode
        d.config(lw=3.5, color=stroke_color, fontsize=15)
        
        element = builder_func()
        if element is not None:
            d.add(element)
        
        svg_bytes = d.get_imagedata("svg")
        svg_str = svg_bytes.decode("utf-8")
        return _clean_svg_markup(svg_str)
    except Exception as e:
        logger.warning(f"[svg_symbols] schemdraw render error: {e}")
        return None


# ─────────────────────────────────────────────────────────────────────────────
# 50+ Core IEEE 315 / IEC 60617 Component Factories
# ─────────────────────────────────────────────────────────────────────────────

def _make_pnp():
    return elm.BjtPnp(circle=True).label("B", "left").label("C", "bottom").label("E", "top")

def _make_npn():
    return elm.BjtNpn(circle=True).label("B", "left").label("C", "top").label("E", "bottom")

def _make_nfet():
    return elm.NFet().label("G", "left").label("D", "top").label("S", "bottom")

def _make_pfet():
    return elm.PFet().label("G", "left").label("D", "bottom").label("S", "top")

def _make_jfet():
    return elm.JFetN().label("G", "left").label("D", "top").label("S", "bottom")

def _make_igbt():
    if hasattr(elm, "IgbtN"):
        return elm.IgbtN().label("G", "left").label("C", "top").label("E", "bottom")
    return elm.BjtNpn(circle=True)

def _make_diode():
    return elm.Diode().label("Anode", "left").label("Cathode", "right")

def _make_zener():
    return elm.Zener().label("A", "left").label("K", "right")

def _make_led():
    return elm.LED().label("A", "left").label("K", "right")

def _make_photodiode():
    if hasattr(elm, "PhotoDiode"):
        return elm.PhotoDiode()
    return elm.Photodiode()

def _make_schottky():
    return elm.Schottky().label("A", "left").label("K", "right")

def _make_tunnel_diode():
    if hasattr(elm, "DiodeTunnel"):
        return elm.DiodeTunnel()
    return elm.Diode()

def _make_varactor():
    return elm.Varactor()

def _make_scr():
    if hasattr(elm, "SCR"):
        return elm.SCR()
    return elm.Scr()

def _make_triac():
    return elm.Triac()

def _make_diac():
    return elm.Diac()

def _make_resistor():
    return elm.Resistor().label("R", "top")

def _make_potentiometer():
    return elm.Potentiometer().label("Wiper", "top")

def _make_photoresistor():
    return elm.Photoresistor().label("LDR", "top")

def _make_thermistor():
    return elm.Thermistor().label("NTC/PTC", "top")

def _make_capacitor():
    return elm.Capacitor().label("C", "top")

def _make_capacitor_polar():
    return elm.Capacitor(polar=True).label("+", "left")

def _make_capacitor_var():
    if hasattr(elm, "CapacitorVar"):
        return elm.CapacitorVar()
    return elm.Capacitor()

def _make_inductor():
    if hasattr(elm, "Inductor2"):
        return elm.Inductor2(loops=4).label("L", "top")
    return elm.Inductor().label("L", "top")

def _make_transformer():
    if hasattr(elm, "Transformer"):
        return elm.Transformer(t1=4, t2=4)
    return elm.Transformer()

def _make_crystal():
    return elm.Crystal().label("XTAL", "top")

def _make_fuse():
    return elm.Fuse()

def _make_memristor():
    if hasattr(elm, "Memristor"):
        return elm.Memristor()
    return elm.Resistor()

def _make_opamp():
    return elm.Opamp(leads=True).label("+", "in1").label("-", "in2").label("OUT", "out")

def _make_555():
    if hasattr(elm, "Ic555"):
        return elm.Ic555()
    return elm.Ic(pins=[
        elm.IcPin(name="GND", pin="1", side="left"),
        elm.IcPin(name="TRIG", pin="2", side="left"),
        elm.IcPin(name="OUT", pin="3", side="left"),
        elm.IcPin(name="RESET", pin="4", side="left"),
        elm.IcPin(name="VCC", pin="8", side="right"),
        elm.IcPin(name="DISCH", pin="7", side="right"),
        elm.IcPin(name="THRES", pin="6", side="right"),
        elm.IcPin(name="CTRL", pin="5", side="right"),
    ])

def _make_battery():
    return elm.Battery().label("+", "top")

def _make_source_sin():
    return elm.SourceSin().label("AC", "top")

def _make_source_i():
    return elm.SourceI().label("I", "top")

def _make_source_v():
    return elm.SourceV().label("V", "top")

def _make_ground():
    return elm.Ground()

def _make_relay():
    return elm.Relay()

def _make_switch():
    return elm.Switch()

def _make_button():
    return elm.Button()

def _make_motor():
    return elm.Motor()

def _make_speaker():
    return elm.Speaker()

def _make_mic():
    return elm.Mic()

def _make_antenna():
    return elm.Antenna()

def _make_lamp():
    return elm.Lamp()

def _make_and():
    return logic.And().label("A", "in1").label("B", "in2").label("OUT", "out")

def _make_or():
    return logic.Or().label("A", "in1").label("B", "in2").label("OUT", "out")

def _make_not():
    return logic.Not().label("IN", "in").label("OUT", "out")

def _make_nand():
    return logic.Nand().label("A", "in1").label("B", "in2").label("OUT", "out")

def _make_nor():
    return logic.Nor().label("A", "in1").label("B", "in2").label("OUT", "out")

def _make_xor():
    return logic.Xor().label("A", "in1").label("B", "in2").label("OUT", "out")

def _make_xnor():
    return logic.Xnor().label("A", "in1").label("B", "in2").label("OUT", "out")


# Ordered list of (regex_pattern, component_name, factory_func)
# Highly specific terms MUST appear before generic terms!
SCHEMATIC_REGISTRY = [
    # ── Transistors & FETs ──
    (r"\b(pnp\s*(?:transistor|bjt)?|p-n-p)\b", "PNP Transistor", _make_pnp),
    (r"\b(npn\s*(?:transistor|bjt)?|n-p-n)\b", "NPN Transistor", _make_npn),
    (r"\b(nmos|n-channel\s*(?:mosfet|fet))\b", "NMOS Field-Effect Transistor", _make_nfet),
    (r"\b(pmos|p-channel\s*(?:mosfet|fet))\b", "PMOS Field-Effect Transistor", _make_pfet),
    (r"\b(mosfet|fet|metal-oxide-semiconductor)\b", "MOSFET", _make_nfet),
    (r"\b(jfet|junction\s*fet)\b", "JFET", _make_jfet),
    (r"\b(igbt|insulated\s*gate\s*bipolar)\b", "IGBT", _make_igbt),
    (r"\b(bjt|bipolar\s*junction\s*transistor|transistor)\b", "BJT Transistor", _make_npn),

    # ── Diodes & Thyristors ──
    (r"\b(zener\s*(?:diode)?)\b", "Zener Diode", _make_zener),
    (r"\b(led|light\s*emitting\s*diode)\b", "Light Emitting Diode (LED)", _make_led),
    (r"\b(photodiode|photo-diode|solar\s*cell)\b", "Photodiode", _make_photodiode),
    (r"\b(schottky\s*(?:diode)?)\b", "Schottky Diode", _make_schottky),
    (r"\b(tunnel\s*diode)\b", "Tunnel Diode", _make_tunnel_diode),
    (r"\b(varactor|varicap)\b", "Varactor Diode", _make_varactor),
    (r"\b(scr|thyristor|silicon\s*controlled\s*rectifier)\b", "Silicon Controlled Rectifier (SCR)", _make_scr),
    (r"\b(triac)\b", "TRIAC", _make_triac),
    (r"\b(diac)\b", "DIAC", _make_diac),
    (r"\b(diode|rectifier|p-n\s*junction)\b", "Diode", _make_diode),

    # ── Passive Components ──
    (r"\b(potentiometer|variable\s*resistor|rheostat|pot)\b", "Potentiometer", _make_potentiometer),
    (r"\b(photoresistor|ldr|light\s*dependent\s*resistor)\b", "Photoresistor (LDR)", _make_photoresistor),
    (r"\b(thermistor|ptc|ntc)\b", "Thermistor", _make_thermistor),
    (r"\b(resistor|resistance|ohm)\b", "Resistor", _make_resistor),
    (r"\b(electrolytic\s*capacitor|polarized\s*capacitor)\b", "Electrolytic Capacitor", _make_capacitor_polar),
    (r"\b(variable\s*capacitor|trimmer\s*capacitor)\b", "Variable Capacitor", _make_capacitor_var),
    (r"\b(capacitor|capacitance|farad)\b", "Capacitor", _make_capacitor),
    (r"\b(inductor|coil|inductance|choke)\b", "Inductor", _make_inductor),
    (r"\b(transformer)\b", "Transformer", _make_transformer),
    (r"\b(crystal|quartz|oscillator)\b", "Crystal Oscillator", _make_crystal),
    (r"\b(fuse)\b", "Fuse", _make_fuse),
    (r"\b(memristor)\b", "Memristor", _make_memristor),

    # ── Amplifiers, ICs & Sources ──
    (r"\b(op-amp|opamp|operational\s*amplifier|comparator)\b", "Operational Amplifier", _make_opamp),
    (r"\b(555\s*timer|555\s*ic|timer\s*ic|\bic\s*555\b)\b", "555 Timer IC", _make_555),
    (r"\b(battery|dc\s*source|dc\s*voltage)\b", "Battery (DC Source)", _make_battery),
    (r"\b(ac\s*source|alternating\s*current|sine\s*wave)\b", "AC Voltage Source", _make_source_sin),
    (r"\b(current\s*source)\b", "Current Source", _make_source_i),
    (r"\b(voltage\s*source)\b", "Voltage Source", _make_source_v),
    (r"\b(ground|earthing|earth\s*ground)\b", "Ground", _make_ground),

    # ── Electromechanical, Audio & RF ──
    (r"\b(relay)\b", "Relay", _make_relay),
    (r"\b(pushbutton|push-button|button)\b", "Pushbutton", _make_button),
    (r"\b(switch|spdt|spst)\b", "Switch", _make_switch),
    (r"\b(motor|dc\s*motor)\b", "Motor", _make_motor),
    (r"\b(speaker|buzzer)\b", "Speaker", _make_speaker),
    (r"\b(microphone|mic)\b", "Microphone", _make_mic),
    (r"\b(antenna|aerial)\b", "Antenna", _make_antenna),
    (r"\b(lamp|bulb|light\s*bulb)\b", "Lamp", _make_lamp),

    # ── Digital Logic Gates ──
    (r"\b(nand\s*gate|nand)\b", "NAND Gate", _make_nand),
    (r"\b(nor\s*gate|nor)\b", "NOR Gate", _make_nor),
    (r"\b(xnor\s*gate|xnor)\b", "XNOR Gate", _make_xnor),
    (r"\b(xor\s*gate|xor)\b", "XOR Gate", _make_xor),
    (r"\b(and\s*gate)\b", "AND Gate", _make_and),
    (r"\b(or\s*gate)\b", "OR Gate", _make_or),
    (r"\b(not\s*gate|inverter)\b", "NOT Gate (Inverter)", _make_not),
]


def get_standard_svg_for_topic(topic: str, sentence_text: str = "") -> Tuple[Optional[str], Optional[str]]:
    """
    Search topic and sentence text for electronic / logic keywords, render the
    corresponding schemdraw schematic, and return (clean_svg_str, component_name).

    Returns:
        (svg_snippet, component_name) if a match is found, else (None, None).
    """
    if not HAS_SCHEMDRAW:
        return None, None

    combined_text = f"{topic} {sentence_text}".lower()

    for pattern, comp_name, factory_func in SCHEMATIC_REGISTRY:
        if re.search(pattern, combined_text, flags=re.IGNORECASE):
            logger.info(f"[svg_symbols] Matched IEEE schematic component: '{comp_name}' for query '{topic}'")
            svg_str = _render_schemdraw_element(factory_func, stroke_color="#38BDF8")
            if svg_str:
                return svg_str, comp_name

    return None, None
