#!/bin/bash
# Lance les tests d’une crate de Zed sur le Mac, avec des filtres facultatifs.
# Usage : outillage/test-gpui.sh <crate> [filtre…]
# En mode développement, Zed cherche ses ressources dans la première racine Git
# au-dessus du binaire. Les binaires de artefacts/target sont dans le dépôt
# d’outillage. Le script copie donc l’exécutable de test hors de ce dépôt.
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
if [[ $# == 0 ]]; then
    echo "Usage : $0 <crate> [filtre…]" >&2
    exit 2
fi
crate=$1
shift
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cd "$ZED"
cargo test --locked -j 7 -p "$crate" --lib --no-run --message-format=json-render-diagnostics >"$scratch/build.jsonl"
executables=$(jq -r 'select(.reason == "compiler-artifact" and .profile.test and .executable != null) | .executable' "$scratch/build.jsonl")
if [[ -z $executables || $(wc -l <<<"$executables") != 1 ]]; then
    echo "Un seul exécutable de test attendu pour $crate." >&2
    exit 1
fi
cp -c "$executables" "$scratch/tests" || cp "$executables" "$scratch/tests"
"$scratch/tests" "$@"
