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
panel=${1:-$temp/list.png}
review=${2:-$temp/paused.png}
uv run --managed-python --python .venv/bin/python python test_debug_duo.py "$device" "$panel" "$review" "${3:-$temp/output.png}" "${4:-$temp/stack.png}"
