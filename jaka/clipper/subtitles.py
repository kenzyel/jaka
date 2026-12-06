# SPDX-License-Identifier: MIT
# This file is part of JAKA's clip pipeline (derived from Luna). See jaka/clipper/LICENSE and
# THIRD_PARTY_NOTICES.md for the upstream notice.

"""Burn transcript segments into clips as rendered images.

Common FFmpeg builds, including Homebrew's, ship without the subtitles, ass and drawtext
filters. The overlay filter is always there, so the text is drawn with Pillow instead.
"""
import math
import os
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

MAX_LINES_PER_CUE = 2

# Windows caps a command line at ~32k chars and every rendered cue costs one
# -i plus a filter term, so past this the graph goes into a script file instead.
MAX_INLINE_OVERLAY_SCREENS = 40

# Pillow's bundled font only covers Latin. Prefer a system TrueType face with
# wider coverage; the path is resolved once and reused for every clip.
_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arialuni.ttf",
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/Helvetica.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
_RESOLVED_FONT_PATH: Optional[str] = None
_FONT_PATH_RESOLVED = False


def _resolve_font_path() -> Optional[str]:
    """Find a usable system font once, including fonts Pillow reports itself."""
    global _RESOLVED_FONT_PATH, _FONT_PATH_RESOLVED
    if _FONT_PATH_RESOLVED:
        return _RESOLVED_FONT_PATH
    _FONT_PATH_RESOLVED = True
    for candidate in _FONT_CANDIDATES:
        try:
            ImageFont.truetype(candidate, 16)
            _RESOLVED_FONT_PATH = candidate
            return _RESOLVED_FONT_PATH
        except (OSError, ValueError):
            continue
    try:
        # matplotlib ships DejaVu on platforms without a path we can hardcode
        from matplotlib import font_manager  # type: ignore
        resolved = font_manager.findfont("DejaVu Sans", fallback_to_default=False)
        ImageFont.truetype(resolved, 16)
        _RESOLVED_FONT_PATH = resolved
    except Exception:
        _RESOLVED_FONT_PATH = None
    return _RESOLVED_FONT_PATH


def _load_font(size: int) -> ImageFont.ImageFont:
    """Return a font with CJK/emoji coverage, falling back to Pillow's default."""
    path = _resolve_font_path()
    if path:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, ValueError):
            pass
    return ImageFont.load_default(size=size)


def segments_for_clip(segments: List[Dict], clip_start: float, clip_end: float) -> List[Dict]:
    """Return segments overlapping the clip, as cues timed from the start of the clip."""
    cues = []
    for seg in sorted(segments, key=lambda s: float(s["start"])):
        text = " ".join(str(seg.get("text", "")).split())
        start = max(float(seg["start"]), clip_start) - clip_start
        end = min(float(seg["end"]), clip_end) - clip_start
        if text and end > start:
            cues.append({"start": start, "end": end, "text": text})
    # Auto-captions overlap, and two cues on screen at once would be drawn on top of each other.
    for current, following in zip(cues, cues[1:]):
        current["end"] = min(current["end"], following["start"])
    return [c for c in cues if c["end"] > c["start"]]


