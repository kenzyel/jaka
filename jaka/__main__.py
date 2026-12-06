# Copyright (C) 2026 Miqdad
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This file is part of JAKA (derived from Luna). See LICENSE and NOTICE at the repository root.

"""Development entry point (python -m jaka) with auto-reload.

For daily use prefer start.sh / start.bat: the reloader restarts the process, and a
reload stops in-flight jobs. They come back as failed and can be retried.
"""
import os

import uvicorn

# Deliberately does not import jaka.app: the reloader parent must not load .env into its
# environment, or workers inherit stale values and an edited .env never takes effect.
def main() -> None:
    host = os.getenv("JAKA_HOST", "127.0.0.1")
    try:
        port = int(os.getenv("JAKA_PORT", "8000"))
    except ValueError:
        port = 8000
    uvicorn.run("jaka.app:app", host=host, port=port, reload=True, reload_dirs=["jaka"])


if __name__ == "__main__":
    main()
