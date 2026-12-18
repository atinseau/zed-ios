#!/bin/bash
# Simulateurs iPhone Duo pour Zed : création, installation d’une app et captures d’écran.
# Les identifiants des simulateurs sont rangés dans artefacts/simulateurs/<nom>.id.
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"

ids="$ARTEFACTS/simulateurs"
type=com.apple.CoreSimulator.SimDeviceType.iPhone-Duo
runtime=${ZED_DUO_RUNTIME:-com.apple.CoreSimulator.SimRuntime.iOS-27-1}
uuid='^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$'

usage() {
    cat <<'AIDE'
Usage : outillage/duo.sh <commande> [arguments]

  creer [duo|qa]                  crée le simulateur s’il n’existe pas et affiche son identifiant
  id [duo|qa]                     affiche l’identifiant d’un simulateur existant
  installer <Zed.app> [duo|qa]    démarre le simulateur, installe l’app et la lance
  capture <image.png> [plie|deplie] [duo|qa]
                                  capture l’écran extérieur (plié) ou intérieur (déplié)
  ecrans [duo|qa]                 liste les écrans du simulateur et leurs numéros
  aide                            affiche cette aide

Le simulateur « duo » sert au travail courant. Le simulateur « qa » sert aux tests
et doit rester distinct du premier. La posture (plié ou déplié, portrait ou paysage)
se choisit dans Device Hub. simctl ne sait pas la changer.
Variables : ZED_DUO_DISPLAY remplace le numéro d’écran (1 pour l’écran extérieur,
3 pour l’écran intérieur par défaut). ZED_DUO_RUNTIME choisit le runtime iOS.
AIDE
}

check_name() {
    case "$1" in
        duo | qa) ;;
        *) echo "Simulateur inconnu : $1 (duo ou qa attendu)." >&2; return 1 ;;
    esac
}

exists() {
    xcrun simctl list devices -j | grep -q "\"udid\" : \"$1\""
}

# Affiche l’identifiant enregistré d’un simulateur existant.
read_id() {
    local name=$1 file="$ids/$1.id" device primary
    check_name "$name"
    if [[ ! -s $file ]]; then
        echo "Aucun simulateur « $name ». Lancer « outillage/duo.sh creer $name »." >&2
        return 1
    fi
    device=$(tr 'a-f' 'A-F' < "$file")
    if [[ ! $device =~ $uuid ]]; then
        echo "Identifiant invalide dans $file." >&2
        return 1
    fi
    if ! exists "$device"; then
        echo "Le simulateur $device de $file n’existe plus. Lancer « outillage/duo.sh creer $name »." >&2
        return 1
    fi
    if [[ $name == qa && -s $ids/duo.id ]]; then
        primary=$(tr 'a-f' 'A-F' < "$ids/duo.id")
        if [[ $device == "$primary" ]]; then
            echo "Le Duo QA doit être distinct du Duo principal." >&2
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
    local app=${1:?Chemin de Zed.app attendu} device bundle
    [[ -d $app && -f $app/Info.plist ]] || { echo "App introuvable : $app" >&2; return 1; }
    app=$(cd "$app" && pwd)
    device=$(read_id "${2:-duo}")
    bundle=$(plutil -extract CFBundleIdentifier raw "$app/Info.plist")
    boot "$device"
    xcrun simctl install "$device" "$app"
    xcrun simctl launch --terminate-running-process "$device" "$bundle"
}

capture() {
    local output=${1:?Chemin de l’image attendu} posture=${2:-plie} display device
    case "$posture" in
        plie) display=${ZED_DUO_DISPLAY:-1} ;;
        deplie) display=${ZED_DUO_DISPLAY:-3} ;;
        *) echo "Posture inconnue : $posture (plie ou deplie attendu)." >&2; return 1 ;;
    esac
    device=$(read_id "${3:-duo}")
    xcrun simctl io "$device" screenshot --display="$display" "$output"
}

command=${1:-aide}
shift || true
case "$command" in
    creer) create "$@" ;;
    id) read_id "${1:-duo}" ;;
    installer) install "$@" ;;
    capture) capture "$@" ;;
    ecrans) xcrun simctl io "$(read_id "${1:-duo}")" enumerate ;;
    aide | -h | --help) usage ;;
    *) usage >&2; exit 2 ;;
esac
