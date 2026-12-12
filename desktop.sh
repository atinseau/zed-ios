#!/bin/bash
set -eu
unset CDPATH
cd "$(dirname "$0")"
source ./env.sh
export CARGO_HOME="$ROOT/.cargo" CARGO_TARGET_DIR="$ROOT/target"
cd ./zed
cargo "${1:-build}" -j 8 --locked --keep-going --target aarch64-apple-ios-sim -p "${2:-zed}"
