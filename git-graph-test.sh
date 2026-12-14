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
uv run --managed-python --python .venv/bin/python python test_git_graph.py "$device" \
    "${1:-$temp/history.png}" "${2:-$temp/flat.png}" "${3:-$temp/tree.png}" "${4:-$temp/tags.png}" "${5:-$temp/anchor.png}"
grep '^ZED_GIT_LAYOUT ' logs/preview-gh-mac.log
