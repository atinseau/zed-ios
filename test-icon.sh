#!/bin/bash
# Inspect actual actool renditions. The app mark must fill the tile without
# the transparent outer frame of the desktop icon.
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
# Optional full-resolution screenshot of a clean Duo home screen.
# Arguments 2 and 3 allow the icon to be located elsewhere on the grid.
if [[ $# != 0 && $# != 1 && $# != 3 ]]; then
    echo "Usage: $0 [home.png [left top]]" >&2
    exit 2
fi
icons=()
packages=(build/Zed.app build/iphoneos/Zed.app)
if [[ -n ${ZED_SIM_ICON_APP:-} ]]; then
    packages=("$ZED_SIM_ICON_APP")
fi
for package in "${packages[@]}"; do
    test -s "$package/Assets.car"
    test "$(plutil -extract CFBundleIcons.CFBundlePrimaryIcon.CFBundleIconName raw "$package/Info.plist")" = AppIcon
    icons+=("$package/AppIcon60x60@2x.png")
done
xcrun swift - "${#icons[@]}" "${icons[@]}" "$@" <<'SWIFT'
import AppKit
import Foundation

let count = Int(CommandLine.arguments[1])!
let args = Array(CommandLine.arguments.dropFirst(2))
for name in args.prefix(count) {
    guard let icon = NSBitmapImageRep(data: try Data(contentsOf: URL(fileURLWithPath: name))) else { fatalError(name) }
    let size = icon.pixelsWide
    precondition(size == 120 && icon.pixelsHigh == size)
    var left = size, right = 0, top = size, bottom = 0
    for y in 0..<size {
        for x in 0..<size {
            let color = icon.colorAt(x: x, y: y)!.usingColorSpace(.sRGB)!
            // Ignore the rounded corners of the system mask. The whole
            // central cross, including the edges, must be opaque.
            if (size / 4 ..< size * 3 / 4).contains(x) || (size / 4 ..< size * 3 / 4).contains(y) {
                precondition(color.alphaComponent > 0.99, "Unexpected transparent rim")
            }
            if color.alphaComponent > 0.99 && min(color.redComponent, color.greenComponent, color.blueComponent) > 0.92 {
                // The diagonal tips must stay inside the rounded system mask.
                for (dx, dy) in [(-2,-2),(-2,2),(2,-2),(2,2)] {
                    precondition((0..<size).contains(x+dx) && (0..<size).contains(y+dy), "Mark touches an edge")
                    precondition(icon.colorAt(x: x+dx, y: y+dy)!.alphaComponent > 0.99, "Mark meets the mask")
                }
                left = min(left,x)
                right = max(right,x)
                top = min(top,y)
                bottom = max(bottom,y)
            }
        }
    }
    let width = right - left + 1, height = bottom - top + 1
    precondition((113...116).contains(width) && (113...116).contains(height) && abs(width-height) <= 2, "Unexpected mark bounds")
    precondition(abs(left+right-size+1) <= 2 && abs(top+bottom-size+1) <= 2, "Off-centre logo")
    let margins = [left, top, size - 1 - right, size - 1 - bottom]
    precondition(margins.allSatisfy { (2...3).contains($0) }, "Logo too close to the mask or too small")
    print("ZED_ICON_OK \(name) · \(width)×\(height) on \(size)×\(size) · margins \(margins) · solid edges")
}

if args.count > count {
    let size = 180
    guard let data = try? Data(contentsOf: URL(fileURLWithPath: args[count])),
          let home = NSBitmapImageRep(data: data),
          let tile = NSBitmapImageRep(data: try Data(contentsOf: URL(fileURLWithPath: args[0]))),
          home.pixelsWide >= size, home.pixelsHigh >= size else {
        print("Invalid Duo screenshot")
        exit(1)
    }
    // A clean install places Zed on page two. The open landscape grid
    // displays both pages side by side, with Zed next to the hinge.
    // Align centres of pixels in the independently rasterized marks
    // (114 at 2× and 174 at 3×). Both are centred in their own tiles.
    func tilePixel(_ point: Int) -> Int {
        let doubledOffset = 2 * point + 1 - size
        return (tile.pixelsWide * 174 + doubledOffset * 114) / (2 * 174)
    }
    let origin: (Int, Int)
    switch (home.pixelsWide, home.pixelsHigh) {
    case (1398, 2034): origin = (81, 162)
    case (2007, 2853): origin = (437, 246)
    case (2853, 2007):
        // SpringBoard has two observed landscape grids. Select the one
        // matching the bundled glyph before checking the exact bounds.
        func differences(at left: Int) -> Int {
            var total = 0
            for y in stride(from: 0, to: size, by: 4) {
                for x in stride(from: 0, to: size, by: 4) {
                    if white(home, left+x, 162+y) != white(tile, tilePixel(x), tilePixel(y)) {
                        total += 1
                    }
                }
            }
            return total
        }
        origin = (differences(at: 1378) < differences(at: 1410) ? 1378 : 1410, 162)
    default:
        print("Expected a native Duo home screen in folded or open mode")
        exit(1)
    }
    guard let x0 = Int(args.count == count + 3 ? args[count + 1] : String(origin.0)),
          let y0 = Int(args.count == count + 3 ? args[count + 2] : String(origin.1)),
          (0...home.pixelsWide-size).contains(x0), (0...home.pixelsHigh-size).contains(y0) else {
        print("Expected a valid tile origin")
        exit(1)
    }
    func white(_ image: NSBitmapImageRep, _ x: Int, _ y: Int) -> Bool {
        let c = image.colorAt(x: x, y: y)!.usingColorSpace(.sRGB)!
        return c.alphaComponent > 0.99 && min(c.redComponent, c.greenComponent, c.blueComponent) > 0.92
    }
    // At 3× the rounded system mask differs slightly from the bundled
    // 2× mask. Exclude isolated wallpaper highlights from the bounds.
    // Count every mismatch, including those highlights, in the shape test.
    func hasStroke(_ x: Int, _ y: Int) -> Bool {
        for dx in [-1, 1] where (0..<size).contains(x+dx) && white(home, x0+x+dx, y0+y) {
            for dy in [-1, 1] where (0..<size).contains(y+dy) {
                if white(home, x0+x, y0+y+dy) && white(home, x0+x+dx, y0+y+dy) {
                    return true
                }
            }
        }
        return false
    }
    var left = size, right = 0, top = size, bottom = 0, mismatches = 0
    // Measure the nearest stroke to each corner. A centred glyph can
    // still graze the mask on the two bends or the two diagonal tips.
    var cornerInsets = Array(repeating: size, count: 4)
    for y in 0..<size {
        for x in 0..<size {
            // The compiled tile may be opaque even outside the system mask.
            // Skip transparent samples when present.
            let u = tilePixel(x), v = tilePixel(y)
            if tile.colorAt(x: u, y: v)!.alphaComponent < 0.99 { continue }
            let mark = white(home, x0+x, y0+y)
            if mark != white(tile, u, v) { mismatches += 1 }
            if mark && hasStroke(x,y) {
                let corner = (x < size/2 ? 0 : 1) + (y < size/2 ? 0 : 2)
                cornerInsets[corner] = min(cornerInsets[corner], min(x, size-1-x) + min(y, size-1-y))
                left = min(left,x)
                right = max(right,x)
                top = min(top,y)
                bottom = max(bottom,y)
            }
        }
    }
    let margins = [left, top, size-1-right, size-1-bottom]
    let detail = "\(right-left+1)×\(bottom-top+1) on 180×180 · margins \(margins) · corner insets \(cornerInsets) · \(mismatches) mask differences · origin \(x0),\(y0)"
    guard cornerInsets.allSatisfy({ (33...35).contains($0) }), (173...175).contains(right-left+1), (173...175).contains(bottom-top+1),
          margins.allSatisfy({ (3...4).contains($0) }),
          abs(left+right-size+1) <= 2, abs(top+bottom-size+1) <= 2,
          mismatches < size*size/24 else {
        print("Unexpected installed icon · \(detail)")
        exit(1)
    }
    print("ZED_DUO_ICON_OK \(detail)")
}
SWIFT
