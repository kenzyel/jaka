# SPDX-License-Identifier: AGPL-3.0-or-later
"""Platform-ready AI & Zero-API Caption, Title, and Hashtag Pack generator for TikTok, Reels, and Shorts."""

import json
import os
import re
from typing import Any, Dict, List, Optional

from .clipper.config import llm_provider
from .clipper.highlights import HOOK_STYLE_PROFILES, NICHE_PROFILES

_NICHE_HASHTAGS: Dict[str, List[str]] = {
    "podcast": ["#podcast", "#podcastindonesia", "#obrolanseru", "#cerita", "#clips"],
    "education": ["#edukasi", "#belajaronline", "#tipspintar", "#ilmubaru", "#tutorial"],
    "business": ["#bisnis", "#keuangan", "#pengusaha", "#tipsbisnis", "#finansial"],
    "gaming": ["#gaming", "#gamerindonesia", "#esports", "#clutch", "#gameplay"],
    "tech": ["#teknologi", "#ai", "#techreview", "#gadget", "#inovasi"],
    "comedy": ["#komedi", "#lucu", "#ngakak", "#hiburan", "#receh"],
    "motivation": ["#motivasi", "#selfgrowth", "#mindset", "#sukses", "#pengembangandiri"],
    "islamic": ["#dakwah", "#kajianislam", "#reminderislami", "#hijrah", "#nasihat"],
    "news": ["#berita", "#fakta", "#infoterkini", "#opini", "#viral"],
}

_PLATFORM_BASE_TAGS: Dict[str, List[str]] = {
    "tiktok": ["#fyp", "#foryou", "#tiktokindonesia"],
    "reels": ["#reels", "#reelsindonesia", "#explorepage"],
    "shorts": ["#shorts", "#youtubeshorts", "#shortsvideo"],
}

_STOPWORDS = frozenset({
    "yang", "dan", "di", "ke", "dari", "ini", "itu", "untuk", "dengan", "pada",
    "adalah", "jadi", "kalau", "bisa", "tidak", "nggak", "gak", "juga", "atau",
    "the", "and", "for", "that", "this", "with", "from", "you", "your", "are",
    "was", "were", "have", "has", "not", "but", "about", "what", "when", "clip",
    "video", "mp4", "mov", "mkv", "local", "workspace",
})


def _extract_topic_keywords(text: str, limit: int = 4) -> List[str]:
    words = re.findall(r"[A-Za-z0-9]{4,20}", str(text or ""))
    seen: set = set()
    out: List[str] = []
    for w in words:
        low = w.lower()
        if low in _STOPWORDS or low.isdigit() or low in seen:
            continue
        seen.add(low)
        out.append(low)
        if len(out) >= limit:
            break
    return out


def _clean_title_seed(title: str, transcript: str) -> str:
    clean = " ".join(str(title or "").split()).strip()
    clean = re.sub(r"\.(mp4|mov|mkv|webm|avi|m4v|mp3)$", "", clean, flags=re.IGNORECASE).strip()
    if clean and clean.lower() not in ("ai shorts", "media project", "local_video", "local video"):
        return clean[:90]
    tx = " ".join(str(transcript or "").split()).strip()
    if tx:
        first_sent = re.split(r"[.!?]\s+", tx)[0].strip()
        return first_sent[:85] if first_sent else "Momen Terbaik Video Ini"
    return "Momen Terbaik Video Ini"


def _offline_social_pack(
    title: str,
    transcript: str,
    niche: str,
    hook_style: str,
    hook_text: str,
    language: str,
) -> Dict[str, Any]:
    is_en = str(language or "id").strip().lower().startswith("en")
    seed = _clean_title_seed(title, transcript)
    niche_key = str(niche or "auto").strip().lower()
    niche_prof = NICHE_PROFILES.get(niche_key)
    niche_label = niche_prof["label"] if niche_prof else (niche.strip() if niche_key != "auto" else ("Creator" if is_en else "Kreator"))
    hook_key = str(hook_style or "auto").strip().lower()

    if hook_text and hook_text.strip():
        opener = hook_text.strip()
    elif hook_key == "curiosity":
        opener = f"Wait — did you know this about {seed}?" if is_en else f"Pernah kepikiran nggak soal {seed}?"
    elif hook_key == "bold_claim":
        opener = f"Most people get {seed} completely wrong." if is_en else f"Banyak orang masih salah paham soal {seed}."
    elif hook_key == "story":
        opener = f"Here's the turning point behind {seed}." if is_en else f"Ini titik balik di balik {seed}."
    elif hook_key == "listicle":
        opener = f"Save this quick breakdown on {seed}." if is_en else f"Simpan poin penting soal {seed} ini!"
    elif hook_key == "emotional":
        opener = f"This part about {seed} hits hard." if is_en else f"Bagian soal {seed} ini beneran bikin mikir."
    else:
        opener = f"Watch till the end: {seed}" if is_en else f"Tonton sampai habis: {seed}"

    niche_tags = list(_NICHE_HASHTAGS.get(niche_key, []))
    if not niche_tags and niche_key not in ("", "auto"):
        slug = re.sub(r"[^a-z0-9]", "", niche_key)
        if slug:
            niche_tags.append(f"#{slug}")
    kw_tags = [f"#{k}" for k in _extract_topic_keywords(f"{seed} {transcript[:280]}", limit=3)]

    def _build_tags(plat: str) -> List[str]:
        merged: List[str] = []
        for t in [*niche_tags[:4], *kw_tags[:3], *_PLATFORM_BASE_TAGS[plat]]:
            if t.lower() not in {x.lower() for x in merged}:
                merged.append(t)
        return merged[:8]

    tt_tags = _build_tags("tiktok")
    ig_tags = _build_tags("reels")
    yt_tags = _build_tags("shorts")

    if is_en:
        tt_title = f"{seed[:62]}"
        tt_cap = f"{opener}\n\nWhat do you think? Drop your take in the comments 👇"
        ig_title = f"{seed[:65]}"
        ig_cap = f"{opener}\n\nSave this reel so you don't forget it later & share with a friend who needs this! ({niche_label})"
        yt_title = f"{seed[:68]} #shorts"
        yt_cap = f"{opener}\n\nSubscribe for more {niche_label} highlights every week!"
    else:
        tt_title = f"{seed[:62]}"
        tt_cap = f"{opener}\n\nMenurut kamu gimana? Tulis pendapatmu di komentar 👇"
        ig_title = f"{seed[:65]}"
        ig_cap = f"{opener}\n\nSave biar nggak lupa & bagikan ke teman yang butuh insight {niche_label} ini!"
        yt_title = f"{seed[:68]} #shorts"
        yt_cap = f"{opener}\n\nJangan lupa like & subscribe untuk klip {niche_label} lainnya!"

    return {
        "mode": "offline",
        "niche": niche_label,
        "platforms": {
            "tiktok": {
                "label": "TikTok",
                "title": tt_title,
                "hook": opener,
                "caption": tt_cap,
                "hashtags": tt_tags,
                "full_copy": f"{tt_cap}\n\n{' '.join(tt_tags)}",
            },
            "reels": {
                "label": "Instagram Reels",
                "title": ig_title,
                "hook": opener,
                "caption": ig_cap,
                "hashtags": ig_tags,
                "full_copy": f"{ig_cap}\n\n{' '.join(ig_tags)}",
            },
            "shorts": {
                "label": "YouTube Shorts",
                "title": yt_title,
                "hook": opener,
                "caption": yt_cap,
                "hashtags": yt_tags,
                "full_copy": f"{yt_title}\n\n{yt_cap}\n\n{' '.join(yt_tags)}",
            },
        },
    }


