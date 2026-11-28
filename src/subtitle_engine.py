"""
Subtitle Engine - Renders word-by-word karaoke-style subtitles
and 3-layer kinetic captions with chapter headers modeled on stepper_motor / iphone_keyboard.
"""

import math
import logging
from typing import Dict, List, Optional, Tuple, Any

from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)


def _get_font(
    font_family: str = "Arial",
    size: int = 48,
    bold: bool = True,
    text: str = "",
    language: str = "en"
) -> ImageFont.FreeTypeFont:
    """Load bold Linux/POSIX font, using LiberationSans-Bold for English and NotoSansTelugu only for Telugu glyphs."""
    font_names = []

    has_telugu = any("\u0c00" <= ch <= "\u0c7f" for ch in (text or ""))
    if has_telugu:
        telugu_fonts = [
            "/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansTelugu-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansTelugu-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerifTelugu-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSerifTelugu-Regular.ttf",
        ]
        for tf in telugu_fonts:
            try:
                return ImageFont.truetype(tf, size)
            except (OSError, IOError):
                continue
    
    if bold:
        font_names.extend([
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            f"{font_family} Bold", f"{font_family}bd",
            "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf",
        ])

    font_names.extend([
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        f"{font_family}", f"{font_family}.ttf",
        "LiberationSans-Regular.ttf", "DejaVuSans.ttf",
    ])

    for name in font_names:
        try:
            return ImageFont.truetype(name, size)
        except (OSError, IOError):
            continue

    # Safe system font fallback
    for fb in [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        try:
            return ImageFont.truetype(fb, size)
        except Exception:
            pass

    logger.warning(f"[Subtitle] Could not load font '{font_family}', using default")
    return ImageFont.load_default()


def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
    """Wrap text to fit within max_width pixels."""
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        current_line.append(word)
        line = ' '.join(current_line)
        bbox = font.getbbox(line)
        if bbox[2] - bbox[0] > max_width and len(current_line) > 1:
            current_line.pop()
            lines.append(' '.join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines


# ============================================================================
# KINETIC 3-LAYER CAPTION & CHAPTER SYSTEM
# ============================================================================

def generate_kinetic_3layer_data(
    sentence_timings: List[Dict[str, Any]],
    chapter_cues: Optional[List[Dict[str, Any]]] = None,
    default_topic: str = "HOW IT WORKS",
) -> Dict[str, Any]:
    """
    Deconstructs sentence timings into:
    1. Layer 1: Top chapter headers (persistent pill with cyan border)
    2. Layer 2: Tight 1-2 word punchy kinetic caption chunks
    3. SFX Events: Synchronized earshot sound triggers (whoosh, pop, ding, click) throttled to >= 0.45s
    """
    import re

    # 1. Generate 1-2 word kinetic caption chunks
    all_chunks = []
    
    for s_idx, sent in enumerate(sentence_timings):
        text = sent.get("text", "")
        # Clean tags
        clean_text = re.sub(r'\[[a-zA-Z0-9]+\]', '', text).replace('[]', '').strip()
        if not clean_text:
            continue
            
        words = clean_text.split()
        if not words:
            continue
            
        s_start = float(sent.get("start", 0.0))
        s_end = float(sent.get("end", s_start + 1.0))
        s_dur = max(0.2, s_end - s_start)
        
        # Group words into 1-2 word chunks
        word_groups = []
        i = 0
        while i < len(words):
            # If 3 words remaining, make a 2 then a 1, or 1 then 2
            rem = len(words) - i
            if rem == 3:
                word_groups.append([words[i], words[i+1]])
                word_groups.append([words[i+2]])
                i += 3
            elif rem >= 2:
                word_groups.append([words[i], words[i+1]])
                i += 2
            else:
                word_groups.append([words[i]])
                i += 1
                
        # Allocate proportional time based on character lengths
        char_counts = [sum(len(w) for w in grp) for grp in word_groups]
        total_chars = max(1, sum(char_counts))
        
        curr_t = s_start
        for g_idx, grp in enumerate(word_groups):
            grp_dur = (char_counts[g_idx] / total_chars) * s_dur
            chunk_start = curr_t
            chunk_end = curr_t + grp_dur
            
            all_chunks.append({
                "words": grp,
                "text": " ".join(grp),
                "start": chunk_start,
                "end": chunk_end,
                "sentence_idx": s_idx,
            })
            curr_t = chunk_end
            
    # 2. Build or resolve Chapter Headers (Layer 1)
    if chapter_cues and len(chapter_cues) > 0:
        chapters = chapter_cues
    else:
        # Auto-derive 3 to 4 progressive chapters from the timeline
        total_time = sentence_timings[-1].get("end", 12.0) if sentence_timings else 12.0
        preset_headers = [
            "THE CORE PRINCIPLE",
            "HOW IT OPERATES",
            "THE HIDDEN MECHANISM",
            "KEY TAKEAWAY",
        ]
        num_chapters = min(len(preset_headers), max(2, int(total_time // 3.5)))
        step = total_time / num_chapters
        chapters = []
        for c_i in range(num_chapters):
            c_start = round(c_i * step, 2)
            c_end = round((c_i + 1) * step, 2) if c_i < num_chapters - 1 else total_time
            chapters.append({
                "title": preset_headers[c_i % len(preset_headers)],
                "start": c_start,
                "end": c_end,
            })
            
    # 3. Generate Synchronized SFX Events (Trimmed Rule: Chapter cuts + <=1 hero emphasis per beat, >=1.1s cooldown)
    raw_sfx_events = []
    
    # Chapter header introductions -> "whoosh" / "ding" / "click"
    for idx, ch in enumerate(chapters):
        ch_sfx = ch.get("sfx")
        if not ch_sfx:
            if idx == 0:
                ch_sfx = "whoosh"
            elif idx == 1:
                ch_sfx = "ding"
            elif idx == len(chapters) - 1:
                ch_sfx = "click"
            else:
                ch_sfx = "pop"
                
        raw_sfx_events.append({
            "t": round(float(ch["start"]), 3),
            "kind": ch_sfx,
            "gain_db": -12.0,
            "origin": f"chapter_{ch['title']}",
            "priority": 10,
        })
        
    # At most 1 hero emphasis hit per sentence/beat (numbers or key technical nouns)
    EMPHASIS_KEYWORDS = {
        "INVISIBLE", "EXPAND", "ALGORITHM", "PREDICTS", "NEVER", "MISS",
        "THUMB", "ACCURACY", "SECRET", "TRICK", "TARGET", "PROBABILITY",
        "CELL", "LOCK", "ROW", "COLUMN", "DATA", "BUS", "BILLIONS", "CYCLES", "ADDRESS", "PINPOINTING"
    }
    
    has_explicit_hero = any("hero_sfx" in s for s in sentence_timings)

    for sent in sentence_timings:
        sent_start = float(sent.get("start", 0.0))
        sent_end = float(sent.get("end", sent_start + 3.0))
        words = sent.get("words", [])
        
        # Support explicit hero_sfx if declared on sentence/beat
        if "hero_sfx" in sent and isinstance(sent["hero_sfx"], dict):
            h_cfg = sent["hero_sfx"]
            raw_sfx_events.append({
                "t": round(float(h_cfg.get("t", (sent_start + sent_end) / 2)), 3),
                "kind": h_cfg.get("kind", "ding"),
                "gain_db": float(h_cfg.get("gain_db", -14.0)),
                "origin": "explicit_hero_sfx",
                "priority": 8,
            })
            continue

        # Otherwise auto-detect 1 hero SFX if no explicit hero declared and sentence has enough room (>= 2.2s)
        if not has_explicit_hero and (sent_end - sent_start) >= 2.2:
            hero_word = None
            for w in words:
                w_text = w.get("word", "").strip().upper().strip(".,!?\"'")
                if any(c.isdigit() for c in w_text) or w_text in EMPHASIS_KEYWORDS:
                    w_t = float(w.get("start", 0.0))
                    if (w_t - sent_start) >= 1.0 and (sent_end - w_t) >= 1.0:
                        hero_word = w
                        break
                        
            if hero_word:
                w_t = float(hero_word.get("start", (sent_start + sent_end) / 2))
                raw_sfx_events.append({
                    "t": round(w_t, 3),
                    "kind": "pop",
                    "gain_db": -14.0,
                    "origin": f"hero_{hero_word.get('word')}",
                    "priority": 5,
                })
                
    # Throttle so SFX never spam closer than 1.1s (enforcing 5-7 crisp hits total)
    raw_sfx_events.sort(key=lambda x: (x["t"], -x.get("priority", 0)))
    throttled_sfx = []
    last_t = -999.0
    for ev in raw_sfx_events:
        t = ev["t"]
        if (t - last_t) >= 1.1:
            throttled_sfx.append({
                "t": round(t, 3),
                "kind": ev["kind"],
                "gain_db": ev["gain_db"]
            })
            last_t = t
            
    return {
        "chunks": all_chunks,
        "chapters": chapters,
        "sfx_events": throttled_sfx,
    }


def render_kinetic_3layer_frame(
    frame: Image.Image,
    current_time: float,
    kinetic_data: Dict[str, Any],
    config: Dict[str, Any],
    return_rgba: bool = False,
) -> Image.Image:
    """
    Renders the 3-Layer kinetic caption and chapter banner overlay onto a frame:
    - Layer 1: Top Chapter Header (y = 10%–13%): Persistent uppercase banner in dark/cyan pill.
    - Layer 2: 1-2 Word Punchy Kinetic Captions (y = 72%–76%): Scale-pop entrance, cyan keyword.
    """
    video_cfg = config.get("video", {})
    sub_cfg = config.get("subtitles", {})
    width = video_cfg.get("width", 1080)
    height = video_cfg.get("height", 1920)
    
    overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    if sub_cfg.get("enabled", True) is False:
        return overlay if return_rgba else frame
    draw = ImageDraw.Draw(overlay)
    
    # ── LAYER 1: Top Chapter Header (y = 10%–13%) ──
    chapters = kinetic_data.get("chapters", [])
    active_chapter = None
    for ch in chapters:
        if ch["start"] <= current_time < ch["end"]:
            active_chapter = ch
            break
            
    if active_chapter:
        ch_text = active_chapter.get("title", "").upper()
        ch_font_size = int(sub_cfg.get("chapter_font_size", 34))
        ch_font = _get_font(font_family="Arial", size=ch_font_size, bold=True)
        
        ch_bbox = ch_font.getbbox(ch_text)
        ch_w = ch_bbox[2] - ch_bbox[0]
        ch_h = ch_bbox[3] - ch_bbox[1]
        
        # Pill coordinates
        pad_x = 28
        pad_y = 12
        pill_w = ch_w + (pad_x * 2)
        pill_h = ch_h + (pad_y * 2)
        
        # Layer 1 top chapter header: y = 6.8% (~130px from top)
        pos_y_ratio = sub_cfg.get("chapter_pos_y", 0.068)
        pill_center_y = int(height * pos_y_ratio)
        pill_x1 = (width - pill_w) // 2
        pill_y1 = pill_center_y - (pill_h // 2)
        pill_x2 = pill_x1 + pill_w
        pill_y2 = pill_y1 + pill_h
        
        # Draw dark translucent cyan-bordered pill
        # rgba(10, 18, 30, 0.85) -> (10, 18, 30, 217)
        # border: 1px solid #00E5FF -> (0, 229, 255, 255)
        pill_bg = (10, 18, 30, 217)
        pill_border = (0, 229, 255, 255)
        
        draw.rounded_rectangle(
            [pill_x1, pill_y1, pill_x2, pill_y2],
            radius=12,
            fill=pill_bg,
            outline=pill_border,
            width=1,
        )
        
        # Draw Chapter Text in Pure White with subtle shadow
        text_x = pill_x1 + pad_x
        text_y = pill_y1 + pad_y - 2
        draw.text((text_x + 1, text_y + 1), ch_text, font=ch_font, fill=(0, 0, 0, 180))
        draw.text((text_x, text_y), ch_text, font=ch_font, fill=(255, 255, 255, 255))
        
    # ── LAYER 2: Punchy 1-2 Word Kinetic Captions (y = 72%–76%) ──
    chunks = kinetic_data.get("chunks", [])
    active_chunk = None
    for chunk in chunks:
        if chunk["start"] <= current_time < chunk["end"]:
            active_chunk = chunk
            break
            
    if active_chunk:
        words = active_chunk.get("words", [])
        chunk_start = active_chunk.get("start", 0.0)
        chunk_elapsed = current_time - chunk_start
        
        # Scale-pop entrance within first 0.08s
        base_size = int(sub_cfg.get("font_size", 68) * 1.05)
        if chunk_elapsed < 0.08:
            scale_factor = 1.0 + 0.12 * (1.0 - (chunk_elapsed / 0.08))
            effective_font_size = int(base_size * scale_factor)
        else:
            effective_font_size = base_size
            
        cap_font = _get_font(font_family="Arial", size=effective_font_size, bold=True)
        
        # Measure words and draw with outline and optional cyan keyword highlight
        word_render_data = []
        total_width = 0
        space_width = cap_font.getbbox(" ")[2] - cap_font.getbbox(" ")[0]
        
        for w_idx, w in enumerate(words):
            bbox = cap_font.getbbox(w)
            w_w = bbox[2] - bbox[0]
            w_h = bbox[3] - bbox[1]
            # Second word or words with numbers/capitalization highlighted in cyan
            is_highlight = (len(words) > 1 and w_idx == 1) or any(c.isupper() or c.isdigit() for c in w)
            color = (0, 229, 255, 255) if is_highlight else (255, 255, 255, 255)
            word_render_data.append({
                "word": w,
                "width": w_w,
                "height": w_h,
                "color": color,
            })
            total_width += w_w
            if w_idx < len(words) - 1:
                total_width += space_width
                
        # Layer 2 position: y = 67%–70% (default 0.68)
        cap_pos_y_ratio = sub_cfg.get("caption_pos_y", 0.68)
        center_y = int(height * cap_pos_y_ratio)

        # Constrain caption width so text never collides with host container
        host_safe_left = (sub_cfg.get("host_side") == "left") or bool(sub_cfg.get("host_safe_left", False))
        min_x = int(sub_cfg.get("caption_min_x", 285 if host_safe_left else 60))
        max_x = int(sub_cfg.get("caption_max_x", 1025 if host_safe_left else (750 if sub_cfg.get("host_safe_right", True) else width - 60)))
        default_max_w = (max_x - min_x) if host_safe_left else 680
        max_caption_width = int(sub_cfg.get("max_caption_width", default_max_w))
        if total_width > max_caption_width:
            shrink_ratio = max_caption_width / max(1, total_width)
            effective_font_size = max(36, int(effective_font_size * shrink_ratio))
            cap_font = _get_font(font_family="Arial", size=effective_font_size, bold=True)
            # Re-measure words
            total_width = 0
            space_width = cap_font.getbbox(" ")[2] - cap_font.getbbox(" ")[0]
            for item in word_render_data:
                bbox = cap_font.getbbox(item["word"])
                item["width"] = bbox[2] - bbox[0]
                item["height"] = bbox[3] - bbox[1]
                total_width += item["width"]
            total_width += space_width * (len(word_render_data) - 1)

        # Align horizontally inside safe region clear of host (bottom-left Oggy or legacy bottom-right)
        if host_safe_left:
            start_x = min_x + max(0, (max_x - min_x - total_width) // 2)
        else:
            start_x = (width - total_width) // 2
            if sub_cfg.get("host_safe_right", True) and start_x + total_width > 750:
                start_x = max(60, 750 - total_width)
        curr_x = start_x
        
        outline_w = 4
        outline_color = (0, 0, 0, 255)
        
        for item in word_render_data:
            w_str = item["word"]
            w_col = item["color"]
            w_y = center_y - (item["height"] // 2)
            
            # Thick black outline
            for ox in range(-outline_w, outline_w + 1):
                for oy in range(-outline_w, outline_w + 1):
                    if ox == 0 and oy == 0:
                        continue
                    draw.text((curr_x + ox, w_y + oy), w_str, font=cap_font, fill=outline_color)
                    
            # Primary colored word
            draw.text((curr_x, w_y), w_str, font=cap_font, fill=w_col)
            curr_x += item["width"] + space_width

    if return_rgba:
        return overlay
        
    if frame.mode != 'RGBA':
        frame = frame.convert('RGBA')
        
    frame = Image.alpha_composite(frame, overlay)
    return frame.convert('RGB')


# ============================================================================
# STANDARD / DISPATCH SUBTITLE RENDERER
# ============================================================================

def render_subtitle_frame(
    frame: Image.Image,
    sentence_data: Dict,
    current_time: float,
    config: Dict,
    return_rgba: bool = False,
) -> Image.Image:
    """
    Render subtitles onto a video frame with karaoke highlighting or kinetic 3-layer mode.
    """
    sub_cfg = config.get("subtitles", {})
    video_cfg = config.get("video", {})
    width = video_cfg.get("width", 1080)
    height = video_cfg.get("height", 1920)

    if sub_cfg.get("enabled", True) is False:
        if return_rgba:
            return Image.new("RGBA", (width, height), (0, 0, 0, 0))
        return frame

    mode = sub_cfg.get("mode", "karaoke")
    
    # If kinetic 3-layer mode or data is active, dispatch to 3-layer renderer
    if mode == "kinetic_3layer" and "kinetic_data" in sentence_data:
        return render_kinetic_3layer_frame(
            frame=frame,
            current_time=current_time,
            kinetic_data=sentence_data["kinetic_data"],
            config=config,
            return_rgba=return_rgba,
        )
    
    # Position — default 0.12 places subtitles near the top, above content images.
    pos_y_ratio = sub_cfg.get("position_y", 0.12)
    max_width_ratio = sub_cfg.get("max_width_ratio", 0.88)
    
    # Font
    font_family = sub_cfg.get("font_family", "Arial")
    font_size = int(sub_cfg.get("font_size", 48) * 1.12)
    font_bold = sub_cfg.get("font_bold", True)

    # Colors
    text_color = tuple(sub_cfg.get("text_color", [255, 255, 255]))
    highlight_color = tuple(sub_cfg.get("highlight_color", [0, 229, 255]))
    outline_color = tuple(sub_cfg.get("outline_color", [0, 0, 0]))
    outline_width = sub_cfg.get("outline_width", 3)
    
    # Background
    bg_enabled = sub_cfg.get("bg_enabled", True)
    bg_color = tuple(sub_cfg.get("bg_color", [10, 14, 22]))
    bg_opacity = sub_cfg.get("bg_opacity", 0.88)
    bg_padding = list(sub_cfg.get("bg_padding", [15, 25, 15, 25]))
    bg_corner_radius = sub_cfg.get("bg_corner_radius", 12)
    
    # Karaoke
    karaoke_enabled = sub_cfg.get("karaoke_enabled", True)
    entrance_anim = sub_cfg.get("entrance_animation", "fade_up")
    
    text = sentence_data.get("text", "")
    import re
    if text:
        text = re.sub(r'\[[a-zA-Z0-9]+\]', '', text)
        text = text.replace('[]', '').strip()
        
    words = sentence_data.get("words", [])
    if not words and text:
        words = text.split()
        
    cleaned_words = []
    for w in words:
        cleaned_w = re.sub(r'\[[a-zA-Z0-9]+\]', '', w)
        cleaned_w = cleaned_w.replace('[]', '').strip()
        if cleaned_w:
            cleaned_words.append(cleaned_w)
    words = cleaned_words
    start_time = sentence_data.get("start", 0)
    end_time = sentence_data.get("end", 0)
    
    if not text:
        return Image.new('RGBA', frame.size, (0, 0, 0, 0)) if return_rgba else frame
    
    # Calculate progress within this sentence
    duration = end_time - start_time
    if duration <= 0:
        return Image.new('RGBA', frame.size, (0, 0, 0, 0)) if return_rgba else frame
    
    elapsed = current_time - start_time
    progress = max(0.0, min(1.0, elapsed / duration))
    
    current_word_index = int(progress * len(words)) if karaoke_enabled else -1
    current_word_index = min(max(0, current_word_index), len(words) - 1)
    
    # Group words into chunks
    max_char_len = 48
    chunks = []
    current_chunk_words = []
    current_chunk_len = 0
    start_idx = 0
    
    for i, word in enumerate(words):
        added_len = len(word) + (1 if current_chunk_len > 0 else 0)
        ends_with_boundary = any(word.endswith(char) for char in ['.', '?', '!'])
        
        if current_chunk_len + added_len > max_char_len and current_chunk_words:
            chunks.append({
                "words": current_chunk_words,
                "start_idx": start_idx,
                "end_idx": i
            })
            current_chunk_words = [word]
            current_chunk_len = len(word)
            start_idx = i
        else:
            current_chunk_words.append(word)
            current_chunk_len += added_len
            
        if ends_with_boundary:
            chunks.append({
                "words": current_chunk_words,
                "start_idx": start_idx,
                "end_idx": i + 1
            })
            current_chunk_words = []
            current_chunk_len = 0
            start_idx = i + 1
            
    if current_chunk_words:
        chunks.append({
            "words": current_chunk_words,
            "start_idx": start_idx,
            "end_idx": len(words)
        })

    # Clean single-word orphan chunks
    cleaned_chunks = []
    for c in chunks:
        if cleaned_chunks and len(c["words"]) == 1:
            prev = cleaned_chunks[-1]
            if len(prev["words"]) >= 3:
                shift_word = prev["words"].pop()
                prev["end_idx"] -= 1
                c["words"].insert(0, shift_word)
                c["start_idx"] -= 1
                cleaned_chunks.append(c)
            else:
                prev["words"].extend(c["words"])
                prev["end_idx"] = c["end_idx"]
        else:
            cleaned_chunks.append(c)

    if len(cleaned_chunks) > 1 and len(cleaned_chunks[-1]["words"]) == 1:
        prev = cleaned_chunks[-2]
        if len(prev["words"]) >= 3:
            shift_word = prev["words"].pop()
            prev["end_idx"] -= 1
            cleaned_chunks[-1]["words"].insert(0, shift_word)
            cleaned_chunks[-1]["start_idx"] -= 1
        else:
            last = cleaned_chunks.pop()
            prev["words"].extend(last["words"])
            prev["end_idx"] = last["end_idx"]

    chunks = cleaned_chunks if cleaned_chunks else chunks
        
    selected_chunk = chunks[0]
    for chunk in chunks:
        if chunk["start_idx"] <= current_word_index < chunk["end_idx"]:
            selected_chunk = chunk
            break
            
    chunk_words = selected_chunk["words"]
    start_idx = selected_chunk["start_idx"]
    chunk_text = " ".join(chunk_words)
    
    font = _get_font(font_family, font_size, font_bold, text=chunk_text, language="en")
    max_text_width = int(width * max_width_ratio)
    
    if not chunk_words:
        return Image.new('RGBA', frame.size, (0, 0, 0, 0)) if return_rgba else frame
    
    lines = _wrap_text(chunk_text, font, max_text_width)
    overlay = Image.new('RGBA', frame.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    line_height = font_size + 8
    total_text_height = len(lines) * line_height
    text_y = int(height * pos_y_ratio) - total_text_height // 2
    
    anim_progress = min(1.0, elapsed / 0.3) if elapsed >= 0 else 0
    exit_progress = min(1.0, (end_time - current_time) / 0.3)
    
    y_offset = 0
    if entrance_anim == "fade_up":
        y_offset = int((1 - anim_progress) * 30)
    text_y += y_offset
    
    # Draw background box
    if bg_enabled and lines:
        max_line_width = 0
        for line in lines:
            bbox = font.getbbox(line)
            line_w = bbox[2] - bbox[0]
            max_line_width = max(max_line_width, line_w)
        
        pad = bg_padding
        bg_x1 = (width - max_line_width) // 2 - pad[3]
        bg_y1 = text_y - pad[0]
        bg_x2 = (width + max_line_width) // 2 + pad[1]
        bg_y2 = text_y + total_text_height + pad[2]
        
        bg_alpha = int(255 * bg_opacity)
        bg_rgba = bg_color + (bg_alpha,)
        
        draw.rounded_rectangle(
            [bg_x1, bg_y1, bg_x2, bg_y2],
            radius=bg_corner_radius,
            fill=bg_rgba,
        )
    
    # Draw text with karaoke highlighting
    word_index = start_idx
    
    for line_idx, line in enumerate(lines):
        y_pos = text_y + line_idx * line_height
        line_words = line.split()
        
        bbox = font.getbbox(line)
        line_width = bbox[2] - bbox[0]
        x_start = (width - line_width) // 2
        
        if karaoke_enabled:
            x_pos = x_start
            for word in line_words:
                word_display = word + " "
                word_bbox = font.getbbox(word_display)
                word_width = word_bbox[2] - word_bbox[0]
                
                is_current = word_index == current_word_index
                color = highlight_color if is_current else (255, 255, 255)
                
                text_alpha = 255
                color_rgba = color + (text_alpha,)
                outline_rgba = outline_color + (text_alpha,)
                
                for ox in range(-outline_width, outline_width + 1):
                    for oy in range(-outline_width, outline_width + 1):
                        if ox == 0 and oy == 0:
                            continue
                        draw.text((x_pos + ox, y_pos + oy), word_display, font=font, fill=outline_rgba)
                
                draw.text((x_pos, y_pos), word_display, font=font, fill=color_rgba)
                x_pos += word_width
                word_index += 1
        else:
            text_alpha = 255
            color_rgba = text_color + (text_alpha,)
            outline_rgba = outline_color + (text_alpha,)
            
            for ox in range(-outline_width, outline_width + 1):
                for oy in range(-outline_width, outline_width + 1):
                    if ox == 0 and oy == 0:
                        continue
                    draw.text((x_start + ox, y_pos + oy), line, font=font, fill=outline_rgba)
            
            draw.text((x_start, y_pos), line, font=font, fill=color_rgba)
    
    if return_rgba:
        return overlay

    if frame.mode != 'RGBA':
        frame = frame.convert('RGBA')
    
    frame = Image.alpha_composite(frame, overlay)
    return frame.convert('RGB')
