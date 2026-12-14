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
uv run --managed-python --python .venv/bin/python python test_git_stash.py "$device" \
    "${1:-$temp/create.png}" "${2:-$temp/list.png}" "${3:-$temp/detail.png}" "${4:-$temp/patch.png}" "${5:-$temp/drop.png}" "${6:-$temp/apply.png}"
grep '^ZED_GIT_LAYOUT ' logs/preview-gs-mac.log
