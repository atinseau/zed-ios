#!/bin/bash
# Exercise launcher and source scripts in isolated, local fixtures.
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source_dir=$PWD
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
cd "$fixture"
mkdir zed
git -C zed init -q
git -C zed config user.name Fixture
git -C zed config user.email fixture@example.test
echo base > zed/README.md
git -C zed add README.md
git -C zed commit -qm base
base=$(git -C zed rev-parse HEAD)
sed "s/07bdb60c87f89c437caf2064da241397e8ed1c3a/$base/g" "$source_dir/export-patch.sh" > export-patch.sh
mkdir -p zed/crates/zed_ios/html
echo committed > zed/crates/zed_ios/html/service.js
git -C zed add crates/zed_ios/html/service.js
git -C zed commit -qm port
mkdir other
git clone -q --local zed other/zed
echo unrelated > other/zed/crates/zed_ios/html/service.js
CDPATH="$fixture/other" bash export-patch.sh
[[ ! -e other/zed-ios.patch ]] || exit 1
git -C zed diff --binary "$base" HEAD | cmp - zed-ios.patch
echo pending >> zed/README.md
echo new > zed/crates/zed_ios/test.rs
bash export-patch.sh
grep -qx '+pending' zed-ios.patch
grep -qx '+new' zed-ios.patch
git -C zed diff --cached --exit-code
cp zed-ios.patch expected
bash export-patch.sh
cmp expected zed-ios.patch
echo 'invalid whitespace ' >> zed/README.md
if bash export-patch.sh >/dev/null 2>&1; then exit 1; fi
cmp expected zed-ios.patch

mkdir bin
export PATH="$PWD/bin:$PATH"
cp "$source_dir"/{dev,desktop,release,env}.sh .
echo 'return 19' > bin/env.sh
cat > bin/cargo <<'STUB'
#!/bin/bash
pwd > "$ROOT/cargo-directory"
mkdir -p "$CARGO_TARGET_DIR/release-fast"
printf 'paired helper\n' > "$CARGO_TARGET_DIR/release-fast/zed_ios"
STUB
chmod +x bin/cargo
for script in dev.sh desktop.sh release.sh; do
    : > cargo-directory
    CDPATH="$fixture/other" bash "$script"
    [[ $(cat cargo-directory) == "$fixture/zed" ]] || exit 1
done
grep -qx "paired helper" build/zed-git

