#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
device=$(cat "${1:-duo.id}")
if [[ ${SKIP_BUILD:-0} != 1 ]]; then
    if [[ ${MODE:-} == debug ]]; then ./dev.sh --locked; else ./release.sh --locked; fi
fi
./package.sh
xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" "$PWD/build/Zed.app"
if [[ ${IMPORT_HOSTS:-1} == 1 && ${1:-duo.id} == duo.id ]]; then
    if ! uv run --managed-python --python "$PWD/.venv/bin/python" python import_hosts.py "$device"; then
        echo "Import SSH ignoré. Démarrage de Zed." >&2
    fi
fi
xcrun simctl launch --terminate-running-process "$device" org.local.zed.ios
hub="$(xcode-select -p)/../Applications/DeviceHub.app"
if [[ -d "$hub" ]]; then open "$hub"; fi
