# Changelog

Each build pairs a Zed version with an iOS build number. The corresponding tag is `ios-v<version>-<build>`. [Download the latest build](https://github.com/atinseau/zed-ios/releases/latest).

## Unreleased

### Added

- Run `tools/overview` to see the Zed logo, host details and pinned fork revisions in a local or SSH terminal.

### Fixed

- Connecting to an SSH host no longer fails when the network stalls for more than 10 seconds while Zed uploads its remote server, for example when Tailscale changes routes.
- Zed no longer uploads its remote server again when the host already has the same one.

## 1.35.0-2 - 2026-12-18

### New

- Install the simulator build without compiling Rust. Download the ZIP or run `tools/install simulator` on an Apple silicon Mac.
- Download an unsigned iPhone IPA and sign it locally with your own development profile. Each release includes checksums and the exact Zed and GPUI revisions.

### Improved

- The terminal puts Esc, Ctrl and Tab under your left thumb and the arrows under your right. Keycaps are 30 points high, with 44-point touch targets.
- On the Duo, the shortcut row uses the full keyboard width in landscape and stays centered when folded.

### For contributors

- Zed and GPUI now live under `upstreams/`. Use `git submodule sync --recursive` and `git submodule update --init --recursive` after updating a clean clone.
- Release builds, archive checks and changelog generation run locally. GitHub hosts the source, pull requests and release downloads.

## 1.35.0-1 - 2026-12-18

### Updated

- Integrated Zed 1.35.0 with its matching GPUI revision and Metal renderer.
- Included upstream SSH shutdown handling and validation for file and directory uploads.

### Added

- Use Escape, Control, Tab and arrow keys above the iOS keyboard in a remote terminal.

## 1.34.0-1 - 2026-12-18

### First tagged build

- Open local projects and connect to remote projects using SSH inside Zed.
- Run terminal sessions and project tasks on the remote host. Type and delete with the iOS keyboard.
- Use touch targets, long-press menus and an adaptive panel layout on iPhone Duo.
