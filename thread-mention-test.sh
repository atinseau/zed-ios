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
uv run --managed-python --python .venv/bin/python python test_thread_mention.py "$device" \
    "${1:-$temp/list.png}" "${2:-$temp/source.png}" "${3:-$temp/summary.png}" "${4:-$temp/attached.png}" "${5:-$temp/archive.png}"
grep '^ZED_THREAD_MENTION_LAYOUT ' logs/preview-mt-mac.log
