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
ts=${1:-$temp/ts.png}
py=${2:-$temp/py.png}
uv run --managed-python --python .venv/bin/python python test_signature_help.py "$device" "$ts" "$py"
