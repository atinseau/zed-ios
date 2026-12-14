#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./qa-device.sh
if [[ $# != 0 && ( $# != 1 || $1 != qa.id ) ]]; then
    echo "Usage: ./smoke.sh [qa.id]" >&2
    exit 1
fi
device=$(qa_device)
app="$PWD/build/Zed.app"
mkdir -p logs
log="$PWD/logs/test-$device.log"
: > "$log"
codesign --verify --strict "$app"
xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" "$app"
SIMCTL_CHILD_ZED_IOS_SMOKE=1 SIMCTL_CHILD_RUST_BACKTRACE=1 \
    xcrun simctl launch --console --terminate-running-process "$device" org.local.zed.ios >"$log" 2>&1 &
console_pid=$!
trap 'if kill -0 "$console_pid" 2>/dev/null; then xcrun simctl terminate "$device" org.local.zed.ios; fi' EXIT
# The full paired run also starts three language servers and a local model.
for ((i=0;i<720;i++)); do
    if grep -Eq '^ZED_IOS_WINDOW_OK|^Smoke failed:' "$log"; then break; fi
    if ! kill -0 "$console_pid" 2>/dev/null; then break; fi
    sleep 0.25
done
sleep 2
cat "$log"
grep -q '^ZED_IOS_WINDOW_OK' "$log"
grep -q '^ZED_IOS_EDIT_UNDO_OK' "$log"
grep -q "^ZED_IOS_COMMANDS_OK" "$log"
grep -q "^ZED_IOS_PALETTE_OK" "$log"
grep -q "^ZED_IOS_AGENT_OK" "$log"
grep -q "^ZED_IOS_AGENT_MULTI_OK" "$log"
grep -q "^ZED_IOS_AGENT_TOUCH_OK" "$log"
grep -q "^ZED_IOS_THREADS_OK" "$log"
grep -q "^ZED_IOS_PANES_OK" "$log"
grep -q "^ZED_IOS_TABS_OK" "$log"
grep -q "^ZED_IOS_TABS_GROUP_OK" "$log"
if [[ -n ${SIMCTL_CHILD_ZED_DUO_TEST_AGENT:-} ]]; then
    grep -q '^ZED_IOS_STREAM_OK' "$log"
    grep -q '^ZED_IOS_TOOLS_OK' "$log"
    grep -q '^ZED_IOS_TOOLS_EDIT_OK' "$log"
    grep -q '^ZED_IOS_AGENT_SEARCH_OK' "$log"
    if [[ -n ${SIMCTL_CHILD_ZED_IOS_MODEL_PORT:-} ]]; then
        grep -q '^ZED_IOS_TOOLS_MODEL_OK' "$log"
        grep -q '^ZED_IOS_AGENT_SEARCH_MODEL_OK' "$log"
    fi
fi
grep -q "^ZED_IOS_PROJECT_SEARCH_OK local" "$log"
grep -q "^ZED_IOS_PROJECT_TOUCH_OK" "$log"
grep -q "^ZED_IOS_SYMBOLS_OK" "$log"
grep -q "^ZED_IOS_SAVE_ALL_OK" "$log"
grep -q "^ZED_IOS_WORD_COMPLETION_OK" "$log"
grep -q "^ZED_MARKET_SNIPPET_FIXTURES_OK" "$log"
grep -q "^ZED_IOS_SNIPPET_OK" "$log"
grep -q "^ZED_IOS_FINDER_OK" "$log"
grep -q "^ZED_IOS_HISTORY_OK" "$log"
grep -q "^ZED_IOS_PROJECT_REPLACE_OK" "$log"
if [[ -n ${SIMCTL_CHILD_ZED_IOS_MODEL_PORT:-} ]]; then
    grep -q '^ZED_IOS_AGENT_CHAT_OK' "$log"
    grep -q '^ZED_IOS_AGENT_MODEL_OK' "$log"
    grep -q "^ZED_IOS_AGENT_MULTI_MODEL_OK" "$log"
fi
grep -q "^ZED_IOS_GIT_LOCAL_OK" "$log"
grep -q "^ZED_IOS_GIT_TOUCH_OK" "$log"
grep -q "^ZED_IOS_GIT_BLOCKS_OK local" "$log"
grep -q "^ZED_IOS_GIT_INDEX_OK local" "$log"
grep -q "^ZED_IOS_GIT_INDEX_TOUCH_OK" "$log"
grep -q "^ZED_IOS_GIT_HISTORY_OK local" "$log"
grep -q "^ZED_IOS_BRANCH_OK local" "$log"
grep -q "^ZED_IOS_BRANCH_TOUCH_OK" "$log"
grep -q "^ZED_IOS_BLAME_OK local" "$log"
grep -q "^ZED_IOS_BLAME_TOUCH_OK" "$log"
grep -q "^ZED_IOS_GIT_LOG_TOUCH_OK" "$log"
grep -q "^ZED_GIT_COMPARE_OK local" "$log"
grep -q "^ZED_GIT_DOCUMENTS_OK local" "$log"
grep -q "^ZED_GIT_MODIFIED_READ_OK local" "$log"
for action in OpenFileAtHead ViewFile; do
    grep -q "^ZED_GIT_FILE_OK local · $action · touch · same buffer" "$log"
done
grep -q "^ZED_IOS_LOCAL_OK" "$log"
grep -q "^ZED_IOS_LANGUAGES_OK" "$log"
if [[ -n ${SIMCTL_CHILD_ZED_IOS_SSH_TEST:-} ]]; then
    grep -q "^ZED_IOS_GIT_MAC_OK" "$log"
    grep -q "^ZED_GIT_MODIFIED_READ_OK SSH" "$log"
    grep -q "^ZED_IOS_GIT_BLOCKS_OK SSH" "$log"
    grep -q "^ZED_IOS_GIT_INDEX_OK SSH" "$log"
    grep -q "^ZED_IOS_GIT_HISTORY_OK SSH" "$log"
    if [[ -n ${SIMCTL_CHILD_ZED_DUO_TEST_GIT:-} ]]; then
        grep -q "^ZED_IOS_SYNC_OK local" "$log"
        grep -q "^ZED_IOS_SYNC_OK SSH" "$log"
        grep -q "^ZED_IOS_SYNC_TOUCH_OK" "$log"
        grep -q "^ZED_IOS_CLONE_TOUCH_OK" "$log"
    fi
    grep -q "^ZED_IOS_BRANCH_OK SSH" "$log"
    grep -q "^ZED_IOS_BLAME_OK SSH" "$log"
    grep -q "^ZED_IOS_PROJECT_SEARCH_OK SSH" "$log"
    grep -q "^ZED_IOS_PROJECT_REPLACE_SSH_OK" "$log"
    grep -q "^ZED_IOS_TYPESCRIPT_OK" "$log"
    grep -q "^ZED_IOS_RUST_OK" "$log"
    grep -q "^ZED_IOS_DIAGNOSTICS_OK" "$log"
    grep -q "^ZED_IOS_COMPLETION_OK" "$log"
    grep -q "^ZED_IOS_SAVE_ALL_SSH_OK" "$log"
    grep -q "^ZED_IOS_RENAME_OK" "$log"
    grep -q "^ZED_IOS_LSP_OK" "$log"
    grep -q "^ZED_IOS_SYMBOLS_SSH_OK" "$log"
    grep -q "^ZED_IOS_FINDER_SSH_OK" "$log"
    grep -q "^ZED_IOS_SSH_OK" "$log"
    grep -q "^ZED_IOS_THREAD_SSH_OK" "$log"
    grep -q "^ZED_IOS_TOOLS_SSH_OK" "$log"
    grep -q "^ZED_IOS_AGENT_SEARCH_SSH_OK" "$log"
fi
if grep -E 'panicked|failed:' "$log"; then exit 1; fi
kill -0 "$console_pid"
echo "OK — Zed iOS ($device)"
