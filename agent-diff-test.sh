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
panel=${1:-$temp/blocks.png}
review=${2:-$temp/menu.png}
uv run --managed-python --python .venv/bin/python python test_agent_diff_duo.py "$device" "$panel" "$review" "${3:-$temp/partial.png}" "${4:-$temp/restore.png}"
