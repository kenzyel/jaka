# JAKA — Local-First Video Studio & AI Clipper

**JAKA** is a local-first web, Windows Desktop, Mobile PWA, and Terminal CLI application for importing locally downloaded videos, downloading media from YouTube/Instagram/TikTok, editing videos in Full Video Studio, and turning long videos into AI short clips.

JAKA is an independent derivative of [Luna](https://github.com/miqdadbadjuber/luna) under AGPL-3.0-or-later, featuring a redesigned **Midnight Slate & Electric Amber/Teal** studio interface, **Mobile-Responsive UI + PWA**, **Local Video Import**, **Niche & Hook Selection**, **Auto Subtitles + Full Video Studio Subtitles**, **Safe-Zone Guide**, **Brand Kit**, **AI Social Caption Pack**, **QR LAN Companion**, **Batch Queue**, **Windows Desktop Launcher**, and **Terminal CLI**.

---

## 3 Ways to Run JAKA

### 1. Windows Desktop App (No Terminal / No Browser Tabs)
- Double-click **`JAKA-Desktop.vbs`** to open JAKA in its own standalone Windows app window.
- Or install a **Desktop & Start Menu shortcut** (with custom `jaka.ico` icon):
  ```powershell
  .\jaka.bat shortcut
  ```

### 2. Terminal / CLI (Full PowerShell & CMD Access)
```powershell
.\jaka.bat start                 # Start JAKA server in terminal
.\jaka.bat lan                   # Start in Wi-Fi LAN Mode + print scannable QR in terminal
.\jaka.bat app                   # Open standalone Windows Desktop App window
.\jaka.bat dev                   # Development mode with auto-reload
.\jaka.bat status                # Show server status, Local URL & Phone LAN URL
.\jaka.bat import video.mp4      # Import a local video into Workspace directly from terminal
.\jaka.bat download <url> --clip --niche business --hook curiosity --sub amber_karaoke
```
You can also still use `.\start.bat` or `.\.venv\Scripts\python.exe -m jaka`.

### 3. Mobile App (Android & iOS PWA via Wi-Fi LAN)
1. Start JAKA with `.\jaka.bat lan` (or enable **Settings → Mobile & QR → Enable LAN Mode** and restart).
2. Scan the **QR Code** from your phone camera on the same Wi-Fi.
3. Tap **Install App** (Android Chrome/Edge) or **Share → Add to Home Screen** (iPhone Safari) to install JAKA as a full-screen mobile app!

---

## Key Features
- **Local Video Import:** Drag & drop, Choose File (up to 4 GB streaming), Browse PC native dialog, or CLI `.\jaka.bat import` into `06-Local-Videos` + `.srt` sidecar support.
- **Niche, Hook & Auto Burn-in Subtitles:** 9 Niche presets + Custom Niche, 6 Hook styles + Custom 3.5s Hook Banner, and 6 Subtitle presets.
- **Full Video Studio + Auto Subtitle + Safe-Zone Guide:** Multi-block NLE timeline, Auto Cut Silence, 2D Speed Curve, Color Looks, Smart Audio, **Subtitle tab + 1-click Auto-Generate Subtitle**, and **TikTok / Reels / Shorts Safe-Zone overlay**.
- **Brand Kit:** Persistent channel logo + `@handle` watermark (position, opacity, scale, accent color) + default subtitle style with live preview and automatic FFmpeg burn-in.
- **AI Social Caption & Hashtag Pack:** Ready-to-post TikTok, Instagram Reels, and YouTube Shorts Titles, Hooks, Captions, and Hashtags (works with AI cloud or Zero-API offline).
- **Batch Queue:** Queue up to 25 YouTube/Instagram/TikTok links and/or local videos sequentially with live progress tracking.

---

## License & Attribution
JAKA is licensed under [AGPL-3.0-or-later](LICENSE). Derived from Luna (Copyright (C) 2026 Miqdad Badjuber); see [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
