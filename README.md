# Zed for iOS

Build the Zed desktop editor from `crates/zed` for iOS. The iPhone Duo is the reference device. This repository pins the Zed and GPUI forks and contains the build tools, specifications and test records.

## Getting started

On a Mac with Xcode, CMake and uv, initialize the submodules and install the local Rust toolchain. The setup script also creates the primary Duo simulator.

```bash
git submodule update --init
tools/setup.sh
source tools/env.sh
cd upstreams/zed
script/check-ios
```

Source `tools/env.sh` before running Cargo. It defines `ROOT`, `ZED`, `ARTIFACTS` and the local Rust directories. Cargo builds in `upstreams/zed/target` so Zed can find resources relative to its Git root.

## Workspace

| Path | Purpose |
| --- | --- |
| `upstreams/zed/` | Application source in `atinseau/zed` on `ios/target` |
| `upstreams/gpui/` | Platform support in `atinseau/gpui` on `ios/native-views` |
| `tools/` | Build, simulator, signing and upstream synchronization tools |
| `spec/` | Design decisions, reviews and test evidence |
| `artifacts/` | Local builds, logs, screenshots and isolated update candidates |
| `.cargo/` | Local Cargo installation and tracked GPUI path overrides |
| `.rustup/` | Rust 1.100.0 and iOS targets |

## Upstream updates

The `master` branch pins the tested pair of fork commits. Both forks fetch from `zed-industries` through the read-only `upstream` remote and push to `atinseau` through `origin`. The first annotated release tag is `ios-v1.34.0-1`.

Run `tools/upstream check` at the repository root to preview conflicts against upstream Zed and the GPUI revision it pins. Run `tools/upstream sync` to prepare isolated merges. The [sync guide](spec/upstream-sync.md) covers validation, publication and rollback. The [patch register](spec/patches.md) lists changes to review.

## Tools

| Command | Purpose |
| --- | --- |
| `tools/upstream --help` | List synchronization commands |
| `tools/cargo-ios.sh check zed sim` | Run Cargo for the simulator. Use `device` for an iPhone. |
| `tools/test-gpui.sh editor` | Run a Zed crate's library tests on macOS |
| `tools/duo.sh help` | Create simulators, install the app and capture either display |
| `tools/ssh-host.sh` | Run the local SSH test host |
| `tools/test-icon.sh` | Compare the iOS icon with the macOS artwork |
| `tools/test-archive-icon.sh` | Check an exported simulator app on a temporary Duo |
| `uv run --managed-python tools/sign-development.py` | Sign a local development IPA |

Select the folded or unfolded posture and orientation in Device Hub. Simulator IDs live under `artifacts/simulators/`.

## Specifications and history

- [iOS target](spec/ios-target.md) covers architecture and implementation milestones.
- [Touch interaction and accessibility](spec/touch-interactions.md), [second pass](spec/touch-interactions-2.md) and [third pass](spec/touch-interactions-3.md) track Duo input and layout work.
- [Panel review](spec/panel-review.md) records the behavior of panels, the thread sidebar and modals.
- [Action matrix](spec/actions.csv) maps Zed actions to evidence.
- [Migration review](spec/ios-duo-review.md) and [legacy parity log](spec/zed-ios-parity.md) document the retired `crates/zed_ios` application. The `archive/zed_ios` tag preserves its code, scripts and pairing services in this repository and the Zed fork.
