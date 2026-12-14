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
uv run --managed-python --python .venv/bin/python python test_entry_open.py "$device" \
    "${1:-$temp/options.png}" "${2:-$temp/markdown.png}" "${3:-$temp/svg.png}" "${4:-$temp/right.png}" "${5:-$temp/down.png}" "${6:-$temp/scroll.png}"
grep '^ZED_ENTRY_LAYOUT ' logs/preview-eo-mac.log
