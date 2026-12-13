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
before=${1:-$temp/before.png}
after=${2:-$temp/after.png}
uv run --managed-python --python .venv/bin/python python test_format.py "$device" "$before" "$after"
