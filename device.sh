#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ${SKIP_BUILD:-0} != 1 ]]; then ./release.sh --locked; fi
./package.sh iphoneos
