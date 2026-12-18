<p align="center">
  <img src="docs/images/icon.png" width="86" alt="Zed Dev app icon">
</p>

<h1 align="center">Zed for iOS</h1>

<p align="center">
  <strong>Edit on your iPhone. Run your tools on your Mac.</strong><br>
  A community port of the Zed editor, built with Rust, GPUI and UIKit.
</p>

<p align="center">
  <a href="https://github.com/atinseau/zed-ios/releases/latest/download/Zed-iOS.ipa"><strong>↓ iPhone IPA</strong></a>
  &nbsp; · &nbsp;
  <a href="https://github.com/atinseau/zed-ios/releases/latest/download/Zed-iOS-simulator.zip"><strong>↓ Simulator ZIP</strong></a>
  &nbsp; · &nbsp;
  <a href="#install"><strong>Install guide</strong></a>
  &nbsp; · &nbsp;
  <a href="CHANGELOG.md"><strong>What’s new</strong></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/editor-dark.png">
    <img src="docs/images/editor-light.png" alt="Zed on an unfolded iPhone Duo with a Rust module, two open tabs, the project tree and native panel buttons" width="100%">
  </picture>
  <br>
  <sub>Rust in the editor · Project tree on the right · iPhone Duo simulator</sub>
</p>

> [!IMPORTANT]
> The iPhone download is **unsigned**. Sign it for your device before installing.
> To try Zed without signing or compiling, use the simulator build on an Apple silicon Mac.

## Contents

