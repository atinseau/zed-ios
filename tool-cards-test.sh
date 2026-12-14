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
uv run --managed-python --python .venv/bin/python python test_tool_cards.py "$device" \
    "${1:-$temp/closed.png}" "${2:-$temp/open.png}" "${3:-$temp/denied.png}" "${4:-$temp/grep.png}"
