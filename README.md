<p align="center">
  <img src="jaka/assets/logo-app.png" alt="JAKA Logo" width="112" height="112" />
</p>

<div align="center">

# JAKA

### Local-First Video Studio, Downloader, Local Importer & AI Short Clipper

Built for **Windows Desktop**, **Mobile (PWA + Wi-Fi LAN)**, and **Terminal CLI** — run 100% locally with zero mandatory API keys.

---

[Features](#features) · [Quick Start](#quick-start) · [3 Ways to Run](#3-ways-to-run-jaka) · [Terminal CLI](#terminal-cli-reference) · [Studio & Branding](#studio-safe-zone--brand-kit) · [API Reference](#api-reference) · [Docker](#docker) · [Configuration](#configuration) · [FAQ](#faq)

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)](.python-version)
[![FastAPI](https://img.shields.io/badge/FastAPI-Local--First-009688?style=flat-square&logo=fastapi&logoColor=white)](requirements.txt)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-Auto--Setup-007808?style=flat-square&logo=ffmpeg&logoColor=white)](#requirements)
[![PWA](https://img.shields.io/badge/PWA-Windows%20%7C%20Android%20%7C%20iOS-F59E0B?style=flat-square)](#2-mobile--windows-pwa-installable-app)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL--3.0--or--later-14B8A6?style=flat-square)](LICENSE)

</div>

---

## Overview

**JAKA** is a local-first media production suite designed for short-form and long-form video creators. It combines a multi-platform video/audio downloader (**YouTube, Instagram Reels, TikTok**), a first-class **Local Video Importer**, a **Niche & Hook-aware AI Short Clipper**, a non-destructive **Full Video & AI Clipper Studio**, a **Brand Kit watermark engine**, an **AI Social Caption Pack generator**, and a **Batch Queue** — wrapped in a distinct **Midnight Slate + Electric Amber & Studio Teal** interface that adapts cleanly to desktop and mobile screens.

Downloads, local video imports, manual trimming, studio editing, subtitle editing, and even AI highlight scoring work **completely offline with zero API keys**. When you want cloud-grade LLM ranking, speech-to-text, or AI social captions, JAKA connects seamlessly to **Gemini**, any **OpenAI-compatible endpoint**, **Groq Whisper**, **ElevenLabs Scribe**, or **local Faster-Whisper**.

> **Attribution:** JAKA is an independent derivative of [Luna](https://github.com/miqdadbadjuber/luna) under [AGPL-3.0-or-later](LICENSE), featuring a redesigned UI/UX, local video workflow, Niche & Hook guidance, Full Video Studio subtitles + auto-transcribe, Safe-Zone guides, Brand Kit, Social Caption Pack, Batch Queue, PWA + QR LAN companion, Windows Desktop app launcher, and Terminal CLI. See [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## Features

| Module | API Keys Needed | Capabilities |
| --- | --- | --- |
| **Local Video Import** | None | Import already-downloaded videos (`MP4`, `MOV`, `MKV`, `WebM`, `AVI`, `M4V`) via drag-and-drop, browser streaming upload (up to 4 GB), native OS file picker (**Browse PC**), or CLI (`.\jaka.bat import`). Auto-extracts FFprobe metadata, cover thumbnails, and adjacent `.srt` subtitles into `06-Local-Videos`. |
| **Multi-Platform Downloader** | None | Download Full HD/HD MP4 videos or 320 kbps MP3 audio with cover art from **YouTube**, **Instagram Reels**, and **TikTok** (watermark-free). |
| **AI Short Clips (Online & Local)** | Optional (Zero-API offline default) | Turn YouTube links **or local downloaded videos** into `9:16`, `1:1`, `3:4`, or `16:9` clips (`3–15` clips, Auto or Custom duration) with **Center Crop**, **Face Track**, **Dual Split**, **Gaming Split**, and **Screencast Blur**. |
| **Niche & Hook Engine** | Optional | Target **9 creator niches** (*Podcast, Education, Business, Gaming, Tech & AI, Comedy, Motivation, Islamic/Dakwah, News*) or any **Custom Niche**, plus **6 Hook styles** (*Curiosity, Bold Claim, Storytelling, Listicle, Emotional, High-Tension*) and an optional **3.5s Custom Hook Headline Banner** burned at the top of each clip. |
| **Styled Burn-in Subtitles** | None | Burn styled subtitles automatically during clipping or in Studio using **6 presets** (*Amber Karaoke, Selene Bold, Crisp Clean, Pill Box, Condensed Impact, Word Focus Teal*) with custom size, position, translation, **+ Add Cue**, **Delete Cue**, and **Import `.srt`**. |
| **Full Video Studio + Auto Subtitle** | None (Optional STT for Auto-Transcribe) | Non-destructive NLE for imported local videos and downloaded videos: multi-block timeline cuts, **Auto Cut Silence**, **2D Speed Curve**, aspect ratio reframing, color looks & adjustments, Smart Audio (Normalize, Denoise, Auto-Duck), multi-layer background music, **Subtitle tab + 1-Click Auto-Generate Subtitle**, and hardware-accelerated export. |
| **Safe-Zone Overlay Guide** | None | Live preview danger-zone overlay in Studio for **TikTok**, **Instagram Reels**, and **YouTube Shorts** so subtitles, hook banners, and watermarks never collide with platform UI buttons (preview-only, never burned into exports). |
| **Brand Kit** | None | Save your channel logo (`PNG/JPG/WebP`), `@handle` text, corner position, opacity, scale, accent border, and default subtitle preset — with live 9:16 preview in Settings, per-export toggle in Studio, and automatic FFmpeg watermark burn-in. |
| **AI Social Caption Pack** | Optional (Offline fallback built-in) | One-click generator for platform-ready **Titles, Hooks, Captions, and Niche Hashtags** tailored for **TikTok**, **Instagram Reels**, and **YouTube Shorts** right from Workspace or Studio. |
| **Batch Queue** | None | Queue up to **25 mixed URLs and/or local video files** at once for sequential Download/Import, AI Short Clips, or 320 kbps MP3 extraction with live overall + per-item progress and cancel support. |
| **Manual Video Trimmer** | None | Cut exact timestamp ranges (`1–20` segments) from YouTube URLs or local videos with optional aspect ratio conversion. |
| **Workspace & Storage Manager** | None | Browse projects by platform (`All`, `Local`, `YouTube`, `Instagram`, `TikTok`), filter by type, instant search, bulk select/delete, rename, interactive storage breakdown donut, and 1-click **Send to AI Clipper**. |
| **Mobile UI, PWA & QR Companion** | None | Responsive mobile bottom navigation bar, mobile-adapted Studio panel switcher, installable **PWA** (`manifest.webmanifest` + `sw.js`), and scannable **Wi-Fi LAN QR Code** in Settings & Terminal. |
| **Windows Desktop App & CLI** | None | Launch silently as a standalone Windows Desktop window (`JAKA-Desktop.vbs` + Desktop/Start Menu shortcut) **or** control everything directly from PowerShell/CMD (`jaka.bat`). |
| **AI Agents (MCP Server)** | None | Built-in Model Context Protocol server (`jaka/mcp_server.py`) so AI coding agents can trigger and monitor JAKA clip jobs. See [MCP.md](MCP.md). |

---

## Requirements

- **Python 3.12+** (tested up to Python 3.14)
- **FFmpeg & FFprobe** (installed automatically inside `.venv` via `static-ffmpeg` — no manual system setup required)
- **Deno** (bundled via `requirements.txt` so `yt-dlp` solves YouTube JS challenges reliably)
- *(Optional)* **CUDA / Intel QSV / NVENC / AMF** GPU for faster hardware-accelerated video encoding
- *(Optional)* **Local Faster-Whisper** (`requirements-whisper.txt`) for offline speech-to-text transcription

---

## Quick Start

### Windows (PowerShell)

```powershell
# 1. Clone the repository
git clone https://github.com/kenzyel/jaka.git
cd jaka

# 2. Create a virtual environment and install dependencies
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. Create your local environment config
Copy-Item .env.example .env

# 4. Launch JAKA
.\jaka.bat start
```

Open **[http://localhost:8000](http://localhost:8000)** in your browser.

### macOS & Linux

```bash
git clone https://github.com/kenzyel/jaka.git
cd jaka
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -m jaka.cli start
```

### Optional Extras

```powershell
# Offline speech-to-text with Faster-Whisper
.\.venv\Scripts\python.exe -m pip install -r requirements-whisper.txt

# MCP server support for AI agents
.\.venv\Scripts\python.exe -m pip install -r requirements-mcp.txt

# Development & test suite dependencies
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

---

## 3 Ways to Run JAKA

### 1. Windows Desktop App (Standalone Window)
Run JAKA like a native desktop application with **no browser address bar, no tabs, and no black terminal window**:
- Double-click **`JAKA-Desktop.vbs`** in the repository root, **or**
- Install Desktop & Start Menu shortcuts (complete with JAKA's custom `.ico` icon):
  ```powershell
  .\jaka.bat shortcut
  ```

### 2. Mobile & Windows PWA (Installable App)
1. Start JAKA with Wi-Fi LAN enabled:
   ```powershell
   .\jaka.bat lan
   ```
   *(Or enable **Settings → Mobile & QR → Enable LAN Mode** and restart JAKA.)*
2. Scan the **QR Code** printed in your terminal (or shown in **Settings → Mobile & QR**) using your smartphone camera on the same Wi-Fi network.
3. Install JAKA onto your home screen:
   - **Android (Chrome/Edge):** Tap **Install App** in Settings or the browser install banner.
   - **iOS (Safari):** Tap **Share (`↑`) → Add to Home Screen**.
   - **Windows (Chrome/Edge):** Click **Install App** in Settings or the address-bar install icon.

### 3. Terminal CLI
Keep full command-line speed whenever you prefer the terminal — see the [Terminal CLI Reference](#terminal-cli-reference) below, or continue using `.\start.bat` / `python -m jaka`.

---

## Terminal CLI Reference

Run commands using `.\jaka.bat <command>` (Windows) or `.venv/bin/python -m jaka.cli <command>` (macOS/Linux):

| Command | Description | Example |
| --- | --- | --- |
| `start` | Start the supervised JAKA server in terminal | `.\jaka.bat start --port 8000` |
| `lan` | Start on `0.0.0.0` (Wi-Fi LAN) and print an ASCII QR Code in terminal | `.\jaka.bat lan` |
| `app` | Launch JAKA in a standalone Windows Desktop App window | `.\jaka.bat app --lan` |
| `dev` | Start FastAPI/Uvicorn with auto-reload on save | `.\jaka.bat dev` |
| `status` | Check if JAKA is running and show Local + Phone LAN URLs | `.\jaka.bat status` |
| `import` | Import a local video directly into Workspace (`06-Local-Videos`) | `.\jaka.bat import "D:\raw\podcast.mp4" --workspace "Ep 12"` |
| `download` | Download a URL or run AI Short Clips / MP3 extraction with live progress | `.\jaka.bat download "https://youtu.be/..." --clip --niche business --hook curiosity --sub amber_karaoke` |
| `shortcut` | Create Windows Desktop & Start Menu shortcuts for JAKA Desktop App | `.\jaka.bat shortcut` |

---

## Studio, Safe-Zone & Brand Kit

### Full Video Studio & AI Clipper Studio
- Open any imported **Local Video**, downloaded video, or **AI Short Clips** project in `/studio/{project_id}`.
- **Full Video Studio** includes **Basic** (aspect ratio reframing, volume, Smart Audio), **Subtitle** (1-Click **Auto-Generate Subtitle**, 6 styles, size/position, translate, **+ Add Cue**, **Import `.srt`**, **Delete Cue**), **Speed** (2D Speed Curve), and **Adjust** (color looks & grading).
- **Safe-Zone Overlay Guide:** Click **Safe Zone** at the top-left of the video stage to cycle between **Off → TikTok → Reels → Shorts** danger-zone overlays while positioning text.

### Brand Kit
Configure once under **Settings → Brand Kit**:
- Upload your channel logo (`PNG`, `JPG`, or `WebP`), set your `@handle`, choose a corner (`Top Left`, `Top Right`, `Bottom Left`, `Bottom Right`), tune **Opacity**, **Scale**, and **Border Accent**, and choose your **Default Subtitle Style**.
- Preview live on the 9:16 mini canvas in Settings and toggle **Brand: On/Off** per export inside Studio.

---

## Configuration

Copy `.env.example` to `.env` (or edit directly in **Settings** inside the web app):

| Variable | Default | Purpose |
| --- | --- | --- |
| `JAKA_HOST` | `127.0.0.1` | Bind address (`0.0.0.0` for Wi-Fi LAN mobile access) |
| `JAKA_PORT` | `8000` | Server port (auto-picks next free port if omitted and busy) |
| `JAKA_LAN_MODE` | `0` | Set to `1` to allow your PC's LAN IP in host checks & bind `0.0.0.0` |
| `JAKA_ALLOWED_HOSTS` | *(empty)* | Extra comma-separated hostnames (e.g. reverse proxy domains) |
| `MEDIA_STORAGE_DIR` | `D:\JAKA-Media` (Win) / `output/` | Root folder for Workspace media (`01-AI-Clips` .. `06-Local-Videos`) |
| `LLM_PROVIDER` | *(auto/local)* | `local` (Zero-API), `gemini`, or `openai` (any OpenAI-compatible base URL) |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | *(empty)* | Google Gemini API key & model for AI ranking / transcription |
| `OPENAI_API_KEY` / `OPENAI_BASE_URL` / `OPENAI_MODEL` | *(empty)* | OpenAI-compatible API endpoint & model |
| `LOCAL_TRANSCRIBE_PROVIDER` | `auto` | `auto`, `youtube`, `groq`, `elevenlabs`, `gemini`, or `whisper` |
| `GROQ_API_KEY` / `ELEVENLABS_API_KEY` | *(empty)* | Cloud speech-to-text keys for fast audio transcription |
| `CLIP_OUTPUT_LANGUAGE` | `id` | Default output language (`id` or `en`) for AI clips & captions |
| `JAKA_JOB_RETENTION_DAYS` | `30` | Retention for temporary `output/<job_id>` folders (Workspace stays untouched) |

---

## API Reference

| Category | Method & Endpoint | Description |
| --- | --- | --- |
| **Core Processing** | `POST /api/info` · `POST /api/process` · `GET /api/status/{job_id}` · `POST /api/cancel/{job_id}` | Probe URL metadata, launch Download / AI Clip / Trimmer / MP3 jobs, poll live progress, or cancel |
| **Local Video** | `POST /api/local/upload` · `POST /api/local/import-path` · `POST /api/local/browse-video` · `POST /api/local/probe` · `POST /api/local/upload-subtitle` | Stream browser uploads (up to 4 GB), import local disk paths, open native file picker, probe FFprobe info, attach `.srt` |
| **Batch Queue** | `POST /api/batch/start` · `GET /api/batch/status/{batch_id}` · `GET /api/batch/list` · `POST /api/batch/cancel/{batch_id}` | Run up to 25 mixed URLs and/or local videos sequentially with live per-item progress |
| **Studio** | `GET /api/studio/{project_id}` · `POST /api/studio/{project_id}/auto-transcribe/{clip_id}` · `POST /api/studio/{project_id}/import-srt` · `POST /api/studio/{project_id}/export/{clip_id}` | Load/save NLE drafts, 1-click Auto Subtitle, import `.srt`, export MP4 with subtitles & Brand Kit |
| **Brand Kit** | `GET /api/brand-kit` · `POST /api/brand-kit` · `POST /api/brand-kit/logo` · `DELETE /api/brand-kit/logo` | Read/save Brand Kit settings and upload/delete channel logo PNG |
| **Social Pack** | `POST /api/social-pack/generate` | Generate TikTok, Instagram Reels, and YouTube Shorts Title, Hook, Caption & Hashtags |
| **Mobile & PWA** | `GET /api/system/mobile-access` · `POST /api/system/lan-mode` · `GET /manifest.webmanifest` · `GET /sw.js` | LAN IP + scannable QR SVG, `.env` LAN toggle, PWA manifest & service worker |
| **Workspace** | `GET /api/vault/projects` · `PATCH /api/vault/project/{id}/rename` · `DELETE /api/vault/project/{id}` | Manage organized local Workspace projects and storage statistics |

---

## Docker

```bash
cp .env.example .env
touch cookies.txt
mkdir -p output media-vault

# Production
docker compose up -d --build

# Development (hot reload)
docker compose -f compose.yaml -f compose.dev.yaml up --build
```

---

## Project Structure

```text
jaka/
├── jaka/
│   ├── app.py                # FastAPI server, API routes, job & batch queue manager
│   ├── brand_kit.py          # Persistent Brand Kit config & RGBA watermark renderer
│   ├── cli.py                # Terminal CLI (start, lan, app, dev, status, import, download, shortcut)
│   ├── desktop.py            # Standalone Windows Desktop App launcher (Edge/Chrome App Mode)
│   ├── lan_companion.py      # LAN IPv4 detector & pure-Python ISO QR Code SVG generator
│   ├── social_pack.py        # AI & Zero-API TikTok / Reels / Shorts caption & hashtag generator
│   ├── studio_service.py     # Non-destructive Full Video & AI Clipper Studio engine
│   ├── storage_manager.py    # 01-AI-Clips .. 06-Local-Videos folder & migration manager
│   ├── vault_service.py      # Workspace project metadata & storage breakdown stats
│   ├── updater.py            # In-app GitHub release checker & safe updater
│   ├── mcp_server.py         # Model Context Protocol server for AI agents
│   ├── clipper/              # Highlight scoring, Niche/Hook prompts, transcription, face tracking, subtitles
│   ├── templates/            # index.html & studio.html
│   └── assets/               # JAKA logos/icons, fonts, jaka.css, jaka-theme.css, app.js, jaka-local.js, studio.js, PWA files
├── tests/                    # Comprehensive unittest suite (incl. test_local_video_jaka.py)
├── jaka.bat                  # Windows Terminal CLI launcher
├── JAKA-Desktop.vbs          # Silent Windows Desktop App double-click launcher
├── install-desktop-shortcut.ps1  # Creates Desktop & Start Menu shortcuts with jaka.ico
├── start.bat / start.sh      # Standard local server launch scripts
└── requirements.txt          # Pinned runtime dependencies
```

---

## Development & Testing

```powershell
# Install dev/test dependencies
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# Run JAKA local video, subtitle, niche/hook, brand kit, social pack, QR, batch & PWA tests
.\.venv\Scripts\python.exe -m unittest tests.test_local_video_jaka -v

# Run full test discovery
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

---

## Security & Privacy

- JAKA runs locally on `127.0.0.1` by default with `TrustedHostMiddleware` and cross-origin CSRF protection on all mutating routes.
- **LAN Mode** (`JAKA_LAN_MODE=1` / `0.0.0.0`) is strictly opt-in for your private home/office Wi-Fi. Never expose JAKA directly to the public internet without an authenticating reverse proxy.
- `.gitignore` excludes `.env`, `.venv/`, `cookies.txt`, `output/`, `media-vault/`, `brand_kit.json`, `brand_assets/`, and `.desktop-profile/` so credentials and local media are never committed accidentally.

---

## FAQ

**Do I need API keys to use JAKA?**
No. Video/MP3 downloads, Local Video imports, Manual Trimmer, Full Video Studio, Brand Kit, Safe-Zone Guide, Batch Queue, Social Caption Pack, and offline AI Short Clips all work with zero API keys.

**Can I run AI Short Clips on a local video without a YouTube link?**
Yes! Switch to the **Local Video** tab (or click **AI Clip** inside any Workspace project), choose **AI Short Clips**, optionally pick your **Niche**, **Hook**, and **Subtitle Style**, or attach an `.srt` file.

**Where are my imported local videos and clips stored?**
Inside `MEDIA_STORAGE_DIR` (defaults to `D:\JAKA-Media` on Windows, or `output/` if unavailable), neatly grouped into `01-AI-Clips`, `02-YouTube-Full`, `03-Instagram-Reels`, `04-TikTok-Clean`, `05-Audio-MP3`, and `06-Local-Videos`.

**Can I use JAKA on my phone?**
Yes! Run `.\jaka.bat lan` (or enable **LAN Mode** in **Settings → Mobile & QR**), scan the QR code from your phone on the same Wi-Fi, and install it as a full-screen PWA.

---

## License & Attribution

JAKA is free software licensed under **[AGPL-3.0-or-later](LICENSE)**.

- Derived from **Luna** (Copyright © 2026 Miqdad Badjuber).
- The clip pipeline in `jaka/clipper/` preserves its upstream MIT License at [`jaka/clipper/LICENSE`](jaka/clipper/LICENSE).
- See [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for full license and attribution notices.
