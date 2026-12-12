#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
exec uv run --managed-python --python "$PWD/.venv/bin/python" python mac_login.py "$@"
