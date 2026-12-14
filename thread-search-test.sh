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
uv run --managed-python --python .venv/bin/python python test_thread_search_duo.py "$device" \
    "${1:-$temp/query.png}" "${2:-$temp/end.png}" "${3:-$temp/invalid.png}" "${4:-$temp/regex.png}"
