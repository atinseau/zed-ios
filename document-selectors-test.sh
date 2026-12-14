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
uv run --managed-python --python .venv/bin/python python test_document_selectors.py "$device" \
    "${1:-$temp/language.png}" "${2:-$temp/rust.png}" "${3:-$temp/ending.png}" "${4:-$temp/conflict.png}"
