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
menu=${1:-$temp/menu.png}
result=${2:-$temp/result.png}
uv run --managed-python --python .venv/bin/python python test_code_action.py "$device" "$menu" "$result"
