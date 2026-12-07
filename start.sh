#!/usr/bin/env bash
# Starts the SENSILICA simulator and opens it in the browser. Arguments go to `python -m sim` (--port N, --no-open, --no-reload).
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
PY=.venv/bin/python
"$PY" -c "import numpy" 2>/dev/null || "$PY" -m pip install -q "numpy>=2.0"
exec "$PY" -m sim "$@"
