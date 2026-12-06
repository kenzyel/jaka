# SPDX-License-Identifier: AGPL-3.0-or-later
"""JAKA Terminal CLI — full terminal access for starting, LAN QR, desktop window, local import & jobs."""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Optional

from . import lan_companion, start as start_mod


def _render_ascii_qr(url: str) -> str:
    """Render a compact terminal-scannable UTF-8 half-block QR code for phone cameras."""
    mat = lan_companion._encode_qr_matrix(url)
    n = len(mat)
    quiet = 2
    padded = [
        [False] * (n + quiet * 2)
        for _ in range(quiet)
    ] + [
        ([False] * quiet) + row + ([False] * quiet)
        for row in mat
    ] + [
        [False] * (n + quiet * 2)
        for _ in range(quiet)
    ]
    lines = []
    h = len(padded)
    for r in range(0, h, 2):
        top = padded[r]
        bot = padded[r + 1] if r + 1 < h else [False] * len(top)
        row_chars = []
        for t, b in zip(top, bot):
            # Dark modules on light terminal background -> invert for typical dark Windows terminal
            if t and b:
                row_chars.append(" ")
            elif t and not b:
                row_chars.append("▄")
            elif not t and b:
                row_chars.append("▀")
            else:
                row_chars.append("█")
        lines.append("".join(row_chars))
    return "\n".join(lines)


