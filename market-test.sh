#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
if [[ ! -s qa.id ]]; then
    xcrun simctl create "Zed – Duo QA" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo com.apple.CoreSimulator.SimRuntime.iOS-27-1 > qa.id
fi
device=$(cat qa.id)
primary=$(cat duo.id)
[[ -n "$device" && -n "$primary" && "$device" != "$primary" ]] || exit 1
mkdir -p logs
app=org.local.zed.ios
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
for stage in install verify remove-test install verify; do
    case "$stage" in
        install) expected=ZED_MARKET_INSTALL_OK ;;
        verify) expected=ZED_MARKET_RESTART_OK ;;
        remove-test) expected=ZED_MARKET_REMOVE_OK ;;
    esac
    log="logs/market-$stage.log"
    : > "$log"
    SIMCTL_CHILD_ZED_IOS_MARKET_CHECK=$stage xcrun simctl launch --console --terminate-running-process "$device" "$app" >"$log" 2>&1 &
    pid=$!
    for ((n=0;n<440;n++));do
        if grep -Eq 'ZED_MARKET_(RESTART|INSTALL|REMOVE)_OK|MARKET_FAILED|panicked' "$log"; then break; fi
        kill -0 "$pid" || break
        sleep 0.25
    done
    xcrun simctl terminate "$device" "$app"
    wait "$pid" || true
    grep -E '^ZED_|^INSTALLED |^ACTIVE |^RESTORED |^HTML_|MARKET_FAILED|panicked' "$log" || true
    if grep -Eq 'MARKET_FAILED|panicked' "$log"; then exit 1; fi
    markers=$(grep -E '^ZED_MARKET_(RESTART|INSTALL|REMOVE)_OK' "$log" || true)
    if [[ "$markers" != "$expected" ]]; then
        echo "Test $stage incomplet ($expected attendu)." >&2
        exit 1
    fi
done
