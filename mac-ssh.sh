#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
xcrun simctl bootstatus "$(cat "${1:-duo}.id")" -b
exec uv run --managed-python --python "$PWD/.venv/bin/python" python mac_login.py "$@"
