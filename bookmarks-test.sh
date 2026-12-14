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
uv run --managed-python --python .venv/bin/python python test_bookmarks.py "$device" \
    "${1:-$temp/gutter.png}" "${2:-$temp/label.png}" "${3:-$temp/list.png}" "${4:-$temp/preview.png}" "${5:-$temp/jump.png}"
grep '^ZED_BOOKMARKS_LAYOUT ' logs/preview-bm-mac.log
