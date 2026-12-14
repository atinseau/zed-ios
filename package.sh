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
# Let iOS provide the mask and material. The desktop PNG already contains
# rounded corners, a shadow and transparent padding, which creates a second tile.
catalog="$stage/AppIcon.icon"
mkdir -p "$app" "$catalog/Assets"
cp zed/crates/zed_ios/AppIcon.svg "$catalog/Assets/Zed.svg"
cat > "$catalog/icon.json" <<'JSON'
{
  "fill": {"automatic-gradient": "extended-srgb:0.06500,0.07100,0.08500,1.00000"},
  "groups": [{
    "layers": [{
      "image-name": "Zed.svg",
      "name": "Zed",
      "fill": {"solid": "extended-srgb:1.00000,1.00000,1.00000,1.00000"},
      "glass": false,
      "position": {"scale": 10.31, "translation-in-points": [0, 0]}
    }],
    "shadow": {"kind": "neutral", "opacity": 0.05},
    "translucency": {"enabled": false, "value": 0.5}
  }],
  "supported-platforms": {"squares": ["iOS"]}
}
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
