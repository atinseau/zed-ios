#!/bin/bash
# Inspect actual actool renditions. The app mark must fill the tile without
# the transparent outer frame of the desktop icon.
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
icons=()
for package in build/Zed.app build/iphoneos/Zed.app; do
    test -s "$package/Assets.car"
    test "$(plutil -extract CFBundleIcons.CFBundlePrimaryIcon.CFBundleIconName raw "$package/Info.plist")" = AppIcon
    icons+=("$package/AppIcon60x60@2x.png")
done
xcrun swift - "${icons[@]}" <<'SWIFT'
import AppKit
import Foundation

for name in CommandLine.arguments.dropFirst() {
    guard let icon = NSBitmapImageRep(data: try Data(contentsOf: URL(fileURLWithPath: name))) else { fatalError(name) }
    let size = icon.pixelsWide
    precondition(size == 120 && icon.pixelsHigh == size)
    var left = size, right = 0, top = size, bottom = 0
    for y in 0..<size {
        for x in 0..<size {
            let color = icon.colorAt(x: x, y: y)!.usingColorSpace(.sRGB)!
            if x == 60 || y == 60 {
                precondition(color.alphaComponent > 0.99, "Unexpected transparent rim")
            }
            if color.alphaComponent > 0.99 && min(color.redComponent, color.greenComponent, color.blueComponent) > 0.92 {
                left = min(left,x)
                right = max(right,x)
                top = min(top,y)
                bottom = max(bottom,y)
            }
        }
    }
    let width = right - left + 1, height = bottom - top + 1
    precondition((82...94).contains(width) && abs(width-height) <= 2, "Unexpected mark bounds")
    precondition(abs(left+right-size+1) <= 2 && abs(top+bottom-size+1) <= 2, "Off-centre logo")
    print("ZED_ICON_OK \(name) · \(width)×\(height) on \(size)×\(size) · solid edges")
}
SWIFT
