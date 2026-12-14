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
uv run --managed-python --python .venv/bin/python python test_git_listing.py "$device" \
    "${1:-$temp/options.png}" "${2:-$temp/status.png}" "${3:-$temp/names.png}" "${4:-$temp/tree.png}"
grep '^ZED_GIT_LAYOUT ' logs/preview-gl-mac.log
