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
uv run --managed-python --python .venv/bin/python python test_agent_diagnostics.py "$device" \
    "${1:-$temp/levels.png}" "${2:-$temp/errors.png}" "${3:-$temp/warnings.png}" "${4:-$temp/both.png}" "${5:-$temp/stale.png}"
grep '^ZED_AGENT_DIAGNOSTICS_LAYOUT ' logs/preview-ad-mac.log
