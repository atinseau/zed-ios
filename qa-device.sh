# shellcheck shell=bash

qa_device() {
    local primary device
    # simctl also accepts aliases such as "booted" that can resolve to the main Duo.
    local uuid='^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$'
    primary=$(tr 'a-f' 'A-F' < duo.id) || return 1
    [[ "$primary" =~ $uuid ]] || { echo "Identifiant du Duo principal invalide." >&2; return 1; }
    if [[ ${1:-} == create && ! -s qa.id ]]; then
        xcrun simctl create "Zed – Duo QA" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo com.apple.CoreSimulator.SimRuntime.iOS-27-1 > qa.id || return 1
    fi
    device=$(tr 'a-f' 'A-F' < qa.id) || return 1
    if [[ ! "$device" =~ $uuid || "$device" == "$primary" ]]; then
        echo "Un Duo QA distinct du Duo principal est requis." >&2
        return 1
    fi
    echo "$device"
}
