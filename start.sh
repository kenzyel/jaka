#!/bin/sh
set -eu
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if [ ! -x .venv/bin/python ]; then
    echo "JAKA is not installed yet. Run ./install.sh first." >&2
    exit 1
fi
exec .venv/bin/python -m jaka.start