def _wrap(text: str, font: ImageFont.ImageFont, max_width: int) -> List[str]:
    lines: List[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and font.getlength(candidate) > max_width:
            lines.append(current)
            current = ""
        if font.getlength(word) > max_width:
            # Character-level fallback wrap for CJK / unbroken long tokens
            buf = ""
            for ch in word:
                if buf and font.getlength(buf + ch) > max_width:
                    lines.append(buf)
                    buf = ch
                else:
                    buf += ch
            current = buf
        else:
            current = f"{current} {word}".strip()
    return lines + [current] if current else lines


def split_cue(cue: Dict, lines: List[str]) -> List[Tuple[float, float, List[str]]]:
    """Split a long cue into two-line screens, timed in proportion to their length."""
    screens = [lines[i:i + MAX_LINES_PER_CUE] for i in range(0, len(lines), MAX_LINES_PER_CUE)]
    total_chars = sum(len(line) for line in lines) or 1
    duration = cue["end"] - cue["start"]
    result = []
    start = cue["start"]
    for screen in screens:
        end = start + duration * sum(len(line) for line in screen) / total_chars
        result.append((start, end, screen))
        start = end
    return result


SUBTITLE_STYLES: Dict[str, Dict] = {
    "default": {"fill": "white", "stroke_fill": "black", "uppercase": False, "bg": None, "scale": 1.0},
    "selene": {"fill": "#FFFFFF", "stroke_fill": "#090D16", "uppercase": True, "bg": None, "scale": 1.06},
    "amber_karaoke": {"fill": "#FBBF24", "stroke_fill": "#0B0F1A", "uppercase": True, "bg": None, "scale": 1.08},
    "crisp_clean": {"fill": "#F8FAFC", "stroke_fill": "#0F172A", "uppercase": False, "bg": None, "scale": 0.96},
    "pill_box": {"fill": "#FFFFFF", "stroke_fill": "#000000", "uppercase": False, "bg": (10, 15, 28, 205), "scale": 0.94},
    "condensed_impact": {"fill": "#FDE047", "stroke_fill": "#000000", "uppercase": True, "bg": None, "scale": 1.14},
    "word_focus": {"fill": "#2DD4BF", "stroke_fill": "#070B14", "uppercase": True, "bg": (7, 11, 20, 175), "scale": 1.12},
}


def _draw_screen(
    lines: List[str],
    font: ImageFont.ImageFont,
    stroke: int,
    *,
    style: str = "default",
) -> Image.Image:
    preset = SUBTITLE_STYLES.get(str(style or "default").strip().lower(), SUBTITLE_STYLES["default"])
    use_lines = [ln.upper() for ln in lines] if preset.get("uppercase") else lines
    text = "\n".join(use_lines)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    left, top, right, bottom = probe.multiline_textbbox((0, 0), text, font=font, align="center", stroke_width=stroke)
    pad_x = 18 if preset.get("bg") else 2
    pad_y = 12 if preset.get("bg") else 2
    w = math.ceil(right - left) + pad_x * 2
    h = math.ceil(bottom - top) + pad_y * 2
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if preset.get("bg"):
        radius = max(10, min(22, h // 4))
        draw.rounded_rectangle([(0, 0), (w - 1, h - 1)], radius=radius, fill=preset["bg"])
    draw.multiline_text(
        (pad_x - left, pad_y - top),
        text,
        font=font,
        fill=preset["fill"],
        align="center",
        stroke_width=stroke,
        stroke_fill=preset["stroke_fill"],
    )
    return image


def render_hook_banner(
    hook_text: str,
    frame_w: int,
    frame_h: int,
    out_dir: str,
    duration: float = 3.5,
) -> Optional[Tuple[float, float, str, str]]:
    """Render an eye-catching opening Hook headline card for the first ~3.5 seconds."""
    clean = " ".join(str(hook_text or "").split()).strip()[:110]
    if not clean:
        return None
    size = max(14, int(min(frame_w, frame_h) * 0.048))
    font = _load_font(size)
    lines = _wrap(clean, font, int(frame_w * 0.80))[:3]
    text = "\n".join(lines)
    stroke = max(1, size // 14)
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    left, top, right, bottom = probe.multiline_textbbox((0, 0), text, font=font, align="center", stroke_width=stroke)
    pad_x, pad_y = 26, 16
    w = math.ceil(right - left) + pad_x * 2
    h = math.ceil(bottom - top) + pad_y * 2
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    radius = max(14, min(24, h // 3))
    draw.rounded_rectangle(
        [(1, 1), (w - 2, h - 2)],
        radius=radius,
        fill=(12, 19, 34, 228),
        outline=(245, 158, 11, 240),
        width=3,
    )
    draw.multiline_text(
        (pad_x - left, pad_y - top),
        text,
        font=font,
        fill="#FEF3C7",
        align="center",
        stroke_width=stroke,
        stroke_fill="#070B14",
    )
    path = os.path.join(out_dir, "hook_banner.png")
    img.save(path)
    return (0.0, max(1.5, float(duration)), path, "H*0.14")


def render_cues(
    cues: List[Dict],
    frame_w: int,
    frame_h: int,
    out_dir: str,
    style: str = "default",
    hook_text: Optional[str] = None,
    brand_kit: Optional[Dict] = None,
) -> List[Tuple]:
    """Render cues, optional opening hook banner, and optional Brand Kit watermark to PNG files."""
    preset = SUBTITLE_STYLES.get(str(style or "default").strip().lower(), SUBTITLE_STYLES["default"])
    scale = float(preset.get("scale") or 1.0)
    size = max(12, int(min(frame_w, frame_h) * 0.055 * scale))
    font = _load_font(size)
    stroke = max(1, size // 10)
    rendered: List[Tuple] = []

    if brand_kit and isinstance(brand_kit, dict) and brand_kit.get("enabled"):
        try:
            from ..brand_kit import render_brand_watermark_png
            wm_path = os.path.join(out_dir, "brand_watermark.png")
            wm = render_brand_watermark_png(brand_kit, frame_w, frame_h, wm_path)
            if wm:
                rendered.append((0.0, 86400.0, wm[0], wm[2], wm[1]))
        except Exception as exc:
            print(f"[brand_kit] watermark render skipped: {exc}", flush=True)

    if hook_text and str(hook_text).strip():
        banner = render_hook_banner(hook_text, frame_w, frame_h, out_dir)
        if banner:
            rendered.append(banner)

    for cue in cues:
        lines = _wrap(cue["text"], font, int(frame_w * 0.88))
        for start, end, screen in split_cue(cue, lines):
            path = os.path.join(out_dir, f"cue_{len(rendered):04d}.png")
            _draw_screen(screen, font, stroke, style=style).save(path)
            rendered.append((start, end, path))
    return rendered


def overlay_args(rendered: List[Tuple], base_filter: str) -> List[str]:
    """Build the FFmpeg inputs and filter graph, with the video source already as input 0."""
    inputs: List[str] = []
    graph = [f"[0:v]{base_filter}[v0]"] if base_filter else ["[0:v]setpts=PTS-STARTPTS[v0]"]
    for i, entry in enumerate(rendered, 1):
        start, end, path = entry[0], entry[1], entry[2]
        y_expr = entry[3] if len(entry) >= 4 and entry[3] else "H*0.86-h"
        x_expr = entry[4] if len(entry) >= 5 and entry[4] else "(W-w)/2"
        inputs += ["-i", path]
        if end >= 86000.0 and start <= 0.0:
            graph.append(f"[v{i - 1}][{i}:v]overlay=x={x_expr}:y={y_expr}[v{i}]")
        else:
            graph.append(
                f"[v{i - 1}][{i}:v]overlay=x={x_expr}:y={y_expr}:"
                f"enable='between(t,{start:.3f},{end:.3f})'[v{i}]"
            )
    return [*inputs, "-filter_complex", ";".join(graph), "-map", f"[v{len(rendered)}]", "-map", "0:a?"]


def overlay_args_script(rendered: List[Tuple[float, float, str]], base_filter: str, script_path: str) -> List[str]:
    """Like overlay_args, but write the filtergraph to a file ffmpeg reads itself."""
    args = overlay_args(rendered, base_filter)
    graph_index = args.index("-filter_complex")
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(args[graph_index + 1])
    return [*args[:graph_index], "-filter_complex_script", script_path, *args[graph_index + 2:]]
