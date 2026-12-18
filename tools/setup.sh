#!/bin/bash
# Prépare la chaîne Rust locale, vérifie cmake et crée le simulateur Duo principal.
set -euo pipefail
unset CDPATH
outillage=$(cd "$(dirname "$0")" && pwd)
source "$outillage/env.sh"
if [[ ! -e $ZED/.git ]]; then
    echo "Le fork de Zed est attendu dans $ZED. Le récupérer avec « git submodule update --init »." >&2
    exit 1
fi
mkdir -p "$ARTEFACTS"
if [[ ! -x $CARGO_HOME/bin/rustup ]]; then
    init=$(mktemp -d)
    trap 'rm -rf "$init"' EXIT
    curl -fsSL https://static.rust-lang.org/rustup/dist/aarch64-apple-darwin/rustup-init -o "$init/rustup-init"
    chmod +x "$init/rustup-init"
    RUSTUP_INIT_SKIP_PATH_CHECK=yes "$init/rustup-init" -y --no-modify-path \
        --default-toolchain "$RUSTUP_TOOLCHAIN" --profile minimal
fi
rustup toolchain install "$RUSTUP_TOOLCHAIN" --profile minimal
rustup target add aarch64-apple-ios-sim aarch64-apple-ios
rustup component add rustfmt clippy
if ! command -v cmake >/dev/null; then
    echo "cmake est nécessaire pour wasmtime. L’installer avec « brew install cmake »." >&2
    exit 1
fi
"$outillage/duo.sh" creer duo
