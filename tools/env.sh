# shellcheck shell=bash
# Load the Zed iOS build environment with source tools/env.sh.
ROOT="$(unset CDPATH; cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" || return 1
export ROOT
export ZED="$ROOT/upstreams/zed" ARTIFACTS="$ROOT/artifacts"
export RUSTUP_HOME="$ROOT/.rustup" CARGO_HOME="$ROOT/.cargo" CARGO_TARGET_DIR="$ZED/target"
export PATH="$CARGO_HOME/bin:/opt/homebrew/bin:$PATH"
export RUSTUP_TOOLCHAIN=1.100.0
export CARGO_PROFILE_DEV_DEBUG=0 CARGO_PROFILE_DEV_INCREMENTAL=false
export CARGO_NET_GIT_FETCH_WITH_CLI=true
export IPHONEOS_DEPLOYMENT_TARGET=17.0
export CARGO_PROFILE_RELEASE_FAST_DEBUG=0 CARGO_PROFILE_RELEASE_FAST_STRIP=symbols
export CARGO_PROFILE_RELEASE_FAST_OPT_LEVEL=2
