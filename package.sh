#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./env.sh
platform=${1:-iphonesimulator}
if [[ "$platform" == iphoneos ]]; then
    target=aarch64-apple-ios
    output="$ROOT/build/iphoneos"
else
    target=aarch64-apple-ios-sim
    output="$ROOT/build"
fi
binary="$ROOT/target/$target/release-fast/zed_ios"
if [[ "${MODE:-}" == debug && "$platform" == iphonesimulator ]]; then
    binary="$ROOT/target-dev/$target/debug/zed_ios"
fi
mkdir -p "$output" logs
stage=$(mktemp -d "$output/.package.XXXXXXXX")
destination="$output/Zed.app"
cleanup() {
    if [[ -e "$stage/previous" && ! -e "$destination" ]]; then
        mv "$stage/previous" "$destination" || return 1
    fi
    rm -rf "$stage"
}
trap cleanup EXIT
app="$stage/Zed.app"
catalog="$stage/Icons.xcassets"
mkdir -p "$app" "$catalog/AppIcon.appiconset"
cp zed/crates/zed/resources/app-icon@2x.png "$catalog/AppIcon.appiconset/Zed.png"
cat > "$catalog/AppIcon.appiconset/Contents.json" <<'JSON'
{"images":[{"filename":"Zed.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"version":1,"author":"xcode"}}
JSON
partial="$stage/icon.plist"
xcrun actool "$catalog" --compile "$app" --app-icon AppIcon --output-partial-info-plist "$partial" --platform "$platform" --minimum-deployment-target 17.0 --target-device iphone --output-format human-readable-text > "logs/icon-$platform.log"
cp zed/crates/zed_ios/Info.plist "$app/"
(cd "$stage" && /usr/libexec/PlistBuddy -c 'Merge icon.plist' Zed.app/Info.plist)
device_platform=iPhoneOS
if [[ "$platform" == iphonesimulator ]]; then device_platform=iPhoneSimulator; fi
plutil -insert CFBundleSupportedPlatforms -json "[\"$device_platform\"]" "$app/Info.plist"
plutil -insert UIDeviceFamily -json '[1]' "$app/Info.plist"
plutil -insert LSRequiresIPhoneOS -bool true "$app/Info.plist"
plutil -insert DTPlatformName -string "$platform" "$app/Info.plist"
sdk_version=$(xcrun --sdk "$platform" --show-sdk-version)
if [[ ! "$sdk_version" =~ ^[0-9]+(\.[0-9]+)+$ ]]; then
    echo "Version du SDK $platform invalide." >&2
    exit 1
fi
plutil -insert DTSDKName -string "$platform$sdk_version" "$app/Info.plist"
cp "$binary" "$app/zed_ios"
plutil -lint "$app/Info.plist"
if [[ "$platform" == iphonesimulator ]]; then
    codesign --force --sign - "$app"
    codesign --verify --strict "$app"
fi
xcrun vtool -show-build "$app/zed_ios"
if [[ -e "$destination" || -L "$destination" ]]; then
    mv "$destination" "$stage/previous"
fi
mv "$app" "$destination"
