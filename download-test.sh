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
uv run --managed-python --python .venv/bin/python python test_download.py "$device" \
    "${1:-$temp/menu.png}" "${2:-$temp/projects.png}" "${3:-$temp/folder.png}" "${4:-$temp/conflict.png}" "${5:-$temp/new.png}"
grep '^ZED_DOWNLOAD_LAYOUT ' logs/preview-dl-mac.log
