#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -s qa.id ]]; then
    xcrun simctl create "Zed – Duo QA" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo com.apple.CoreSimulator.SimRuntime.iOS-27-1 > qa.id
fi
device=$(cat qa.id)
[[ "$device" != "$(cat duo.id)" ]]
app=org.local.zed.ios
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
for stage in install verify remove-test install verify; do
    log="logs/market-$stage.log"
    : > "$log"
    SIMCTL_CHILD_ZED_IOS_MARKET_CHECK=$stage xcrun simctl launch --console --terminate-running-process "$device" "$app" >"$log" 2>&1 &
    pid=$!
    for ((n=0;n<440;n++));do
        if grep -Eq 'ZED_MARKET_(RESTART|INSTALL|REMOVE)_OK|MARKET_FAILED|panicked' "$log"; then break; fi
        kill -0 "$pid" || break
        sleep 0.25
    done
    grep -E '^ZED_|^INSTALLED |^ACTIVE |^RESTORED |^HTML_|^MARKET_FAILED|panicked' "$log" || true
    grep -Eq '^ZED_MARKET_(RESTART|INSTALL|REMOVE)_OK' "$log"
    xcrun simctl terminate "$device" "$app"
    wait "$pid" || true
done
