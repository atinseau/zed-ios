#!/bin/bash
# Compare the compiled iOS icon, and optionally the icon drawn by SpringBoard,
# with the desktop artwork so the iPhone icon stays identical to Zed on macOS.
set -euo pipefail
unset CDPATH
source "$(dirname "$0")/env.sh"
# Optional full-resolution screenshot of a Duo home screen showing Zed.
# Arguments 2 and 3 allow the icon to be located elsewhere on the grid.
if [[ $# != 0 && $# != 1 && $# != 3 ]]; then
    echo "Usage: $0 [home.png [left top]]" >&2
    exit 2
fi
icons=()
packages=("$ARTIFACTS/build/Zed.app" "$ARTIFACTS/build/iphoneos/Zed.app")
if [[ -n ${ZED_SIM_ICON_APP:-} ]]; then
    packages=("$ZED_SIM_ICON_APP")
fi
for package in "${packages[@]}"; do
    test -s "$package/Assets.car"
    test "$(plutil -extract CFBundleIcons.CFBundlePrimaryIcon.CFBundleIconName raw "$package/Info.plist")" = AppIcon
    icons+=("$package/AppIcon60x60@2x.png")
done
xcrun swift - "$ZED/crates/zed/resources/app-icon@2x.png" "${#icons[@]}" "${icons[@]}" "$@" <<'SWIFT'
import AppKit
import Foundation

func load(_ path: String) -> NSBitmapImageRep? {
    guard let data = try? Data(contentsOf: URL(fileURLWithPath: path)) else { return nil }
    return NSBitmapImageRep(data: data)
}

// The desktop PNG surrounds its opaque tile with transparent padding and a shadow.
let desktop = load(CommandLine.arguments[1])!
var tileLeft = desktop.pixelsWide, tileTop = desktop.pixelsHigh, tileRight = -1, tileBottom = -1
for y in 0..<desktop.pixelsHigh {
    for x in 0..<desktop.pixelsWide where desktop.colorAt(x: x, y: y)!.alphaComponent > 0.99 {
        tileLeft = min(tileLeft, x)
        tileTop = min(tileTop, y)
        tileRight = max(tileRight, x)
        tileBottom = max(tileBottom, y)
    }
}
let tile = desktop.cgImage!.cropping(to: CGRect(x: tileLeft, y: tileTop,
    width: tileRight - tileLeft + 1, height: tileBottom - tileTop + 1))!

// Scale the desktop tile to the size of the icon being checked.
func reference(_ size: Int) -> NSBitmapImageRep {
    let context = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: 0,
        space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    context.interpolationQuality = .high
    context.draw(tile, in: CGRect(x: 0, y: 0, width: size, height: size))
    return NSBitmapImageRep(cgImage: context.makeImage()!)
}

func rgb(_ image: NSBitmapImageRep, _ x: Int, _ y: Int) -> (Double, Double, Double) {
    let c = image.colorAt(x: x, y: y)!.usingColorSpace(.sRGB)!
    return (c.redComponent, c.greenComponent, c.blueComponent)
}

// Compare the two images away from the rounded corners, where the iOS mask
// and the desktop tile differ slightly and the wallpaper shows through.
// Return the mean colour difference and the bounds of the white mark.
func compare(_ image: NSBitmapImageRep, left x0: Int, top y0: Int, size: Int) -> (Double, [Int], [Int]) {
    let expected = reference(size)
    let corner = size * 23 / 100, border = max(2, size / 60)
    var total = 0.0, samples = 0
    var mark = [size, size, -1, -1], wanted = [size, size, -1, -1]
    func extend(_ bounds: inout [Int], _ x: Int, _ y: Int) {
        bounds = [min(bounds[0], x), min(bounds[1], y), max(bounds[2], x), max(bounds[3], y)]
    }
    for y in border..<(size - border) {
        for x in border..<(size - border) {
            if min(x, size - 1 - x) < corner && min(y, size - 1 - y) < corner { continue }
            let actual = rgb(image, x0 + x, y0 + y), target = rgb(expected, x, y)
            total += (abs(actual.0 - target.0) + abs(actual.1 - target.1) + abs(actual.2 - target.2)) / 3
            samples += 1
            if min(actual.0, actual.1, actual.2) > 0.7 { extend(&mark, x, y) }
            if min(target.0, target.1, target.2) > 0.7 { extend(&wanted, x, y) }
        }
    }
    return (total / Double(samples), mark, wanted)
}

let count = Int(CommandLine.arguments[2])!
let args = Array(CommandLine.arguments.dropFirst(3))
for name in args.prefix(count) {
    let icon = load(name)!
    precondition(icon.pixelsWide == 120 && icon.pixelsHigh == 120)
    let (difference, mark, wanted) = compare(icon, left: 0, top: 0, size: 120)
    guard difference < 0.03, zip(mark, wanted).allSatisfy({ abs($0 - $1) <= 1 }) else {
        print("Compiled icon differs from the desktop icon · \(name) · mark \(mark) instead of \(wanted) · difference \(difference)")
        exit(1)
    }
    print("ZED_ICON_OK \(name) · desktop artwork · mark \(mark) on 120×120 · mean difference \(String(format: "%.4f", difference))")
}

if args.count > count {
    let size = 180
    guard let home = load(args[count]), home.pixelsWide >= size, home.pixelsHigh >= size else {
        print("Invalid Duo screenshot")
        exit(1)
    }
    // Known positions of the first home screen slot on the Duo grids.
    var origins: [(Int, Int)]
    switch (home.pixelsWide, home.pixelsHigh) {
    case (1398, 2034): origins = [(81, 162)]
    case (2007, 2853): origins = [(437, 246)]
    case (2853, 2007): origins = [(1378, 162), (1410, 162)]
    default: origins = []
    }
    if args.count == count + 3 {
        origins = [(Int(args[count + 1])!, Int(args[count + 2])!)]
    }
    origins = origins.filter { (0...home.pixelsWide - size).contains($0.0) && (0...home.pixelsHigh - size).contains($0.1) }
    let results = origins.map { (origin: $0, result: compare(home, left: $0.0, top: $0.1, size: size)) }
    guard let best = results.min(by: { $0.result.0 < $1.result.0 }) else {
        print("Expected a native Duo home screen in folded or open mode")
        exit(1)
    }
    let (difference, mark, wanted) = best.result
    let detail = "mark \(mark) on 180×180 · desktop mark \(wanted) · mean difference \(String(format: "%.4f", difference)) · origin \(best.origin.0),\(best.origin.1)"
    guard difference < 0.05, zip(mark, wanted).allSatisfy({ abs($0 - $1) <= 2 }) else {
        print("Unexpected installed icon · \(detail)")
        exit(1)
    }
    print("ZED_DUO_ICON_OK \(detail)")
}
SWIFT
