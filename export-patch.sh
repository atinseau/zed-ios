#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export GIT_INDEX_FILE="$PWD/logs/patch-index"
cd zed
git read-tree HEAD
git add Cargo.toml Cargo.lock README.md crates/{client/Cargo.toml,client/src/telemetry.rs,editor/src/input.rs,fs/Cargo.toml,fs/src/fs.rs,settings/src/settings.rs,settings/src/vscode_import.rs,zed_ios}
git diff --cached --check
git diff --cached --binary >../zed-ios.patch
git apply --cached --reverse --check ../zed-ios.patch
