#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -s qa.id ]]; then
    xcrun simctl create "Zed – Duo QA" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo com.apple.CoreSimulator.SimRuntime.iOS-27-1 >qa.id
fi
device=$(cat qa.id)
[[ "$device" != "$(cat duo.id)" ]] || exit 1
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
xcrun simctl launch --terminate-running-process "$device" org.local.zed.ios
data="$(xcrun simctl get_app_container "$device" org.local.zed.ios data)/Library/Application Support/Zed"
for ((n=0;n<100;n++)); do
    if [[ -s "$data/id_ed25519.pub" ]]; then break; fi
    sleep 0.2
done
[[ -s "$data/id_ed25519.pub" ]]
./mac-ssh.sh qa >logs/qa-host.log 2>&1 &
host_pid=$!
trap 'kill -TERM "$host_pid" 2>/dev/null || true' EXIT
for ((n=0;n<100;n++)); do
    if grep -q '^SFTP 127' logs/qa-host.log; then break; fi
    kill -0 "$host_pid"
    sleep 0.2
done
grep -q '^SFTP 127' logs/qa-host.log
SIMCTL_CHILD_ZED_IOS_SSH_TEST=1 ./smoke.sh qa.id
uv run --managed-python --python "$PWD/.venv/bin/python" python -m unittest -v test_mac_login
