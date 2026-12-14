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
uv run --managed-python --python .venv/bin/python python test_tree_navigation.py "$device" \
    "${1:-$temp/menu.png}" "${2:-$temp/index.png}" "${3:-$temp/working.png}" "${4:-$temp/error.png}" "${5:-$temp/warning.png}"
grep '^ZED_TREE_NAV_LAYOUT ' logs/preview-tn-mac.log
