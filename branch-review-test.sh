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
uv run --managed-python --python .venv/bin/python python test_branch_review.py "$device" \
    "${1:-$temp/git.png}" "${2:-$temp/patch.png}" "${3:-$temp/draft.png}" "${4:-$temp/answer.png}"
grep '^ZED_BRANCH_REVIEW_LAYOUT ' logs/preview-br-mac.log
