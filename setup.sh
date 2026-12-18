#!/usr/bin/env sh
# One command for a fresh clone: ./setup.sh   (or ./setup.sh --check)
set -e
cd "$(dirname "$0")"
if [ -x .venv/bin/python ]; then PY=.venv/bin/python
else PY="${PYTHON:-$(command -v python3 || command -v python)}"; fi
[ -n "$PY" ] || { echo "Install Python 3.10+ first."; exit 1; }
exec "$PY" bootstrap.py "$@"
