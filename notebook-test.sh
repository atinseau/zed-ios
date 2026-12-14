#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./qa-device.sh
device=$(qa_device)
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
mkdir -p logs
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
panel=${1:-$temp/start.png}
review=${2:-$temp/menu.png}
uv run --managed-python --python .venv/bin/python python test_notebook_duo.py "$device" "$panel" "$review" "${3:-$temp/edit.png}" "${4:-$temp/result.png}" "${5:-$temp/png.png}" "${6:-$temp/reopen.png}"
