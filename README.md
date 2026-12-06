<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="jaka/assets/jaka-banner-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="jaka/assets/jaka-banner-light.png">
    <img src="jaka/assets/jaka-banner-dark.png" alt="JAKA" width="380">
  </picture>

  <br>

  **Local-First Video Studio, Multi-Platform Downloader & AI Short Clipper**

  ---

  [Quick Install](#quick-install) · [Workflows](#core-workflows) · [Desktop & Mobile](#launch-options) · [Terminal CLI](#terminal-cli) · [Reference](#reference-details) · [Docker](#launch-options)

  ![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
  ![FastAPI Local](https://img.shields.io/badge/FastAPI-local-14B8A6?logo=fastapi&logoColor=white)
  ![FFmpeg Auto-Setup](https://img.shields.io/badge/FFmpeg-auto--setup-F59E0B?logo=ffmpeg&logoColor=white)
  ![Platforms](https://img.shields.io/badge/Run-Windows%20%C2%B7%20Mobile%20PWA%20%C2%B7%20CLI-0F172A)
  ![License AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-EAB308)
</div>

<br>

<div align="center">
  <img src="jaka/assets/screenshots/jaka-home.png" alt="JAKA Studio Command Deck" width="900">
</div>

<br>

> Import your own downloaded videos or grab media from YouTube, Instagram Reels, and TikTok. Edit on a non-destructive timeline, auto-generate styled subtitles, dial in your Niche & Hook, stamp your Brand Kit watermark, preview TikTok/Reels/Shorts Safe-Zones, and export — all locally on your machine.

---

## Quick Install

### Windows (PowerShell)

Open **PowerShell** and run:

```powershell
irm https://raw.githubusercontent.com/kenzyel/jaka/main/install.ps1 | iex
```

Automatically downloads JAKA into `%USERPROFILE%\JAKA`, sets up `uv`, Python 3.12, dependencies, FFmpeg, `.env`, and creates Desktop & Start Menu shortcuts. Re-run the same command anytime to update without touching `.env` or your saved Workspace media.

### macOS & Linux

```bash
curl -fsSL https://raw.githubusercontent.com/kenzyel/jaka/main/install.sh | sh
```

<details>
<summary><strong>Manual Clone Setup (Windows PowerShell)</strong></summary>

```powershell
git clone https://github.com/kenzyel/jaka.git
cd jaka

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\jaka.bat start
```

</details>

---

## What Makes JAKA Different

```mermaid
flowchart LR
    A["Input Sources\nLocal Videos · YouTube · Reels · TikTok · Batch Queue"] --> B["JAKA Engine\nNiche & Hook AI · Subtitles · Face Track · Brand Kit"]
    B --> C["Full Video & Clip Studio\nTimeline · Speed Curve · Auto Subtitle · Safe-Zone"]
    C --> D["Ready to Publish\nMP4 / MP3 · Social Caption Pack · Mobile Download"]
```

- **Local Video First:** Bring any video already on your disk (`MP4`, `MOV`, `MKV`, `WebM`, `AVI`, `M4V`) via drag-and-drop, streaming upload (up to 4 GB), native file browser, or CLI — then edit it in Studio, trim exact ranges, extract 320 kbps MP3, or slice it into vertical AI shorts.
- **Retention Controls Built In:** Pick your **Niche** (9 presets or custom), choose a **Hook Strategy** + optional **3.5s Opening Hook Banner**, apply **6 Burn-in Subtitle Styles**, and check **TikTok / Reels / Shorts Safe-Zones** live before exporting.
- **Consistent Branding & Copy:** Configure your **Brand Kit** once (logo, `@handle`, corner position, opacity, scale, default subtitle style) and generate platform-ready **Titles, Captions & Hashtags** in one click.
- **Run Anywhere You Work:** Launch as a **Windows Desktop App** (standalone window, no browser clutter), install as a **Mobile PWA** via Wi-Fi QR Code, or drive everything directly from the **Terminal CLI**.
- **Zero Mandatory Cloud Fees:** Downloads, local video editing, subtitles, trimming, Brand Kit, Batch Queue, Social Caption Pack, and offline highlight scoring all run locally without API keys. Connect Gemini, OpenAI-compatible models, Groq Whisper, ElevenLabs Scribe, or local Faster-Whisper whenever you want.

---

## Core Workflows

### 1. Turn Local Videos or Links into Viral Shorts
1. Open the **Local Video** tab (drop a file or click **Browse PC**) or paste a **YouTube** link in **AI Clipper**.
2. Choose **Aspect Ratio** (`9:16`, `1:1`, `3:4`, `16:9`), **Clip Count** (`3–15`), **Framing** (`Center Crop`, `Face Track`, `Dual Split`, `Gaming Split`), **Subtitle Style**, **Niche**, and **Hook**.
3. Attach an optional `.srt` file if you already have subtitles, then click **Generate Clips**.

### 2. Edit Anything in Full Video Studio
Open any local video or downloaded video in **Studio** (`/studio/<project_id>`):
- **Basic:** Aspect ratio reframing, volume, Smart Audio (Normalize, Denoise, Auto-Duck), multi-layer background music.
- **Subtitle:** **1-Click Auto-Generate Subtitle**, 6 visual presets, custom size & position, translation, **+ Add Cue**, **Import `.srt`**, and **Delete Cue**.
- **Speed & Adjust:** Multi-block timeline cuts, Auto Cut Silence, 2D Speed Curve, color looks, and exposure/contrast tuning.
- **Stage Assist:** Toggle **Safe Zone** (`TikTok` / `Reels` / `Shorts`) and **Brand Kit** watermark right on the preview canvas, or click **Caption Pack** in the top bar for ready-to-post copy.

### 3. Batch Queue Multiple Videos at Once
Switch to **Batch Queue** to paste up to **25 URLs** (1 per line) and/or attach multiple local video files. Pick **Download / Import**, **AI Short Clips**, or **Extract MP3**, and monitor live per-item progress with one-click links straight to each finished Workspace.

### 4. Use JAKA on Your Phone (Wi-Fi Companion & PWA)
1. Run `.\jaka.bat lan` (or enable **Settings → Mobile & QR → Enable LAN Mode** and restart).
2. Scan the **QR Code** from your smartphone camera on the same Wi-Fi network.
3. Tap **Install App** (Android Chrome/Edge) or **Share → Add to Home Screen** (iOS Safari) to run JAKA full-screen and download finished clips directly to your phone gallery.

---

## Launch Options

| Mode | How to Launch | Best For |
| --- | --- | --- |
| **Windows Desktop App** | Double-click `JAKA-Desktop.vbs` or run `.\jaka.bat shortcut` | Standalone app window with Desktop & Start Menu icon, no terminal window |
| **Terminal Server** | `.\jaka.bat start` (or `.\start.bat`) | Local server at `http://localhost:8000` with live terminal logs |
| **Mobile Wi-Fi LAN** | `.\jaka.bat lan` | Binds `0.0.0.0` and prints a scannable QR code directly in your terminal |
| **Development** | `.\jaka.bat dev` | Auto-reload on code changes |
| **Docker** | `docker compose up -d --build` | Containerized deployment |

---

## Terminal CLI

Every major workflow is also available directly from PowerShell or CMD via `.\jaka.bat`:

```powershell
# Server & Desktop
.\jaka.bat start                        # Start local server (port 8000)
.\jaka.bat lan                          # Start LAN mode + ASCII QR code for phone
.\jaka.bat app                          # Open standalone Windows Desktop window
.\jaka.bat status                       # Check running status, Local URL & Phone LAN URL
.\jaka.bat shortcut                     # Install Windows Desktop & Start Menu shortcuts

# Media Operations
.\jaka.bat import "D:\Videos\demo.mp4" --workspace "Demo Edit"
.\jaka.bat download "https://youtu.be/..." --mp3
.\jaka.bat download "https://youtu.be/..." --clip --niche tech --hook curiosity --sub amber_karaoke
```

---

## Reference Details

<details>
<summary><strong>Environment Variables (.env)</strong></summary>

| Key | Default | Description |
| --- | --- | --- |
| `JAKA_HOST` | `127.0.0.1` | Bind host (`0.0.0.0` for LAN access) |
| `JAKA_PORT` | `8000` | HTTP port |
| `JAKA_LAN_MODE` | `0` | Set `1` to allow your LAN IP & bind `0.0.0.0` |
| `JAKA_ALLOWED_HOSTS` | *(empty)* | Additional allowed `Host` headers (comma-separated) |
| `MEDIA_STORAGE_DIR` | `D:\JAKA-Media` / `output/` | Root folder for Workspace libraries (`01-AI-Clips` – `06-Local-Videos`) |
| `LLM_PROVIDER` | *(auto)* | `local`, `gemini`, or `openai` (any OpenAI-compatible URL) |
| `GEMINI_API_KEY` / `OPENAI_API_KEY` | *(empty)* | Optional cloud LLM keys |
| `LOCAL_TRANSCRIBE_PROVIDER` | `auto` | `auto`, `youtube`, `groq`, `elevenlabs`, `gemini`, or `whisper` |
| `GROQ_API_KEY` / `ELEVENLABS_API_KEY` | *(empty)* | Optional cloud speech-to-text keys |
| `CLIP_OUTPUT_LANGUAGE` | `id` | Default language (`id` or `en`) for AI clips and captions |

</details>

<details>
<summary><strong>Key REST API Endpoints</strong></summary>

- **Jobs:** `POST /api/info`, `POST /api/process`, `GET /api/status/{job_id}`, `POST /api/cancel/{job_id}`
- **Local Videos:** `POST /api/local/upload`, `POST /api/local/import-path`, `POST /api/local/browse-video`, `POST /api/local/probe`, `POST /api/local/upload-subtitle`
- **Batch Queue:** `POST /api/batch/start`, `GET /api/batch/status/{batch_id}`, `GET /api/batch/list`, `POST /api/batch/cancel/{batch_id}`
- **Studio:** `GET /api/studio/{project_id}`, `POST /api/studio/{project_id}/auto-transcribe/{clip_id}`, `POST /api/studio/{project_id}/import-srt`, `POST /api/studio/{project_id}/export/{clip_id}`
- **Brand Kit & Social:** `GET/POST /api/brand-kit`, `POST/DELETE /api/brand-kit/logo`, `POST /api/social-pack/generate`
- **Mobile & PWA:** `GET /api/system/mobile-access`, `POST /api/system/lan-mode`, `GET /manifest.webmanifest`, `GET /sw.js`
- **Workspace:** `GET /api/vault/projects`, `PATCH /api/vault/project/{id}/rename`, `DELETE /api/vault/project/{id}`

</details>

<details>
<summary><strong>Optional Installs & Testing</strong></summary>

```powershell
# Offline Whisper transcription
.\.venv\Scripts\python.exe -m pip install -r requirements-whisper.txt

# MCP agent server (see MCP.md)
.\.venv\Scripts\python.exe -m pip install -r requirements-mcp.txt

# Automated tests
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m unittest tests.test_local_video_jaka -v
```

</details>

<details>
<summary><strong>Repository Layout</strong></summary>

```text
jaka/
├── jaka/
│   ├── app.py               # FastAPI web server, local import & batch queue routes
│   ├── brand_kit.py         # Brand Kit storage & Pillow RGBA watermark engine
│   ├── cli.py               # Terminal CLI & ASCII QR renderer
│   ├── desktop.py           # Windows standalone desktop app launcher
│   ├── lan_companion.py     # LAN IPv4 detection & pure-Python QR SVG generator
│   ├── social_pack.py       # TikTok / Reels / Shorts caption & hashtag generator
│   ├── studio_service.py    # Non-destructive NLE timeline, subtitles & export engine
│   ├── storage_manager.py   # Category folders (01-AI-Clips .. 06-Local-Videos)
│   ├── vault_service.py     # Workspace index & storage breakdown stats
│   ├── clipper/             # Highlight scoring, Niche/Hook prompts, subtitles & reframing
│   ├── templates/           # index.html & studio.html
│   └── assets/              # JAKA branding, CSS themes, JS controllers & PWA shell
├── tests/                   # Unit & E2E test suite
├── install.ps1              # One-command Windows PowerShell installer
├── install.sh               # One-command macOS / Linux installer
├── jaka.bat                 # Terminal CLI entrypoint
├── JAKA-Desktop.vbs         # Silent Windows Desktop App launcher
└── install-desktop-shortcut.ps1
```

</details>

---

## License

Licensed under **[AGPL-3.0-or-later](LICENSE)**. See [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for copyright and third-party license details.