def _api_json(base_url: str, path: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    url = f"{base_url.rstrip('/')}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _cmd_start(args: argparse.Namespace) -> int:
    if args.port:
        os.environ["JAKA_PORT"] = str(args.port)
    if args.lan:
        os.environ["JAKA_HOST"] = "0.0.0.0"
        os.environ["JAKA_LAN_MODE"] = "1"
    if args.no_browser:
        os.environ["JAKA_NO_BROWSER"] = "1"
    if args.lan:
        port = args.port or int(os.getenv("JAKA_PORT", "8000") or 8000)
        lan_ip = lan_companion.detect_lan_ipv4()
        lan_url = f"http://{lan_ip}:{port}"
        print(f"\n[JAKA LAN Mode] Open on Phone (same Wi-Fi): {lan_url}\n")
        try:
            print(_render_ascii_qr(lan_url))
            print("")
        except Exception:
            pass
    return start_mod.main()


def _cmd_dev(args: argparse.Namespace) -> int:
    port = args.port or int(os.getenv("JAKA_PORT", "8000") or 8000)
    host = "0.0.0.0" if args.lan else os.getenv("JAKA_HOST", "127.0.0.1")
    if args.lan:
        os.environ["JAKA_LAN_MODE"] = "1"
        os.environ["JAKA_HOST"] = "0.0.0.0"
    import uvicorn
    uvicorn.run("jaka.app:app", host=host, port=port, reload=True, reload_dirs=["jaka"])
    return 0


def _cmd_app(args: argparse.Namespace) -> int:
    from .desktop import launch_desktop_app
    return launch_desktop_app(port=args.port, lan=args.lan)


def _cmd_status(args: argparse.Namespace) -> int:
    port = args.port or int(os.getenv("JAKA_PORT", "8000") or 8000)
    local_url = f"http://127.0.0.1:{port}"
    lan_ip = lan_companion.detect_lan_ipv4()
    running = start_mod.jaka_answers(port)
    print(f"JAKA Server : {'RUNNING' if running else 'STOPPED'}")
    print(f"Local URL   : http://localhost:{port}")
    print(f"Phone LAN   : http://{lan_ip}:{port}")
    if running:
        try:
            mob = _api_json(local_url, "/api/system/mobile-access")
            print(f"LAN Active  : {'YES (Phone ready)' if mob.get('lan_active') else 'NO (localhost only)'}")
        except Exception:
            pass
    return 0 if running else 1


def _cmd_import(args: argparse.Namespace) -> int:
    abs_path = os.path.abspath(os.path.expanduser(args.file_path))
    if not os.path.isfile(abs_path):
        print(f"Error: file not found: {abs_path}", file=sys.stderr)
        return 1
    port = args.port or int(os.getenv("JAKA_PORT", "8000") or 8000)
    if start_mod.jaka_answers(port):
        res = _api_json(
            f"http://127.0.0.1:{port}",
            "/api/local/import-path",
            {"file_path": abs_path, "workspace_name": args.workspace or None},
        )
    else:
        from .app import _import_local_video_to_vault
        res = _import_local_video_to_vault(abs_path, workspace_name=args.workspace or None)
    print(f"Imported '{res.get('workspace_name')}' (project_id={res.get('project_id')})")
    print(f"Studio URL: http://localhost:{port}/studio/{res.get('project_id')}")
    return 0


def _cmd_download(args: argparse.Namespace) -> int:
    port = args.port or int(os.getenv("JAKA_PORT", "8000") or 8000)
    base_url = f"http://127.0.0.1:{port}"
    if not start_mod.jaka_answers(port):
        print(f"Error: JAKA server is not running on port {port}. Start it first with: .\\jaka.bat start", file=sys.stderr)
        return 1

    url = args.url.strip()
    is_local = os.path.isfile(os.path.expanduser(url))
    if args.clip:
        action = "type_local_ai_clip" if is_local else "type_yt_ai_clip"
    elif args.mp3:
        action = "type_local_mp3" if is_local else "type_yt_mp3"
    else:
        if is_local:
            action = "type_local_video"
        elif "instagram.com" in url.lower():
            action = "type_ig_reels"
        elif "tiktok.com" in url.lower():
            action = "type_tt_video"
        else:
            action = "type_yt_video"

    payload: Dict[str, Any] = {
        "url": "" if is_local else url,
        "local_file_path": os.path.abspath(os.path.expanduser(url)) if is_local else None,
        "action": action,
        "quality": args.quality,
        "aspect_ratio": args.ratio or ("9:16" if args.clip else "original"),
        "num_clips": args.num_clips,
        "niche": args.niche,
        "hook_style": args.hook,
        "hook_text": args.hook_text,
        "subtitle_style": args.sub,
        "workspace_name": args.workspace,
    }
    started = _api_json(base_url, "/api/process", payload)
    job_id = started["job_id"]
    print(f"Job {job_id} queued ({action})...")
    while True:
        snap = _api_json(base_url, f"/api/status/{job_id}")
        st = snap.get("status")
        pct = snap.get("progress", 0)
        detail = snap.get("stage_detail") or snap.get("stage") or ""
        print(f"\r[{st}] {pct:5.1f}%  {detail[:55]:<55}", end="", flush=True)
        if st in ("completed", "failed", "cancelled"):
            print("")
            if st == "completed":
                print(f"Done! Workspace: {snap.get('workspace_name')} (project_id={snap.get('project_id')})")
                return 0
            print(f"Job ended with status={st}: {snap.get('error') or ''}", file=sys.stderr)
            return 1
        time.sleep(1.0)


def _cmd_shortcut(_args: argparse.Namespace) -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    script = os.path.join(root, "install-desktop-shortcut.ps1")
    if not os.path.isfile(script):
        print("Shortcut installer script not found.", file=sys.stderr)
        return 1
    if os.name != "nt":
        print("Desktop shortcut installer is for Windows.")
        return 1
    proc = subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", script], check=False)
    return proc.returncode


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="jaka",
        description="JAKA Terminal CLI — Local Video Studio, Downloader & AI Clipper",
    )
    sub = p.add_subparsers(dest="command")

    p_start = sub.add_parser("start", help="Start JAKA server in terminal")
    p_start.add_argument("--port", type=int, default=None)
    p_start.add_argument("--lan", action="store_true", help="Enable Wi-Fi LAN access + print terminal QR code")
    p_start.add_argument("--no-browser", action="store_true", help="Do not open browser automatically")
    p_start.set_defaults(func=_cmd_start)

    p_lan = sub.add_parser("lan", help="Start JAKA in LAN Mode (0.0.0.0) with terminal QR code for Phone")
    p_lan.add_argument("--port", type=int, default=None)
    p_lan.add_argument("--no-browser", action="store_true")
    p_lan.set_defaults(func=_cmd_start, lan=True)

    p_app = sub.add_parser("app", help="Open JAKA as a standalone Windows Desktop App window")
    p_app.add_argument("--port", type=int, default=None)
    p_app.add_argument("--lan", action="store_true", help="Also allow phone connections over Wi-Fi")
    p_app.set_defaults(func=_cmd_app)

    p_dev = sub.add_parser("dev", help="Run JAKA in development auto-reload mode")
    p_dev.add_argument("--port", type=int, default=None)
    p_dev.add_argument("--lan", action="store_true")
    p_dev.set_defaults(func=_cmd_dev)

    p_status = sub.add_parser("status", help="Check if JAKA server is running + show URLs")
    p_status.add_argument("--port", type=int, default=None)
    p_status.set_defaults(func=_cmd_status)

    p_imp = sub.add_parser("import", help="Import a local video file directly into JAKA Workspace")
    p_imp.add_argument("file_path", help="Path to local video (.mp4, .mov, .mkv, .webm, .avi, .m4v)")
    p_imp.add_argument("--workspace", default=None, help="Optional Workspace name")
    p_imp.add_argument("--port", type=int, default=None)
    p_imp.set_defaults(func=_cmd_import)

    p_dl = sub.add_parser("download", help="Download a URL or run AI Clipper straight from terminal")
    p_dl.add_argument("url", help="YouTube/Instagram/TikTok URL or local video path")
    p_dl.add_argument("--clip", action="store_true", help="Run AI Short Clips")
    p_dl.add_argument("--mp3", action="store_true", help="Extract 320 kbps MP3")
    p_dl.add_argument("--quality", default="1080", choices=["1080", "720"])
    p_dl.add_argument("--ratio", default=None, choices=["original", "9:16", "16:9", "1:1", "3:4"])
    p_dl.add_argument("--num-clips", type=int, default=5)
    p_dl.add_argument("--niche", default=None)
    p_dl.add_argument("--hook", default=None)
    p_dl.add_argument("--hook-text", default=None)
    p_dl.add_argument("--sub", default=None, help="Subtitle style (e.g. amber_karaoke, selene, crisp_clean)")
    p_dl.add_argument("--workspace", default=None)
    p_dl.add_argument("--port", type=int, default=None)
    p_dl.set_defaults(func=_cmd_download)

    p_sc = sub.add_parser("shortcut", help="Create Windows Desktop & Start Menu shortcuts for JAKA")
    p_sc.set_defaults(func=_cmd_shortcut)

    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 0
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())
