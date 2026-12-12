#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
destination="$PWD/zed-ios.patch"
base=07bdb60c87f89c437caf2064da241397e8ed1c3a
temporary=$(mktemp -d "$PWD/.export.XXXXXXXX")
trap 'rm -rf "$temporary"' EXIT
cd ./zed
git merge-base --is-ancestor "$base" HEAD
cp "$(git rev-parse --git-path index)" "$temporary/index"
export GIT_INDEX_FILE="$temporary/index"
git add -u
git add -- crates/zed_ios
git diff --cached --check "$base"
patch="$temporary/zed-ios.patch"
git diff --cached --binary --no-ext-diff --no-textconv "$base" > "$patch"
[[ -s "$patch" ]] || { echo "Empty iOS patch" >&2; exit 1; }
expected=$(git write-tree)
git read-tree "$base"
git apply --cached "$patch"
actual=$(git write-tree)
[[ "$actual" == "$expected" ]] || { echo "Patch verification failed" >&2; exit 1; }
mv "$patch" "$destination"
