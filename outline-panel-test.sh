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
uv run --managed-python --python .venv/bin/python python test_outline_panel.py "$device" \
    "${1:-$temp/panel.png}" "${2:-$temp/folded.png}" "${3:-$temp/filter.png}" "${4:-$temp/pin.png}" "${5:-$temp/scroll.png}"
grep '^ZED_OUTLINE_LAYOUT ' logs/preview-ol-mac.log
