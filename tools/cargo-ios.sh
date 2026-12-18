#!/bin/bash
# Run a Cargo command on the Zed fork for an iOS target.
# Usage: tools/cargo-ios.sh [command] [crate] [sim|device]
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
case "${3:-sim}" in
    sim) target=aarch64-apple-ios-sim ;;
    device) target=aarch64-apple-ios ;;
    *) echo "Usage: $0 [command] [crate] [sim|device]" >&2; exit 2 ;;
esac
cd "$ZED"
cargo "${1:-build}" -j 8 --locked --keep-going --target "$target" -p "${2:-zed}"
