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
uv run --managed-python --python .venv/bin/python python test_tab_switcher.py "$device" \
    "${1:-$temp/recent.png}" "${2:-$temp/search.png}" "${3:-$temp/all.png}" "${4:-$temp/protected.png}"
grep '^ZED_SWITCH_LAYOUT ' logs/preview-sw-mac.log
