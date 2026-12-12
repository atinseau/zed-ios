#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./env.sh
export CARGO_TARGET_DIR="$ROOT/target-dev"
cd ./zed
cargo build -j 5 --target aarch64-apple-ios-sim -p zed_ios "$@"
