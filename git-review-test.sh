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
uv run --managed-python --python .venv/bin/python python test_git_review.py "$device" \
    "${1:-$temp/next.png}" "${2:-$temp/scroll.png}" "${3:-$temp/page.png}" "${4:-$temp/draft.png}"
grep '^ZED_GIT_LAYOUT ' logs/preview-gr-mac.log
