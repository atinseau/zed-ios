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
uv run --managed-python --python .venv/bin/python python test_new_thread.py "$device" \
    "${1:-$temp/menu.png}" "${2:-$temp/source.png}" "${3:-$temp/summary.png}" "${4:-$temp/draft.png}" "${5:-$temp/history.png}"
grep '^ZED_NEW_THREAD_LAYOUT ' logs/preview-nt-mac.log