def generate_social_pack(
    *,
    title: str = "",
    transcript: str = "",
    niche: Optional[str] = None,
    hook_style: Optional[str] = None,
    hook_text: Optional[str] = None,
    language: str = "id",
    use_ai: bool = True,
) -> Dict[str, Any]:
    """Generate platform-ready Title, Hook, Caption & Hashtags for TikTok, Reels, and Shorts."""
    clean_niche = str(niche or "auto").strip()
    clean_hook = str(hook_style or "auto").strip()
    clean_ht = str(hook_text or "").strip()
    clean_lang = "en" if str(language or "id").strip().lower().startswith("en") else "id"

    fallback = _offline_social_pack(title, transcript, clean_niche, clean_hook, clean_ht, clean_lang)

    if not use_ai:
        return fallback

    provider = llm_provider()
    has_cloud = (
        (provider == "gemini" and bool(os.getenv("GEMINI_API_KEY", "").strip()))
        or (provider == "openai" and bool(os.getenv("OPENAI_API_KEY", "").strip()))
    )
    if not has_cloud:
        return fallback

    lang_name = "English" if clean_lang == "en" else "Bahasa Indonesia"
    hook_desc = HOOK_STYLE_PROFILES.get(clean_hook.lower(), {}).get("label", clean_hook)
    prompt = (
        f"You are a viral short-form social media strategist. Write in {lang_name}.\n"
        f"Video title: {title[:120]}\n"
        f"Niche: {clean_niche}\n"
        f"Hook style: {hook_desc}\n"
        f"Custom hook hint: {clean_ht[:100]}\n"
        f"Transcript snippet: {transcript[:900]}\n\n"
        "Return ONLY valid JSON with exact keys: tiktok, reels, shorts. "
        "Each platform object MUST have keys: title (string <=70 chars), hook (string <=100 chars), "
        "caption (string 2-3 punchy lines with CTA), hashtags (array of 5-7 strings starting with #)."
    )
    try:
        from .clipper.llm import call_llm
        raw = call_llm(prompt)
        m = re.search(r"\{.*\}", str(raw or ""), re.DOTALL)
        if not m:
            return fallback
        parsed = json.loads(m.group(0))
        platforms: Dict[str, Any] = {}
        labels = {"tiktok": "TikTok", "reels": "Instagram Reels", "shorts": "YouTube Shorts"}
        for key, lbl in labels.items():
            src = parsed.get(key)
            fb = fallback["platforms"][key]
            if not isinstance(src, dict):
                platforms[key] = fb
                continue
            p_title = str(src.get("title") or fb["title"]).strip()[:90]
            p_hook = str(src.get("hook") or fb["hook"]).strip()[:140]
            p_cap = str(src.get("caption") or fb["caption"]).strip()[:420]
            raw_tags = src.get("hashtags") if isinstance(src.get("hashtags"), list) else fb["hashtags"]
            p_tags = [
                (t.strip() if t.strip().startswith("#") else f"#{t.strip()}")
                for t in raw_tags
                if isinstance(t, str) and t.strip()
            ][:8] or fb["hashtags"]
            full_copy = f"{p_title}\n\n{p_cap}\n\n{' '.join(p_tags)}" if key == "shorts" else f"{p_cap}\n\n{' '.join(p_tags)}"
            platforms[key] = {
                "label": lbl,
                "title": p_title,
                "hook": p_hook,
                "caption": p_cap,
                "hashtags": p_tags,
                "full_copy": full_copy,
            }
        return {
            "mode": f"ai_{provider}",
            "niche": fallback["niche"],
            "platforms": platforms,
        }
    except Exception:
        return fallback
