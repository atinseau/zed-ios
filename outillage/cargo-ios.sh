#!/bin/bash
# Lance une commande Cargo sur le fork de Zed pour une cible iOS.
# Usage : outillage/cargo-ios.sh [commande] [crate] [sim|appareil]
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
case "${3:-sim}" in
    sim) target=aarch64-apple-ios-sim ;;
    appareil) target=aarch64-apple-ios ;;
    *) echo "Usage : $0 [commande] [crate] [sim|appareil]" >&2; exit 2 ;;
esac
cd "$ZED"
cargo "${1:-build}" -j 8 --locked --keep-going --target "$target" -p "${2:-zed}"
