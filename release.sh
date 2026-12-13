#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./env.sh
cd ./zed
cargo build -j 10 -p zed_ios --profile release-fast --target aarch64-apple-ios-sim --target aarch64-apple-ios "$@"
cargo build --locked -p zed_ios --profile release-fast -j 6
mkdir -p "$ROOT/build"
cp "$CARGO_TARGET_DIR/release-fast/zed_ios" "$ROOT/build/zed-git"
