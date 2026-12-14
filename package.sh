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
# Use the desktop artwork so the iPhone icon matches Zed on macOS. The desktop
# PNG places its opaque tile inside transparent padding and a shadow. Keep only
# that tile and let iOS apply its own rounded mask.
catalog="$stage/Assets.xcassets"
mkdir -p "$app" "$catalog/AppIcon.appiconset"
xcrun swift - zed/crates/zed/resources/app-icon@2x.png "$catalog/AppIcon.appiconset/AppIcon.png" <<'SWIFT'
import AppKit

let source = NSBitmapImageRep(data: try Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1])))!
// Work in pixels even when the PNG declares a 144 dpi resolution.
source.size = NSSize(width: source.pixelsWide, height: source.pixelsHigh)
var left = source.pixelsWide, top = source.pixelsHigh, right = -1, bottom = -1
for y in 0..<source.pixelsHigh {
    for x in 0..<source.pixelsWide where source.colorAt(x: x, y: y)!.alphaComponent > 0.99 {
        left = min(left, x)
        top = min(top, y)
        right = max(right, x)
        bottom = max(bottom, y)
    }
}
let side = right - left + 1
precondition(side > 0 && side == bottom - top + 1, "The desktop icon tile must be square")
// The rounded corners of the desktop tile are transparent. Fill them with the
// colour of the tile edge because App Store icons cannot contain transparency.
let edge = source.colorAt(x: left, y: (top + bottom) / 2)!.cgColor
let tile = source.cgImage!.cropping(to: CGRect(x: left, y: top, width: side, height: side))!
// An RGB context without alpha yields the opaque PNG required for app icons.
let context = CGContext(data: nil, width: 1024, height: 1024, bitsPerComponent: 8, bytesPerRow: 0,
    space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
context.interpolationQuality = .high
context.setFillColor(edge)
context.fill(CGRect(x: 0, y: 0, width: 1024, height: 1024))
context.draw(tile, in: CGRect(x: 0, y: 0, width: 1024, height: 1024))
let destination = CGImageDestinationCreateWithURL(URL(fileURLWithPath: CommandLine.arguments[2]) as CFURL,
    "public.png" as CFString, 1, nil)!
CGImageDestinationAddImage(destination, context.makeImage()!, nil)
precondition(CGImageDestinationFinalize(destination), "Could not write the app icon")
SWIFT
cat > "$catalog/AppIcon.appiconset/Contents.json" <<'JSON'
{
  "images": [{"filename": "AppIcon.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}],
  "info": {"author": "xcode", "version": 1}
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
