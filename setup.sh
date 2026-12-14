#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./env.sh
mkdir -p logs captures
if [[ ! -x "$CARGO_HOME/bin/rustup" ]]; then
    curl -fsSL https://static.rust-lang.org/rustup/dist/aarch64-apple-darwin/rustup-init -o rustup-init
    chmod +x rustup-init
    RUSTUP_INIT_SKIP_PATH_CHECK=yes ./rustup-init -y --no-modify-path --default-toolchain "$RUSTUP_TOOLCHAIN" --profile minimal
fi
rustup target add aarch64-apple-ios-sim aarch64-apple-ios
rustup component add rustfmt
if [[ ! -d .venv ]]; then uv venv --managed-python; fi
uv pip install --python .venv/bin/python cmake==3.31.10 ninja==1.13.2 asyncssh==2.24.2 json5==0.12.1 ruff==0.17.6 jupyter-client==8.10.0 ipykernel==7.4.0
if [[ ! -s duo.id ]]; then
    xcrun simctl create "Zed – iPhone Duo" com.apple.CoreSimulator.SimDeviceType.iPhone-Duo com.apple.CoreSimulator.SimRuntime.iOS-27-1 > duo.id
fi
base=07bdb60c87f89c437caf2064da241397e8ed1c3a
if [[ ! -e zed/.git ]]; then
    git clone --revision="$base" --depth 1 https://github.com/zed-industries/zed.git zed
    git -C zed switch -c ios/duo
fi
if [[ "$(git -C zed rev-parse HEAD)" == "$base" && ! -e zed/crates/zed_ios/Cargo.toml ]]; then
    changes=$(git -C zed status --porcelain --untracked-files=normal)
    if [[ -n "$changes" ]]; then
        echo "Modifications locales dans zed/. Vérifiez-les avant d’appliquer le patch." >&2
        exit 1
    fi
    git -C zed apply --check ../zed-ios.patch
    git -C zed apply ../zed-ios.patch
fi

(cd zed/crates/zed_ios/html && npm ci --ignore-scripts --no-fund --no-audit)
