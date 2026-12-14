#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./qa-device.sh
device=$(qa_device create)
app=org.local.zed.ios
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
data=$(xcrun simctl get_app_container "$device" "$app" data)
run=$(uuidgen | tr '[:upper:]' '[:lower:]')
cache="$data/Library/Application Support/Zed/qa-extensions-$run"
mkdir -p logs "$cache"
temp=$(mktemp -d)
pid=
cleanup() {
    if [[ -n "$pid" ]]; then
        xcrun simctl terminate "$device" "$app" 2>/dev/null || true
        wait "$pid" || true
    fi
    rm -rf "$temp" "$cache"
}
trap cleanup EXIT
printf '{"check_on_startup":false}\n' >"$cache/preferences.json"
for phase in install restart; do
    log="logs/market-toml-$phase.log"
    : > "$log"
    SIMCTL_CHILD_ZED_MARKET_CACHE_ID="$run" SIMCTL_CHILD_ZED_IOS_MARKET_CHECK="toml-$phase" \
        xcrun simctl launch --console --terminate-running-process "$device" "$app" >"$log" 2>&1 &
    pid=$!
    shot=
    for ((i=0;i<650;i++)); do
        if grep -Eq '^ZED_TOML_OK |MARKET_FAILED|panicked' "$log"; then break; fi
        kill -0 "$pid" 2>/dev/null || break
        next=$(awk '/^ZED_EXTENSION_SHOT / {key=$2} END {print key}' "$log")
        if [[ "$next" != "$shot" ]]; then
            case "$next" in
                installed) output="${1:-$temp/installed.png}" ;;
                formatted) output="${2:-$temp/formatted.png}" ;;
                problem) output="${3:-$temp/problem.png}" ;;
                *) exit 1 ;;
            esac
            xcrun simctl io "$device" screenshot --display="${ZED_DUO_DISPLAY:-1}" "$output"
            shot="$next"
        fi
        sleep 0.2
    done
    xcrun simctl terminate "$device" "$app" || true
    wait "$pid" || true
    pid=
    grep -E '^ZED_TOML_|^ZED_EXTENSION_SHOT|MARKET_FAILED|panicked' "$log" || true
    if grep -Eq 'MARKET_FAILED|panicked' "$log"; then exit 1;fi
    grep -q "^ZED_TOML_OK $phase " "$log"
    if [[ "$phase" == install ]]; then
        test "$shot" = problem
        test "$(shasum -a 256 "$cache/toml.tgz" | cut -d' ' -f1)" = bd8d0386f2619f0739c0a52dd772283986c13499a47e48927c3aedd08be96665
    else
        test ! -e "$cache/toml.tgz"
    fi
done
echo 'ZED_MARKET_TOML_OK official · install · reload · uninstall · SHA-256'
