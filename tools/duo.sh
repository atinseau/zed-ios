#!/bin/bash
# Manage the primary and QA iPhone Duo simulators.
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"

ids="$ARTIFACTS/simulators"
type=com.apple.CoreSimulator.SimDeviceType.iPhone-Duo
runtime=${ZED_DUO_RUNTIME:-com.apple.CoreSimulator.SimRuntime.iOS-27-1}
uuid='^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$'

usage() {
    cat <<'HELP'
Usage: tools/duo.sh <command> [arguments]

  create [duo|qa]                      Create the simulator if needed and print its ID.
  id [duo|qa]                          Print the saved simulator ID.
  install <Zed.app> [duo|qa]           Boot the simulator, install the app and launch it.
  screenshot <image.png> [folded|unfolded] [duo|qa]
                                       Capture the outer or inner display.
  displays [duo|qa]                    List displays and their IDs.
  help                                 Show this help.

Use duo for development and qa for tests. Choose the posture and orientation
in Device Hub. simctl cannot switch postures. ZED_DUO_DISPLAY overrides the
display ID (outer 1, inner 3). ZED_DUO_RUNTIME selects the iOS runtime.
HELP
}

check_name() {
    case "$1" in
        duo | qa) ;;
        *) echo "Unknown simulator $1. Expected duo or qa." >&2; return 1 ;;
    esac
}

exists() {
    xcrun simctl list devices -j | grep -q "\"udid\" : \"$1\""
}

read_id() {
    local name=$1 file="$ids/$1.id" device primary
    check_name "$name"
    if [[ ! -s $file ]]; then
        echo "No saved ID for $name. Run tools/duo.sh create $name." >&2
        return 1
    fi
    device=$(tr 'a-f' 'A-F' < "$file")
    if [[ ! $device =~ $uuid ]]; then
        echo "Invalid simulator ID in $file." >&2
        return 1
    fi
    if ! exists "$device"; then
        echo "Simulator $device from $file no longer exists. Run tools/duo.sh create $name." >&2
        return 1
    fi
    if [[ $name == qa && -s $ids/duo.id ]]; then
        primary=$(tr 'a-f' 'A-F' < "$ids/duo.id")
        if [[ $device == "$primary" ]]; then
            echo "QA must use a different simulator from the primary Duo." >&2
            return 1
        fi
    fi
    echo "$device"
}

create() {
    local name=${1:-duo} label device
    check_name "$name"
    if read_id "$name" 2>/dev/null; then return; fi
    case "$name" in
        duo) label="Zed – iPhone Duo" ;;
        qa) label="Zed – Duo QA" ;;
    esac
    mkdir -p "$ids"
    device=$(xcrun simctl create "$label" "$type" "$runtime")
    echo "$device" > "$ids/$name.id"
    echo "$device"
}

boot() {
    xcrun simctl bootstatus "$1" -b >/dev/null || xcrun simctl bootstatus "$1" -b >/dev/null
}

install() {
    local app=${1:?Expected a path to Zed.app} device bundle
    [[ -d $app && -f $app/Info.plist ]] || { echo "App not found at $app" >&2; return 1; }
    app=$(cd "$app" && pwd)
    device=$(read_id "${2:-duo}")
    bundle=$(plutil -extract CFBundleIdentifier raw "$app/Info.plist")
    boot "$device"
    xcrun simctl install "$device" "$app"
    xcrun simctl launch --terminate-running-process "$device" "$bundle"
}

capture() {
    local output=${1:?Expected an image path} posture=${2:-folded} display device
    case "$posture" in
        folded) display=${ZED_DUO_DISPLAY:-1} ;;
        unfolded) display=${ZED_DUO_DISPLAY:-3} ;;
        *) echo "Unknown posture $posture. Expected folded or unfolded." >&2; return 1 ;;
    esac
    device=$(read_id "${3:-duo}")
    xcrun simctl io "$device" screenshot --display="$display" "$output"
}

command=${1:-help}
shift || true
case "$command" in
    create) create "$@" ;;
    id) read_id "${1:-duo}" ;;
    install) install "$@" ;;
    screenshot) capture "$@" ;;
    displays) xcrun simctl io "$(read_id "${1:-duo}")" enumerate ;;
    help | -h | --help) usage ;;
    *) usage >&2; exit 2 ;;
esac
