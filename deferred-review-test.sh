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
uv run --managed-python --python .venv/bin/python python test_deferred_review.py "$device" \
    "${1:-$temp/menu.png}" "${2:-$temp/saved.png}" "${3:-$temp/stale.png}" \
    "${4:-$temp/history.png}" "${5:-$temp/resume.png}" "${6:-$temp/partial.png}"
