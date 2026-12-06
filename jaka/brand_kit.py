# SPDX-License-Identifier: AGPL-3.0-or-later
"""Persistent Brand Kit management & Pillow RGBA watermark rendering for JAKA."""

import json
import math
import os
import uuid
from typing import Any, Dict, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from .clipper.subtitles import _load_font

PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(PACKAGE_DIR)
BRAND_KIT_FILE = os.path.join(BASE_DIR, "brand_kit.json")
BRAND_ASSETS_DIR = os.path.join(BASE_DIR, "brand_assets")

ALLOWED_LOGO_EXTS = frozenset({".png", ".jpg", ".jpeg", ".webp"})
MAX_LOGO_BYTES = 10 * 1024 * 1024  # 10 MB

ALLOWED_POSITIONS = frozenset({"top_left", "top_right", "bottom_left", "bottom_right"})
ALLOWED_SUB_STYLES = frozenset({
    "none", "selene", "amber_karaoke", "crisp_clean",
    "pill_box", "condensed_impact", "word_focus",
})

DEFAULT_BRAND_KIT: Dict[str, Any] = {
    "enabled": False,
    "handle_text": "",
    "logo_filename": "",
    "logo_url": "",
    "position": "top_right",
    "opacity": 82,
    "scale": 100,
    "accent_color": "#f59e0b",
    "default_subtitle_style": "none",
}


def _brand_kit_file_path() -> str:
    return os.getenv("JAKA_BRAND_KIT_FILE") or BRAND_KIT_FILE


def _brand_assets_dir() -> str:
    return os.getenv("JAKA_BRAND_ASSETS_DIR") or BRAND_ASSETS_DIR


