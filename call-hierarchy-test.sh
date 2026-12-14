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
uv run --managed-python --python .venv/bin/python python test_call_hierarchy.py "$device" \
    "${1:-$temp/incoming.png}" "${2:-$temp/child.png}" "${3:-$temp/outgoing.png}" "${4:-$temp/split.png}" "${5:-$temp/draft.png}"
grep '^ZED_CALLS_LAYOUT ' logs/preview-ch-mac.log
grep '^ZED_ENTRY_PAIR_OK mac calls ' logs/preview-ch-mac.log