[Install](#install) · [Inside Zed](#inside-zed) · [Remote projects](#remote-projects) · [Build from source](#build-from-source) · [Contribute](#contribute) · [Credits](#credits)

## Install

| Where you want to run Zed | What you need | Download |
| --- | --- | --- |
| iPhone | iOS 17 or later, a Mac with Xcode and your own signing identity | [Unsigned IPA](https://github.com/atinseau/zed-ios/releases/latest/download/Zed-iOS.ipa) |
| iOS Simulator | Apple silicon, Xcode and a compatible iOS simulator runtime | [Simulator ZIP](https://github.com/atinseau/zed-ios/releases/latest/download/Zed-iOS-simulator.zip) |

**First launch on iPhone Duo** · Unfold the Duo to choose a theme and keymap, then tap **Finish Setup**. Some keymap and agent names are clipped on the smaller outer display.

### Try it on your Mac

The installer downloads the latest build, checks its SHA-256 digest and launches **Zed Dev**. This checkout only needs the small workspace repository.

```bash
git clone --depth 1 https://github.com/atinseau/zed-ios.git
cd zed-ios
tools/install simulator
```

By default the installer uses an iPhone Duo running iOS 27.1. To choose another installed simulator, run `xcrun simctl list devices available` and pass its UDID to `tools/install simulator <UDID>`.

<details>
<summary><strong>Already downloaded the simulator ZIP?</strong></summary>

Boot a simulator in Device Hub. In the directory containing the ZIP, run these commands with one simulator booted.

```bash
ditto -x -k Zed-iOS-simulator.zip Zed-iOS
xcrun simctl install booted Zed-iOS/Zed.app
xcrun simctl launch booted dev.zed.Zed-Dev
```

</details>

### Install on your iPhone

From the same checkout, pair your iPhone with Xcode and enable Developer Mode on the phone. The local installer uses [uv](https://docs.astral.sh/uv/), an Apple Development identity in your keychain and a matching development profile for `dev.zed.Zed-Dev` that includes your device.

```bash
tools/install devices
echo "Paste the iPhone UDID and press Return"
read -r UDID
tools/install device "$UDID"
```

Use the identifier next to your iPhone in the device list. The tool signs a temporary copy on your Mac and installs it directly. The public download never contains a personal provisioning profile.

You can also sign the IPA with your own signing tool. For a specific version, use `tools/install --tag ios-v1.35.0-2 simulator` or pick a build from [Releases](https://github.com/atinseau/zed-ios/releases). Each release includes checksums and a manifest identifying the exact source commits.

## Inside Zed

Start with a local folder, open a Rust file and jump between symbols. The workspace uses the same editor, project tree and command palette as desktop Zed. Fold the Duo and panels float over the editor when there isn’t room beside it. Unfold it to bring the panels back alongside your code.

| Search the command palette | Work with files by touch |
| :---: | :---: |
| [![Searching for theme commands in Zed’s command palette](docs/images/command-palette.png)](docs/images/command-palette.png) | [![Long-press menu for a Rust file in the project panel](docs/images/project-menu.png)](docs/images/project-menu.png) |
| Tap **⌘** or press <kbd>⌘</kbd> <kbd>⇧</kbd> <kbd>P</kbd>. Type a few letters to find an action. | Long-press a file to rename, duplicate or move it. Drag a divider to resize a panel. |

**Make it yours.** Choose a theme, switch keymaps and install extensions. Zed runs WebAssembly grammars and extensions on iOS using Wasmtime’s Pulley interpreter. Hardware keyboards support the Mac shortcuts.

## Remote projects

Connect to an SSH host to work in a repository that already has its dependencies and toolchain. The editor runs on the phone. The shell, tasks, Git commands and language servers run on the host.

<p align="center">
  <a href="docs/images/ssh-terminal.png"><img src="docs/images/ssh-terminal.png" width="100%" alt="Zed SSH terminal on an unfolded iPhone Duo in landscape, with a colorful Zed logo and Git revisions above the compact Esc, Ctrl, Tab and arrow keys"></a>
  <br>
  <sub>Captured on a physical iPhone Duo in landscape. The Mac is running <a href="tools/overview"><code>tools/overview</code></a> over SSH.</sub>
</p>

1. Open the command palette and search for **Open Remote**.
2. Select an SSH connection and a project directory. Verify the host fingerprint before accepting it.
3. Open **Terminal** and tap the prompt. Tap **ctrl**, then **C** to interrupt a command. **Tab** completes paths and the arrows navigate shell history.

The download bundles the matching remote server for **macOS on Apple silicon**.

### Try the terminal demo

Run this from the root of your `zed-ios` clone, in a local terminal or over SSH.

```bash
tools/overview
```

The script draws the Zed logo and shows the host, shell, release, current branch and pinned Zed and GPUI revisions. It works offline with Bash and Git, even in the [shallow installer checkout](#try-it-on-your-mac). If the checkout has no release tags, it reads the latest version from the changelog.

Use a UTF-8 terminal with true color for the full gradient, or run `NO_COLOR=1 tools/overview` for plain text.

<details>
<summary><strong>What works locally and what needs a host?</strong></summary>

Local projects support editing, search, themes and previews. iOS cannot launch a local shell. Projects that need external processes should use SSH. This build does not bundle a Linux server. Remote debugging, external ACP agents and context servers remain incomplete.

The iOS SSH client uses Zed connection settings. It does not read your Mac’s SSH configuration or forward its SSH agent. See the [platform guide](https://github.com/atinseau/zed/blob/ios/target/docs/src/development/ios.md#remote-projects) for supported options and current limits.

</details>

## Build from source

For development, use a full checkout with both submodules. Install Xcode with the iOS SDK and simulator runtime, CMake and uv. The setup script installs the project’s Rust toolchain locally.

```bash
git clone --recurse-submodules https://github.com/atinseau/zed-ios.git
cd zed-ios
tools/setup.sh
source tools/env.sh
cd "$ZED"
script/check-ios
script/bundle-ios -t simulator
cd "$ROOT"
tools/duo.sh install "$ZED/target/aarch64-apple-ios-sim/debug/bundle/ios/Zed.app"
```

If you already cloned for the installer, run `git fetch --unshallow --tags` in a shallow checkout and `git submodule update --init --recursive`, then start at `tools/setup.sh`.

<details>
<summary><strong>Workspace map and developer tools</strong></summary>

| Path | Purpose |
| --- | --- |
| [upstreams/zed](upstreams/zed) | Zed application and iOS integration on `ios/target` |
| [upstreams/gpui](upstreams/gpui) | UIKit windowing, input and rendering on `ios/native-views` |
| [tools](tools) | Local installation, builds, signing, tests, synchronization and releases |
| [spec](spec) | [Architecture](spec/ios-target.md), [touch interaction](spec/touch-interactions.md), [panel review](spec/panel-review.md) and [action matrix](spec/actions.csv) |
| [.cargo/config.toml](.cargo/config.toml) | Local GPUI path overrides |
| `artifacts/` | Ignored builds, captures, logs and candidate worktrees |

Source `tools/env.sh` before Cargo commands. Use `tools/test-gpui.sh editor` for crate tests and `tools/duo.sh help` for simulator controls. The [migration review](spec/ios-duo-review.md) and [legacy parity log](spec/zed-ios-parity.md) document the retired standalone app.

</details>

## Contribute

Fork this repository and open a pull request against **master**. Include reproduction steps and the iOS version, device and orientation for UI issues. When changing a fork, link its PR and include the relevant GPUI tests. Keep desktop behavior intact.

The maintainer publishes from a Mac using the [release skill](.agents/skills/release/SKILL.md) and [local release tools](docs/releases.md). GitHub Actions is disabled. See the [sync guide](spec/upstream-sync.md) and [patch register](spec/patches.md) for how updates reach iOS.

## Credits

This is an independent community port by [Arthur Tinseau](https://github.com/atinseau). [Zed](https://github.com/zed-industries/zed) and [GPUI](https://github.com/zed-industries/gpui) are developed by Zed Industries and contributors.

The editor is distributed under [GPL-3.0-or-later](https://github.com/atinseau/zed/blob/ios/target/LICENSE-GPL). See the [Zed](https://github.com/atinseau/zed/blob/ios/target/LICENSE-APACHE) and [GPUI](https://github.com/atinseau/gpui/blob/ios/native-views/LICENSE-APACHE) Apache licenses for the corresponding components. Source links for the exact builds are included in each release.

<p align="center"><a href="#install">Install Zed for iOS</a> · <a href="https://github.com/atinseau/zed-ios/issues">Report an issue</a> · <a href="CHANGELOG.md">Changelog</a></p>
