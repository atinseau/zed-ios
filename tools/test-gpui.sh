#!/bin/bash
# Lance les tests d’une crate de Zed sur le Mac, avec des filtres facultatifs.
# Usage : outillage/test-gpui.sh <crate> [filtre…]
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
if [[ $# == 0 ]]; then
    echo "Usage : $0 <crate> [filtre…]" >&2
    exit 2
fi
crate=$1
shift
cd "$ZED"
cargo test --locked -j 7 -p "$crate" --lib -- "$@"
