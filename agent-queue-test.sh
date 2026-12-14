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
uv run --managed-python --python .venv/bin/python python test_agent_queue.py "$device" \
    "${1:-$temp/compose.png}" "${2:-$temp/queue.png}" "${3:-$temp/delivered.png}" "${4:-$temp/paused.png}" \
    "${5:-$temp/expanded.png}" "${6:-$temp/draft.png}"
