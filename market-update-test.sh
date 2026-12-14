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
fetch() {
    curl -fsSL --proto '=https' --proto-redir '=https' --max-time 30 --retry 2 \
        "https://api.zed.dev/extensions/$1/$2/download" -o "$temp/$1"
    test "$(shasum -a 256 "$temp/$1" | cut -d' ' -f1)" = "$3"
}
fetch catppuccin 0.2.26 c547278bdaf958ac19b9a7c1afd5d33cc02da0aeae2db379cdd62ab8666155de
fetch python-snippets 0.1.1 96439a3a1e488414bcd2484637b6ba6cd8515322858428e4a545e38f9df8561b
phases=(single restart batch)
if [[ ${1:-} == --versions ]]; then
    phases=(versions-initial versions-pinned versions-manual versions-resume versions-invalid)
    shift
fi
for phase in "${phases[@]}"; do
    if [[ "$phase" == single || "$phase" == batch || "$phase" == versions-initial ]]; then
        cp "$temp/catppuccin" "$cache/catppuccin.tgz"
        cp "$temp/python-snippets" "$cache/python-snippets.inactive"
        printf '"Catppuccin Mocha"\n' >"$cache/theme.json"
    fi
    case "$phase" in
        versions-initial|versions-manual|versions-resume) ;;
        versions-pinned) cp "$temp/python-snippets" "$cache/python-snippets.inactive" ;;
        versions-invalid)
            cp "$temp/catppuccin" "$cache/catppuccin.tgz"
            printf broken >"$cache/preferences.json" ;;
        *) printf '{"check_on_startup":false}\n' >"$cache/preferences.json" ;;
    esac
    log="logs/market-upgrade-$phase.log"
    : > "$log"
    SIMCTL_CHILD_ZED_MARKET_CACHE_ID="$run" SIMCTL_CHILD_ZED_IOS_MARKET_CHECK="upgrade-$phase" \
        xcrun simctl launch --console --terminate-running-process "$device" "$app" >"$log" 2>&1 &
    pid=$!
    shot=
    for ((i=0;i<650;i++)); do
        if grep -Eq '^ZED_VERSIONS_OK |^ZED_EXTENSION_(UPGRADE|RESTART)_OK|MARKET_FAILED|panicked' "$log"; then break; fi
        kill -0 "$pid" 2>/dev/null || break
        next=$(awk '/^ZED_EXTENSION_SHOT / {key=$2} END {print key}' "$log")
        if [[ "$next" != "$shot" ]]; then
            case "$next" in
                menu|versions) output="${1:-$temp/menu.png}" ;;
                updates|pinned) output="${2:-$temp/updates.png}" ;;
                done|manual) output="${3:-$temp/done.png}" ;;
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
    grep -E '^ZED_VERSIONS_OK |^ZED_EXTENSION_|MARKET_FAILED|panicked' "$log" || true
    if grep -Eq 'MARKET_FAILED|panicked' "$log"; then exit 1;fi
    if [[ "$phase" == versions-* ]]; then
        grep -q "^ZED_VERSIONS_OK ${phase#versions-} " "$log"
        case "$phase" in
            versions-initial) ids=catppuccin,html,python-snippets; test "$shot" = pinned ;;
            versions-pinned) ids=html,python-snippets; test "$shot" = manual ;;
            versions-resume) ids=catppuccin,python-snippets ;;
            *) ids= ;;
        esac
        actual=$(awk '/^ZED_EXTENSION_CHECK / {print $2}' "$log")
        test "$actual" = "$ids"
        test -f "$cache/python-snippets.inactive" && test ! -e "$cache/python-snippets.tgz"
        continue
    fi
    if [[ "$phase" == restart ]]; then
        grep -q '^ZED_EXTENSION_RESTART_OK ' "$log"
    else
        grep -q "^ZED_EXTENSION_UPGRADE_OK $phase " "$log"
        if [[ "$phase" == single ]]; then test "$shot" = done;fi
    fi
    test ! -e "$cache/python-snippets.tgz"
    for pack in catppuccin.tgz python-snippets.inactive;do
        version=$(tar -xOzf "$cache/$pack" extension.toml | awk -F'"' '/^version = /{print $2;exit}')
        grep -Fqx "ZED_EXTENSION_VERSION ${pack%.*} $version" logs/market-upgrade-single.log
    done
done
if [[ "$phase" == versions-invalid ]]; then
    echo 'ZED_MARKET_VERSIONS_OK official · startup · pin · inactive · downgrade · resume · preferences · HTML'
    exit 0
fi
echo 'ZED_MARKET_UPDATES_OK official · cache · single · batch · stale · retry · restart · version'
