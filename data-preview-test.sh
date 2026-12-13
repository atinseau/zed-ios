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
svg=${1:-$temp/svg.png}
grid=${2:-$temp/grid.png}
uv run --managed-python --python .venv/bin/python python test_data_preview.py "$device" "$svg" "$grid"