def _sanitize_brand_kit(raw: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    data = dict(DEFAULT_BRAND_KIT)
    if isinstance(raw, dict):
        data["enabled"] = bool(raw.get("enabled", False))
        data["handle_text"] = " ".join(str(raw.get("handle_text") or "").split()).strip()[:48]
        pos = str(raw.get("position") or "top_right").strip().lower()
        data["position"] = pos if pos in ALLOWED_POSITIONS else "top_right"
        try:
            op = int(round(float(raw.get("opacity", 82))))
        except (TypeError, ValueError):
            op = 82
        data["opacity"] = max(15, min(100, op))
        try:
            sc = int(round(float(raw.get("scale", 100))))
        except (TypeError, ValueError):
            sc = 100
        data["scale"] = max(50, min(180, sc))
        accent = str(raw.get("accent_color") or "#f59e0b").strip()
        if not (len(accent) == 7 and accent.startswith("#") and all(c in "0123456789abcdefABCDEF" for c in accent[1:])):
            accent = "#f59e0b"
        data["accent_color"] = accent.lower()
        sub = str(raw.get("default_subtitle_style") or "none").strip().lower()
        data["default_subtitle_style"] = sub if sub in ALLOWED_SUB_STYLES else "none"

        logo_fn = os.path.basename(str(raw.get("logo_filename") or "").strip())
        if logo_fn and os.path.isfile(os.path.join(_brand_assets_dir(), logo_fn)):
            data["logo_filename"] = logo_fn
            data["logo_url"] = f"/brand-assets/{logo_fn}"
        else:
            data["logo_filename"] = ""
            data["logo_url"] = ""
    return data


def load_brand_kit() -> Dict[str, Any]:
    path = _brand_kit_file_path()
    if not os.path.isfile(path):
        return dict(DEFAULT_BRAND_KIT)
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        return _sanitize_brand_kit(raw)
    except Exception:
        return dict(DEFAULT_BRAND_KIT)


def save_brand_kit(updates: Dict[str, Any]) -> Dict[str, Any]:
    current = load_brand_kit()
    merged = {**current, **(updates or {})}
    clean = _sanitize_brand_kit(merged)
    path = _brand_kit_file_path()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = f"{path}.{uuid.uuid4().hex[:6]}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(clean, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)
    return clean


def save_brand_logo(filename: str, raw_bytes: bytes) -> Dict[str, Any]:
    if not raw_bytes:
        raise ValueError("Logo file is empty.")
    if len(raw_bytes) > MAX_LOGO_BYTES:
        raise ValueError("Logo file exceeds 10 MB limit.")
    ext = os.path.splitext(os.path.basename(filename or "logo.png"))[1].lower()
    if ext not in ALLOWED_LOGO_EXTS:
        raise ValueError(f"Unsupported logo format ({ext or 'unknown'}). Use PNG, JPG, or WebP.")

    assets_dir = _brand_assets_dir()
    os.makedirs(assets_dir, exist_ok=True)
    new_fn = f"brand_logo_{uuid.uuid4().hex[:8]}.png"
    dst = os.path.join(assets_dir, new_fn)

    # Validate & normalize to crisp RGBA PNG (max 512px) via Pillow
    import io
    with Image.open(io.BytesIO(raw_bytes)) as img:
        rgba = img.convert("RGBA")
        rgba.thumbnail((512, 512), Image.Resampling.LANCZOS)
        rgba.save(dst, format="PNG")

    # Remove previous logo file if any
    prev = load_brand_kit()
    old_fn = prev.get("logo_filename")
    if old_fn and old_fn != new_fn:
        old_path = os.path.join(assets_dir, old_fn)
        if os.path.isfile(old_path):
            try:
                os.remove(old_path)
            except OSError:
                pass

    return save_brand_kit({"logo_filename": new_fn, "enabled": True})


def delete_brand_logo() -> Dict[str, Any]:
    prev = load_brand_kit()
    old_fn = prev.get("logo_filename")
    if old_fn:
        old_path = os.path.join(_brand_assets_dir(), old_fn)
        if os.path.isfile(old_path):
            try:
                os.remove(old_path)
            except OSError:
                pass
    return save_brand_kit({"logo_filename": "", "logo_url": ""})


def get_brand_logo_path(cfg: Optional[Dict[str, Any]] = None) -> Optional[str]:
    kit = cfg if isinstance(cfg, dict) else load_brand_kit()
    fn = os.path.basename(str(kit.get("logo_filename") or "").strip())
    if not fn:
        return None
    full = os.path.join(_brand_assets_dir(), fn)
    return full if os.path.isfile(full) else None


def _hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = str(hex_str or "#f59e0b").lstrip("#")
    if len(h) != 6:
        return (245, 158, 11)
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return (245, 158, 11)


def _corner_overlay_expr(position: str, margin_x: int, margin_y: int) -> Tuple[str, str]:
    pos = str(position or "top_right").strip().lower()
    if pos == "top_left":
        return str(margin_x), str(margin_y)
    if pos == "bottom_left":
        return str(margin_x), f"H-h-{margin_y}"
    if pos == "bottom_right":
        return f"W-w-{margin_x}", f"H-h-{margin_y}"
    return f"W-w-{margin_x}", str(margin_y)


def render_brand_watermark_png(
    cfg: Dict[str, Any],
    frame_w: int,
    frame_h: int,
    out_path: str,
) -> Optional[Tuple[str, str, str]]:
    """Render a crisp RGBA watermark PNG (logo + optional @handle pill) with opacity.

    Returns (out_path, x_expr, y_expr) or None if Brand Kit is disabled or empty.
    """
    if not isinstance(cfg, dict) or not cfg.get("enabled"):
        return None

    handle = " ".join(str(cfg.get("handle_text") or "").split()).strip()[:48]
    logo_path = get_brand_logo_path(cfg)
    if not handle and not logo_path:
        return None

    base_dim = max(320, min(int(frame_w or 720), int(frame_h or 1280)))
    scale = max(0.5, min(1.8, float(cfg.get("scale", 100)) / 100.0))
    opacity_f = max(0.15, min(1.0, float(cfg.get("opacity", 82)) / 100.0))

    logo_img: Optional[Image.Image] = None
    logo_h = max(24, int(base_dim * 0.058 * scale))
    if logo_path:
        try:
            with Image.open(logo_path) as im:
                rgba = im.convert("RGBA")
                aspect = rgba.width / max(1, rgba.height)
                target_h = logo_h
                target_w = max(16, min(int(base_dim * 0.22 * scale), int(round(target_h * aspect))))
                logo_img = rgba.resize((target_w, target_h), Image.Resampling.LANCZOS)
        except Exception:
            logo_img = None

    font = None
    txt_w = txt_h = 0
    txt_left = txt_top = 0
    stroke = 1
    if handle:
        font_sz = max(14, int(base_dim * 0.032 * scale))
        font = _load_font(font_sz)
        stroke = max(1, font_sz // 16)
        probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        l, t, r, b = probe.textbbox((0, 0), handle, font=font, stroke_width=stroke)
        txt_left, txt_top = int(l), int(t)
        txt_w = max(1, math.ceil(r - l))
        txt_h = max(1, math.ceil(b - t))

    if logo_img is None and not handle:
        return None

    gap = max(8, int(base_dim * 0.014 * scale)) if (logo_img and handle) else 0
    pad_x = max(12, int(base_dim * 0.020 * scale)) if handle else 4
    pad_y = max(8, int(base_dim * 0.012 * scale)) if handle else 4
    content_w = (logo_img.width if logo_img else 0) + gap + txt_w
    content_h = max(logo_img.height if logo_img else 0, txt_h)
    total_w = content_w + pad_x * 2
    total_h = content_h + pad_y * 2

    canvas = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    if handle:
        ar, ag, ab = _hex_to_rgb(cfg.get("accent_color", "#f59e0b"))
        radius = max(10, min(24, total_h // 2))
        draw.rounded_rectangle(
            [(1, 1), (total_w - 2, total_h - 2)],
            radius=radius,
            fill=(8, 13, 24, 185),
            outline=(ar, ag, ab, 215),
            width=2,
        )

    cur_x = pad_x
    if logo_img is not None:
        ly = (total_h - logo_img.height) // 2
        canvas.alpha_composite(logo_img, (cur_x, ly))
        cur_x += logo_img.width + gap

    if handle and font is not None:
        ty = (total_h - txt_h) // 2 - txt_top
        draw.text(
            (cur_x - txt_left, ty),
            handle,
            font=font,
            fill=(248, 250, 252, 255),
            stroke_width=stroke,
            stroke_fill=(7, 11, 20, 220),
        )

    # Apply global opacity multiplier cleanly to the alpha channel
    if opacity_f < 0.999:
        r_ch, g_ch, b_ch, a_ch = canvas.split()
        a_ch = a_ch.point(lambda p: int(round(p * opacity_f)))
        canvas = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))

    canvas.save(out_path, format="PNG")
    margin_x = max(18, int(frame_w * 0.04))
    margin_y = max(24, int(frame_h * 0.045))
    x_expr, y_expr = _corner_overlay_expr(cfg.get("position", "top_right"), margin_x, margin_y)
    return out_path, x_expr, y_expr
