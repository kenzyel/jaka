# Copyright (C) 2026 Miqdad
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of JAKA (derived from Luna). See LICENSE and NOTICE at the repository root.

"""Entry point for start.sh and start.bat (python -m jaka.start).

Finds a port before starting the server, so a busy port 8000 never sends the
browser to some other application:

- JAKA already answers on the port: open the browser there and exit, so a second
  launch does not start a second server on the same job store.
- The port is taken by something else: use the next free one, unless JAKA_PORT was
  set, in which case the user asked for that port and gets a clear error.
"""
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

from .updater import RESTART_EXIT_CODE

HOST = "127.0.0.1"
DEFAULT_PORT = 8000
PORTS_TO_TRY = 20


def port_in_use(port: int) -> bool:
    # Connect catches a listener on 0.0.0.0 that Windows would still let us bind next to.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.5)
        if probe.connect_ex((HOST, port)) == 0:
            return True
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        try:
            probe.bind((HOST, port))
        except OSError:
            return True
    return False


def jaka_answers(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/", timeout=2) as response:
            return b"<title>JAKA" in response.read(4096)
    except (OSError, ValueError):
        return False


def choose_port(requested: int, fixed: bool) -> tuple[int, bool]:
    """Return (port, already_running). Raises SystemExit with a message when stuck."""
    if not port_in_use(requested):
        return requested, False
    if jaka_answers(requested):
        return requested, True
    if fixed:
        raise SystemExit(
            f"Port {requested} is used by another application. "
            f"Close it, or set JAKA_PORT to a different port."
        )
    for port in range(requested + 1, requested + PORTS_TO_TRY):
        if not port_in_use(port):
            return port, False
        if jaka_answers(port):
            return port, True
    raise SystemExit(f"No free port between {requested} and {requested + PORTS_TO_TRY - 1}. Set JAKA_PORT.")


def open_browser_when_ready(url: str) -> None:
    for _ in range(120):
        try:
            urllib.request.urlopen(url, timeout=2).close()
            break
        except OSError:
            time.sleep(0.5)
    webbrowser.open(url)


def _wait_for_port_release(port: int, timeout_sec: float = 8.0) -> None:
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        if not port_in_use(port):
            return
        time.sleep(0.2)


def _resolve_bind_host() -> str:
    env_host = os.getenv("JAKA_HOST", "").strip()
    if env_host:
        return env_host
    if os.getenv("JAKA_LAN_MODE", "").strip().lower() in ("1", "true", "yes", "on"):
        return "0.0.0.0"
    try:
        env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
        if os.path.isfile(env_path):
            with open(env_path, "r", encoding="utf-8") as ef:
                for line in ef:
                    s = line.strip()
                    if s.startswith("JAKA_HOST="):
                        val = s.split("=", 1)[1].strip().strip('"').strip("'")
                        if val:
                            return val
                    if s.startswith("JAKA_LAN_MODE="):
                        val = s.split("=", 1)[1].strip().strip('"').strip("'").lower()
                        if val in ("1", "true", "yes", "on"):
                            return "0.0.0.0"
    except OSError:
        pass
    return HOST


def run_supervised_server(port: int, url: str, *, no_browser: bool = False) -> int:
    """Run uvicorn as a child in the same terminal and restart in-place on RESTART_EXIT_CODE."""
    if not no_browser:
        threading.Thread(target=open_browser_when_ready, args=(url,), daemon=True).start()

    while True:
        bind_host = _resolve_bind_host()
        child_env = dict(os.environ)
        child_env["JAKA_PORT"] = str(port)
        child_env["JAKA_HOST"] = bind_host
        child_env["JAKA_SUPERVISED"] = "1"
        child_env["JAKA_NO_BROWSER"] = "1"

        proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "jaka.app:app", "--host", bind_host, "--port", str(port)],
            env=child_env,
        )
        try:
            rc = proc.wait()
        except KeyboardInterrupt:
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
            return 0

        if rc == RESTART_EXIT_CODE:
            print(f"[JAKA] Update applied — restarting server on {url}...", flush=True)
            _wait_for_port_release(port)
            continue

        return rc


def main() -> int:
    raw = os.getenv("JAKA_PORT", "").strip()
    try:
        requested = int(raw) if raw else DEFAULT_PORT
    except ValueError:
        raise SystemExit(f"JAKA_PORT must be a number, got {raw!r}.")
    if not 1 <= requested <= 65535:
        raise SystemExit(f"JAKA_PORT must be between 1 and 65535, got {raw!r}.")
    port, running = choose_port(requested, fixed=bool(raw))
    url = f"http://localhost:{port}"
    no_browser = os.getenv("JAKA_NO_BROWSER", "").strip() == "1"
    if running:
        print(f"JAKA is already running at {url}")
        if not no_browser:
            webbrowser.open(url)
        return 0
    if port != requested:
        print(f"Port {requested} is busy, using {port} instead.")
    print(f"Opening {url}. Press Ctrl+C to stop.")
    os.environ["JAKA_PORT"] = str(port)  # the startup banner reads it
    return run_supervised_server(port, url, no_browser=no_browser)


if __name__ == "__main__":
    sys.exit(main())
