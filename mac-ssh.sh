#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
exec uv run --managed-python --python "$PWD/.venv/bin/python" python mac_login.py "$@"
