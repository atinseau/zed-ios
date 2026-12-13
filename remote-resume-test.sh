#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./qa-device.sh
device=$(qa_device)
xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
uv run --managed-python --python .venv/bin/python python test_remote_resume.py "$device" "$@"
