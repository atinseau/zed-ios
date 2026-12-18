#!/bin/bash
# Run library tests for a Zed crate on macOS with optional filters.
# Usage: tools/test-gpui.sh <crate> [filter…]
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
if [[ $# == 0 ]]; then
    echo "Usage: $0 <crate> [filter…]" >&2
    exit 2
fi
crate=$1
shift
cd "$ZED"
cargo test --locked -j 7 -p "$crate" --lib -- "$@"
