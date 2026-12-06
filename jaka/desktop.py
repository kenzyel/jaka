# SPDX-License-Identifier: AGPL-3.0-or-later
"""Standalone Windows Desktop App window launcher for JAKA (Edge/Chrome App Mode)."""

import os
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
from typing import List, Optional

from . import start as start_mod


def _find_chromium_app_browser() -> Optional[str]:
    """Locate Microsoft Edge or Google Chrome for standalone --app desktop window mode."""
    candidates: List[str] = []
    if os.name == "nt":
        pf = os.environ.get("ProgramFiles", r"C:\Program Files")
        pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidates.extend([
            os.path.join(pf86, "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(pf, "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(pf, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(pf86, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(local_app, "Google", "Chrome", "Application", "chrome.exe"),
            os.path.join(local_app, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
        ])
    for name in ("msedge", "google-chrome", "chromium", "chromium-browser", "brave-browser"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def _wait_ready(url: str, timeout_s: float = 35.0) -> bool:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status < 500:
                    return True
        except OSError:
            time.sleep(0.25)
    return False


def launch_desktop_app(port: Optional[int] = None, lan: bool = False) -> int:
    """Start JAKA server (or attach to existing one) and open a standalone Desktop App window."""
    req_port = port or int(os.getenv("JAKA_PORT", str(start_mod.DEFAULT_PORT)) or start_mod.DEFAULT_PORT)
    chosen_port, already_running = start_mod.choose_port(req_port, fixed=bool(port))
    url = f"http://localhost:{chosen_port}"

    server_proc: Optional[subprocess.Popen] = None
    if not already_running:
        bind_host = "0.0.0.0" if lan else start_mod._resolve_bind_host()
        child_env = dict(os.environ)
        child_env["JAKA_PORT"] = str(chosen_port)
        child_env["JAKA_HOST"] = bind_host
        if lan:
            child_env["JAKA_LAN_MODE"] = "1"
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        server_proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "jaka.app:app", "--host", bind_host, "--port", str(chosen_port)],
            env=child_env,
            creationflags=creation_flags,
        )
        if not _wait_ready(url):
            if server_proc.poll() is None:
                server_proc.terminate()
            print("JAKA server did not start in time.", file=sys.stderr)
            return 1

    browser = _find_chromium_app_browser()
    if browser:
        profile_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".desktop-profile")
        os.makedirs(profile_dir, exist_ok=True)
        app_proc = subprocess.Popen([
            browser,
            f"--app={url}",
            f"--user-data-dir={profile_dir}",
            "--window-size=1360,860",
            "--class=JAKAStudio",
            "--no-first-run",
            "--no-default-browser-check",
        ])
        if server_proc is not None:
            try:
                app_proc.wait()
            except KeyboardInterrupt:
                pass
            finally:
                if server_proc.poll() is None:
                    server_proc.terminate()
                    try:
                        server_proc.wait(timeout=5)
                    except Exception:
                        server_proc.kill()
        return 0

    webbrowser.open(url)
    if server_proc is not None:
        try:
            return server_proc.wait()
        except KeyboardInterrupt:
            server_proc.terminate()
            return 0
    return 0


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(prog="jaka-desktop", description="Launch JAKA as a standalone Windows Desktop App.")
    parser.add_argument("--port", type=int, default=None, help="Port to bind (default 8000)")
    parser.add_argument("--lan", action="store_true", help="Also allow mobile devices on the same Wi-Fi (0.0.0.0)")
    args = parser.parse_args()
    return launch_desktop_app(port=args.port, lan=args.lan)


if __name__ == "__main__":
    sys.exit(main())
