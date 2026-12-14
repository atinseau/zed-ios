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
uv run --managed-python --python .venv/bin/python python test_symbol_context.py "$device" \
    "${1:-$temp/list.png}" "${2:-$temp/search.png}" "${3:-$temp/preview.png}" "${4:-$temp/only.png}" "${5:-$temp/closed.png}" "${6:-$temp/multiple.png}"
grep '^ZED_SYMBOL_CONTEXT_LAYOUT ' logs/preview-smx-mac.log
