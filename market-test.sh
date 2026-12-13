#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./qa-device.sh
device=$(qa_device create)
mkdir -p logs
app=org.local.zed.ios
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
fresh=0
for stage in install verify disable-test enable-test remove-test install verify; do
    case "$stage" in
        install) expected=ZED_MARKET_INSTALL_OK ;;
        verify) expected=ZED_MARKET_RESTART_OK ;;
        disable-test) expected=ZED_MARKET_DISABLE_OK ;;
        enable-test) expected=ZED_MARKET_ENABLE_OK ;;
        remove-test) expected=ZED_MARKET_REMOVE_OK ;;
    esac
    log="logs/market-$stage.log"
    : > "$log"
    SIMCTL_CHILD_ZED_IOS_MARKET_CHECK=$stage xcrun simctl launch --console --terminate-running-process "$device" "$app" >"$log" 2>&1 &
    pid=$!
    for ((n=0;n<440;n++));do
        if grep -Eq 'ZED_MARKET_(RESTART|INSTALL|REMOVE|DISABLE|ENABLE)_OK|MARKET_FAILED|panicked' "$log"; then break; fi
        kill -0 "$pid" 2>/dev/null || break
        sleep 0.25
    done
    xcrun simctl terminate "$device" "$app"
    wait "$pid" || true
    grep -E '^ZED_|^INSTALLED |^ACTIVE |^RESTORED |^HTML_|MARKET_FAILED|panicked' "$log" || true
    if grep -Eq 'MARKET_FAILED|panicked' "$log"; then exit 1; fi
    markers=$(grep -E '^ZED_MARKET_(RESTART|INSTALL|REMOVE|DISABLE|ENABLE)_OK' "$log" || true)
    if [[ "$stage" == install || "$stage" == verify || "$stage" == enable-test ]]; then
        grep -q "^ZED_MARKET_SNIPPETS_OK" "$log"
    fi
    if [[ "$stage" == remove-test ]]; then fresh=1; fi
    if [[ "$stage" == install && "$fresh" == 1 ]]; then
        grep -q '^ZED_MARKET_TOUCH_OK' "$log"
    fi
    if [[ "$markers" != "$expected" ]]; then
        echo "Test $stage incomplet ($expected attendu)." >&2
        exit 1
    fi
done
