#!/bin/bash
# Keep the executable outside the scripts checkout. In dev mode Zed resolves
# assets from the first Git root beside the binary, then the current directory.
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./env.sh
cd zed
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
cargo test --locked -j 7 -p editor --lib --no-run --message-format=json-render-diagnostics >"$scratch/build.jsonl"
exe=$(uv run --managed-python - "$scratch/build.jsonl" <<'PY'
import json
import sys
rows = (json.loads(line) for line in open(sys.argv[1]))
exe, = [event['executable'] for event in rows
        if event.get('reason') == 'compiler-artifact' and event['target']['name'] == 'editor'
        and event.get('executable') and event['profile']['test']]
print(exe)
PY
)
cp -c "$exe" "$scratch/editor" || cp "$exe" "$scratch/editor"
"$scratch/editor" test_duo_palette_reference test_select_all_matches test_manipulate_immutable_lines test_manipulate_text test_ios_
