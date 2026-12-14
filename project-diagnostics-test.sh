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
uv run --managed-python --python .venv/bin/python python test_project_diagnostics.py "$device" \
    "${1:-$temp/all.png}" "${2:-$temp/errors.png}" "${3:-$temp/cancel.png}" "${4:-$temp/filter.png}" "${5:-$temp/jump.png}"
grep '^ZED_DIAGNOSTICS_LAYOUT ' logs/preview-pd-mac.log
