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
ghost=${1:-$temp/ghost.png}
model=${2:-$temp/model.png}
uv run --managed-python --python .venv/bin/python python test_predictions.py "$device" "$ghost" "$model"
