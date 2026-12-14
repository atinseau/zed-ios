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
uv run --managed-python --python .venv/bin/python python test_saved_tools.py "$device" \
    "${1:-$temp/keep.png}" "${2:-$temp/kept.png}" "${3:-$temp/restored.png}" "${4:-$temp/confirm.png}" "${5:-$temp/cleared.png}"