primary_id=AAAAAAAA-1111-2222-3333-444444444444
qa_id=BBBBBBBB-1111-2222-3333-444444444444
echo "$primary_id" > duo.id
cp "$source_dir/run.sh" .
printf '#!/bin/bash\nexit 0\n' > package.sh
printf '#!/bin/bash\nexit 1\n' > bin/uv
printf '#!/bin/bash\necho /missing\n' > bin/xcode-select
printf '#!/bin/bash\necho "$*" >> calls\n' > bin/xcrun
chmod +x package.sh bin/*
SKIP_BUILD=1 bash run.sh 2> warning
grep -q 'Import SSH' warning
grep -qx "simctl launch --terminate-running-process $primary_id org.local.zed.ios" calls

# Start after the tool and simulator setup. Never clone or fetch in this fixture.
mkdir retry
(
    cd retry
    git clone -q --local ../zed zed
    git -C zed checkout -q --detach "$base"
    sed -n '/^base=/,$p' "$source_dir/setup.sh" | sed "s/07bdb60c87f89c437caf2064da241397e8ed1c3a/$base/g" > setup.sh
    printf '#!/bin/bash\nexit 0\n' > ../bin/npm
    chmod +x ../bin/npm
    : > zed-ios.patch
    if bash -eu setup.sh 2>/dev/null; then exit 1; fi
    cp ../expected zed-ios.patch
    echo personal > zed/local
    if bash -eu setup.sh 2>/dev/null; then exit 1; fi
    [[ ! -e zed/crates && $(cat zed/local) == personal ]] || exit 1
    mv zed/local .
    bash -eu setup.sh
    grep -qx committed zed/crates/zed_ios/html/service.js
    echo local > zed/crates/zed_ios/Cargo.toml
    bash -eu setup.sh
    grep -qx local zed/crates/zed_ios/Cargo.toml
)

# Exercise staging and SDK metadata without building or signing an app.
cat > bin/xcrun <<'STUB'
#!/bin/bash
[[ "$*" == "--sdk iphoneos --show-sdk-version" ]] || exit 1
echo "$sdk"
exit "${status_code:-0}"
STUB
mkdir -p build/iphoneos/Zed.app
echo stale > build/iphoneos/Zed.app/obsolete.txt
{
    sed '/^cp zed/,$d' "$source_dir/package.sh"
    cat <<'STUB'
plutil -create xml1 "$app/Info.plist"
STUB
    sed -n '/^device_platform=/,/^plutil -insert DTSDKName/p' "$source_dir/package.sh"
    sed -n '/^if .*destination/,$p' "$source_dir/package.sh"
} > stage.sh
if sdk=27.2 status_code=14 bash stage.sh iphoneos; then exit 1; fi
[[ -e build/iphoneos/Zed.app/obsolete.txt ]] || exit 1
for sdk in '' '27.bad'; do
    if sdk="$sdk" bash stage.sh iphoneos 2> warning; then exit 1; fi
    [[ -e build/iphoneos/Zed.app/obsolete.txt ]] || exit 1
done
sdk=27.2 bash stage.sh iphoneos
[[ ! -e build/iphoneos/Zed.app/obsolete.txt ]] || exit 1
[[ $(plutil -extract DTSDKName raw build/iphoneos/Zed.app/Info.plist) == iphoneos27.2 ]] || exit 1

stage="$fixture/Mac d'essai"
mkdir -p "$stage/Zed.app"
plutil -create xml1 "$stage/icon.plist"
plutil -insert test -string merged "$stage/icon.plist"
plutil -create xml1 "$stage/Zed.app/Info.plist"
grep 'PlistBuddy' "$source_dir/package.sh" > merge.sh
stage="$stage" bash merge.sh
[[ $(plutil -extract test raw "$stage/Zed.app/Info.plist") == merged ]] || exit 1

cp "$source_dir"/{market-test,smoke,qa,qa-device}.sh .
cat > bin/codesign <<'STUB'
#!/bin/bash
echo codesign >> calls
[[ $scenario == success ]]
STUB
chmod +x bin/codesign
cat > bin/xcrun <<'STUB'
#!/bin/bash
echo "$*" >> calls
case "$2" in
    launch)
        echo "$$" > console.pid
        echo ZED_MARKET_SNIPPET_FIXTURES_OK
        printf 'ZED_IOS_%s_OK\n' COMMANDS LANGUAGES EDIT_UNDO LOCAL GIT_LOCAL GIT_TOUCH AGENT AGENT_MULTI AGENT_TOUCH THREADS PANES TABS TABS_GROUP PROJECT_TOUCH PROJECT_REPLACE FINDER SYMBOLS HISTORY SAVE_ALL WORD_COMPLETION SNIPPET WINDOW
        echo ZED_IOS_GIT_BLOCKS_OK local
        echo ZED_IOS_GIT_INDEX_OK local
        echo ZED_IOS_GIT_INDEX_TOUCH_OK
        echo ZED_IOS_GIT_HISTORY_OK local
        echo ZED_IOS_BRANCH_OK local
        if [[ -z ${NO_BRANCH_TOUCH:-} ]]; then echo ZED_IOS_BRANCH_TOUCH_OK; fi
        echo ZED_IOS_BLAME_OK local
        if [[ -z ${NO_BLAME_TOUCH:-} ]]; then echo ZED_IOS_BLAME_TOUCH_OK; fi
        echo ZED_GIT_MODIFIED_READ_OK local
        if [[ -z ${NO_DOCUMENTS:-} ]]; then echo ZED_GIT_DOCUMENTS_OK local; fi
        for action in OpenFileAtHead ViewFile; do echo "ZED_GIT_FILE_OK local · $action · touch · same buffer"; done
        if [[ -z ${NO_COMPARE_TOUCH:-} ]]; then echo ZED_GIT_COMPARE_OK local; fi
        if [[ -z ${NO_HISTORY_TOUCH:-} ]]; then echo ZED_IOS_GIT_LOG_TOUCH_OK; fi
        echo ZED_IOS_PROJECT_SEARCH_OK local
        if [[ -z ${NO_PALETTE:-} ]]; then echo ZED_IOS_PALETTE_OK; fi
        exec /bin/sleep 15
        ;;
    terminate) kill "$(cat console.pid)" ;;
esac
STUB
: > calls
if scenario=invalid bash smoke.sh 2> warning; then exit 1; fi
[[ ! -s calls ]] || exit 1
for invalid in '' "$primary_id" aaaaaaaa-1111-2222-3333-444444444444 booted; do
    echo "$invalid" > qa.id
    for script in smoke.sh qa.sh market-test.sh; do
        if scenario=invalid bash "$script" 2> warning; then exit 1; fi
        [[ ! -s calls ]] || exit 1
    done
done
echo "$qa_id" > qa.id
if scenario=invalid bash smoke.sh duo.id 2> warning; then exit 1; fi
mv duo.id primary.id
if scenario=invalid bash smoke.sh 2> warning; then exit 1; fi
: > duo.id
if scenario=invalid bash smoke.sh 2> warning; then exit 1; fi
mv primary.id duo.id
[[ ! -s calls ]] || exit 1
if NO_PALETTE=1 scenario=success bash smoke.sh >/dev/null 2> warning; then exit 1; fi
if NO_DOCUMENTS=1 scenario=success bash smoke.sh >/dev/null 2> warning; then exit 1; fi
if NO_COMPARE_TOUCH=1 scenario=success bash smoke.sh >/dev/null 2> warning; then exit 1; fi
if NO_HISTORY_TOUCH=1 scenario=success bash smoke.sh >/dev/null 2> warning; then exit 1; fi
if NO_BRANCH_TOUCH=1 scenario=success bash smoke.sh >/dev/null 2> warning; then exit 1; fi
if NO_BLAME_TOUCH=1 scenario=success bash smoke.sh >/dev/null 2> warning; then exit 1; fi
for selector in '' qa.id; do
    : > calls
    scenario=success bash smoke.sh ${selector:+"$selector"} >/dev/null 2> warning
    grep -qx "simctl bootstatus $qa_id -b" calls
    grep -qx "simctl install $qa_id $fixture/build/Zed.app" calls
    grep -qx "simctl launch --console --terminate-running-process $qa_id org.local.zed.ios" calls
    grep -qx "simctl terminate $qa_id org.local.zed.ios" calls
    if grep -q "$primary_id" calls; then exit 1; fi
done

cat > bin/xcrun <<'STUB'
#!/bin/bash
case "$2" in
    create) echo "$qa_id" ;;
    launch)
        case "$SIMCTL_CHILD_ZED_IOS_MARKET_CHECK" in
            install) marker=INSTALL; if [[ "$scenario" != missing-touch ]]; then echo ZED_MARKET_TOUCH_OK; fi ;;
            verify) marker=RESTART ;;
            remove-test) marker=REMOVE ;;
            disable-test) marker=DISABLE ;;
            enable-test) marker=ENABLE ;;
        esac
        if [[ "$scenario" == wrong ]]; then marker=INSTALL; fi
        if [[ "$scenario" != missing-snippets ]]; then echo ZED_MARKET_SNIPPETS_OK; fi
        echo "ZED_MARKET_${marker}_OK"
        if [[ "$scenario" == panic ]]; then echo "thread panicked"; fi
        if [[ "$scenario" == failure ]]; then echo "MARKET_FAILED"; fi
        ;;
esac
STUB
for scenario in wrong panic failure missing-snippets missing-touch; do
    if scenario="$scenario" bash market-test.sh >/dev/null 2>&1; then exit 1; fi
done
rm qa.id
qa_id="$qa_id" scenario=success bash market-test.sh >/dev/null
grep -qx "$qa_id" qa.id

cat > bin/xcrun <<'STUB'
#!/bin/bash
echo "$2" >> calls
if [[ "$2" == get_app_container ]]; then
    if [[ "$scenario" == empty_container ]]; then exit 0; fi
    echo "$PWD/container"
    if [[ "$scenario" == failed_lookup ]]; then exit 1; fi
fi
STUB
printf '#!/bin/bash\nexit 0\n' > bin/sleep
cat > mac-ssh.sh <<'STUB'
#!/bin/bash
echo host >> calls
if [[ "$scenario" == stopped ]]; then exit 1; fi
if [[ "$scenario" == ready ]]; then echo "SFTP 127.0.0.1 1234"; fi
exec /bin/sleep 10
STUB
printf '#!/bin/bash\necho smoke >> calls\n' > smoke.sh
printf '#!/bin/bash\necho tests >> calls\n' > bin/uv
chmod +x bin/sleep mac-ssh.sh smoke.sh
: > calls
rm duo.id
if scenario=ready bash qa.sh 2> warning; then exit 1; fi
for primary in '' "$qa_id"; do
    echo "$primary" > duo.id
    if scenario=ready bash qa.sh 2> warning; then exit 1; fi
done
echo "$primary_id" > duo.id
echo > qa.id
if scenario=ready bash qa.sh 2> warning; then exit 1; fi
[[ ! -s calls ]] || exit 1
echo "$qa_id" > qa.id
if scenario=empty_container bash qa.sh 2> warning; then exit 1; fi
grep -q 'conteneur' warning
key="container/Library/Application Support/Zed/id_ed25519.pub"
mkdir -p "$(dirname "$key")"
touch "$key"
if scenario=ready bash qa.sh 2> warning; then exit 1; fi
grep -q 'id_ed25519.pub' warning
if grep -Eq '^(host|smoke|tests)$' calls; then exit 1; fi

echo public > "$key"
if scenario=failed_lookup bash qa.sh 2> warning; then exit 1; fi
if grep -qx host calls; then exit 1; fi
for scenario in stopped timeout; do
    : > calls
    echo 'SFTP 127.0.0.1 4321' > logs/qa-host.log
    if scenario="$scenario" bash qa.sh 2> warning; then exit 1; fi
    grep -q 'SFTP' warning
    grep -qx host calls
    if grep -Eq '^(smoke|tests)$' calls; then exit 1; fi
done
scenario=ready bash qa.sh
grep -qx smoke calls
grep -qx tests calls

mkdir private
(
    cd private
    git init -q
    cp "$source_dir/.gitignore" .
    mkdir build mac-project logs captures .venv .cargo target zed
    touch build/Zed-Duo-Development.ipa mac-project/persistent.rs logs/qa.log duo.id qa.id \
        mac.json imported.json captures/screen.png .venv/test .cargo/test target/test zed/test
    git add .gitignore
    [[ -z "$(git ls-files --others --exclude-standard)" ]] || exit 1
    touch source.sh
    [[ "$(git ls-files --others --exclude-standard)" == source.sh ]] || exit 1
)

(
    export CARGO_HOME=unchanged
    cd() { return 1; }
    if source ./env.sh; then exit 1; fi
    [[ "$CARGO_HOME" == unchanged ]] || exit 1
)
