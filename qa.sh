#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
primary=$(cat duo.id)
[[ -n "$primary" ]] || exit 1
if [[ ! -s qa.id ]]; then
    xcrun simctl create "Zed – Duo QA" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo com.apple.CoreSimulator.SimRuntime.iOS-27-1 >qa.id
fi
device=$(cat qa.id)
[[ -n "$device" && "$device" != "$primary" ]] || exit 1
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
xcrun simctl launch --terminate-running-process "$device" org.local.zed.ios
data=$(xcrun simctl get_app_container "$device" org.local.zed.ios data)
[[ -n "$data" ]] || { echo "Aucun conteneur pour Zed sur le Duo QA." >&2; exit 1; }
key="$data/Library/Application Support/Zed/id_ed25519.pub"
for ((n=0;n<100;n++)); do
    if [[ -s "$key" ]]; then break; fi
    sleep 0.2
done
if [[ ! -s "$key" ]]; then
    echo "Délai dépassé en attendant la clé id_ed25519.pub du Duo QA." >&2
    exit 1
fi
mkdir -p logs
log=logs/qa-host.log
: > "$log"
./mac-ssh.sh qa >> "$log" 2>&1 &
host_pid=$!
trap 'kill -TERM "$host_pid" 2>/dev/null || true' EXIT
for ((n=0;n<100;n++)); do
    if grep -q '^SFTP 127' "$log"; then break; fi
    kill -0 "$host_pid" 2>/dev/null || break
    sleep 0.2
done
if ! kill -0 "$host_pid" 2>/dev/null || ! grep -q '^SFTP 127' "$log"; then
    echo "Serveur SFTP indisponible. Consulter $log." >&2
    exit 1
fi
SIMCTL_CHILD_ZED_IOS_SSH_TEST=1 ./smoke.sh qa.id
uv run --managed-python --python "$PWD/.venv/bin/python" python -m unittest -v test_mac_login
