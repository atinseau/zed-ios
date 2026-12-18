#!/bin/bash
# Install the local Rust toolchain, check CMake and create the main Duo simulator.
set -euo pipefail
unset CDPATH
tools=$(cd "$(dirname "$0")" && pwd)
source "$tools/env.sh"
if [[ ! -e $ZED/.git ]]; then
    echo "Expected Zed in $ZED. Run git submodule update --init." >&2
    exit 1
fi
mkdir -p "$ARTIFACTS"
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
    echo "Wasmtime requires CMake. Install it with brew install cmake." >&2
    exit 1
fi
"$tools/duo.sh" create duo
