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
export ZED_DUO_EXCHANGE_DIR="$temp"
desktop_exchange() (
    cd -P zed
    source ../env.sh
    cargo test --locked -j 8 -p agent --test duo_exchange -- --nocapture
)
desktop_exchange > "$temp/desktop.log" || { cat "$temp/desktop.log"; exit 1; }
uv run --managed-python --python .venv/bin/python python test_thread_exchange.py "$device" \
    "${1:-$temp/options.png}" "${2:-$temp/preview.png}" "${3:-$temp/imported.png}" "${4:-$temp/resume.png}"
desktop_exchange | tee "$temp/result.log"
test "$(grep -c '^ZED_DESKTOP_IMPORT_OK ' "$temp/result.log")" = 3
