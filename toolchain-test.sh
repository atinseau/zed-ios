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
panel=${1:-$temp/number.png}
review=${2:-$temp/text.png}
uv run --managed-python --python .venv/bin/python python test_toolchains_duo.py "$device" "$panel" "$review" "${3:-$temp/diagnostics.png}" "${4:-$temp/output.png}"
