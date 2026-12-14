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
uv run --managed-python --python .venv/bin/python python test_finder.py "$device" \
    "${1:-$temp/menu.png}" "${2:-$temp/stay.png}" "${3:-$temp/multi.png}" "${4:-$temp/missing.png}" "${5:-$temp/split.png}"
grep '^ZED_FINDER_LAYOUT ' logs/preview-ff-mac.log
