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
panel=${1:-$temp/result.png}
review=${2:-$temp/inline.png}
uv run --managed-python --python .venv/bin/python python test_repl_duo.py "$device" "$panel" "$review" "${3:-$temp/interrupt.png}" "${4:-$temp/image.png}" "${5:-$temp/png.png}" "${6:-$temp/restart.png}"
