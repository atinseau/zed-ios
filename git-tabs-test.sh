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
uv run --managed-python --python .venv/bin/python python test_git_tabs.py "$device" \
    "${1:-$temp/changes.png}" "${2:-$temp/history.png}" "${3:-$temp/staged.png}" "${4:-$temp/unstaged.png}" "${5:-$temp/branch.png}" "${6:-$temp/file.png}"
grep '^ZED_GIT_LAYOUT ' logs/preview-gt-mac.log
