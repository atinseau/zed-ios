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
uv run --managed-python --python .venv/bin/python python test_directory_context.py "$device" \
    "${1:-$temp/folders.png}" "${2:-$temp/preview.png}" "${3:-$temp/attached.png}" "${4:-$temp/limit.png}" "${5:-$temp/search.png}" "${6:-$temp/link.png}"
grep '^ZED_DIRECTORY_LAYOUT ' logs/preview-dc-mac.log
