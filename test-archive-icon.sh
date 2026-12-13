#!/bin/bash
# Test an exported simulator app on a disposable Duo. Leave existing simulators alone.
set -euo pipefail
unset CDPATH
if [[ $# != 2 || ! -f $1 || -e $2 || -L $2 ]]; then
    echo "Usage: $0 Zed-Duo-sim.zip new-output-directory" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")" && pwd)
temp=$(mktemp -d)
device=
cleanup() {
    if [[ -n $device ]]; then
        xcrun simctl shutdown "$device" >/dev/null 2>&1 || true
        xcrun simctl delete "$device"
    fi
    rm -rf "$temp"
}
trap cleanup EXIT
ditto -x -k "$1" "$temp"
app="$temp/Zed.app"
codesign --verify --strict "$app"
test "$(plutil -extract CFBundleIdentifier raw "$app/Info.plist")" = org.local.zed.ios
test "$(plutil -extract DTPlatformName raw "$app/Info.plist")" = iphonesimulator
mkdir "$2"
out=$(cd "$2" && pwd)
device=$(xcrun simctl create "Zed – Contrôle de l’icône" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo)
xcrun simctl bootstatus "$device" -b >"$out/boot.log" 2>&1 || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" "$app"
# A new Home Screen may take several frames to finish arranging the grid.
for mode in light dark; do
    xcrun simctl ui "$device" appearance "$mode"
    for attempt in {1..12}; do
        sleep 3
        if xcrun simctl io "$device" screenshot --display=1 "$out/$mode.png" 2>"$temp/screen.log" &&
            ZED_SIM_ICON_APP="$app" "$root/test-icon.sh" "$out/$mode.png" >"$out/$mode.log" 2>&1; then
            echo "$mode $(tail -1 "$out/$mode.log")"
            break
        fi
        if [[ $attempt = 12 ]]; then
            cat "$temp/screen.log" "$out/$mode.log" >&2
            exit 1
        fi
    done
done
echo "ZED_ARCHIVE_ICON_OK $(shasum -a 256 "$1" | cut -d ' ' -f1)"
