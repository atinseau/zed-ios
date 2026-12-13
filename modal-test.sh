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
vim=${1:-$temp/vim.png}
helix=${2:-$temp/helix.png}
search=${3:-$temp/search.png}
uv run --managed-python --python .venv/bin/python python test_modal.py "$device" "$vim" "$helix" "$search"
