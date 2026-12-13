#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
source ./qa-device.sh
device=$(qa_device)
xcrun simctl bootstatus "$device" -b || xcrun simctl bootstatus "$device" -b
xcrun simctl install "$device" build/Zed.app
mkdir -p logs
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
fit=${1:-$temp/fit.png}
actual=${2:-$temp/actual.png}
uv run --managed-python --python .venv/bin/python python test_image_viewer.py "$device" "$fit" "$actual"
# Test the pixels as displayed, independent of the application's zoom state.
xcrun swift - "$fit" "$actual" <<'SWIFT'
import AppKit
import Foundation

func sample(_ path: String) throws -> [Int] {
    guard let rep = NSBitmapImageRep(data: try Data(contentsOf: URL(fileURLWithPath: path))) else {
        throw CocoaError(.fileReadCorruptFile)
    }
    // Sample inside the fitted README screenshot on the portrait QA Duo.
    // Avoid the status indicators, title and zoom controls.
    var values: [Int] = []
    for y in 70..<130 {
        for x in 14..<148 {
            let color = rep.colorAt(x: rep.pixelsWide*x/200, y: rep.pixelsHigh*y/200)!.usingColorSpace(.sRGB)!
            values.append(contentsOf: [color.redComponent, color.greenComponent, color.blueComponent].map { Int($0 * 255) })
        }
    }
    return values
}

let fit = try sample(CommandLine.arguments[1])
let actual = try sample(CommandLine.arguments[2])
let changed = zip(fit, actual).filter { abs($0 - $1) > 10 }.count
guard Set(fit).count > 20, Set(actual).count > 20, changed > fit.count / 20 else {
    print("Image absente ou identique aux deux échelles", Set(fit).count, Set(actual).count, changed)
    exit(1)
}
print("ZED_IMAGE_PIXELS_OK portrait · fit · actual · \(changed)/\(fit.count) samples changed")
SWIFT
