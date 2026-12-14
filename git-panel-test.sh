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
uv run --managed-python --python .venv/bin/python python test_git_panel.py "$device" \
    "${1:-$temp/options.png}" "${2:-$temp/diff.png}" "${3:-$temp/history.png}" "${4:-$temp/editor.png}"
grep '^ZED_GIT_LAYOUT ' logs/preview-gp-mac.log
