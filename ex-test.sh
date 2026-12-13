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
command_path=${1:-$temp/command.png}
confirm=${2:-$temp/confirm.png}
uv run --managed-python --python .venv/bin/python python test_ex.py "$device" "$command_path" "$confirm"
