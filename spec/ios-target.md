# Building Zed itself for iOS

This specification replaces the separate `crates/zed_ios` app with an iOS build of `crates/zed`. The iPhone Duo is the reference device. Use the shared desktop implementation unless an identified iOS constraint requires different behavior.

## 1. Baseline on December 14, 2026

| Item | Measurement |
| --- | --- |
| Base | Zed 1.34.0 at `07bdb60` on `ios/duo` |
| Changes | 253 files and 97,749 added lines |
| `crates/zed_ios` | 189 Rust files, 91,068 lines and 52 test scenarios |
| Shared code | 63 modified files in `editor`, `vim`, `language`, `project`, `repl`, `image_viewer`, `agent_ui` and other crates |
| Tools outside the Zed repository | 150 shell and Python scripts in the `zed-ios` root, including Mac pairing services |

The original `crates/zed_ios` reused `editor`, `project`, `language`, `git`, `search` and `vim`. It had its own workspace (`struct Workspace` in `ios.rs`), panels, Agent, remote access and extension runtime. It never built `crates/zed` for iOS.

GPUI already supported iOS at revision `66c3bc7` of `zed-industries/gpui`. The desktop entry point `build_application` in `crates/zed/src/main.rs` calls `gpui_platform::current_platform`, which selects `gpui_platform_ios` for `target_os = "ios"`.

### 1.1 Workarounds to remove

| Area | Original implementation | Zed component | iOS constraint |
| --- | --- | --- | --- |
| Interface | `ios.rs`, `view.rs` and around 20 views | `workspace`, docks and panels | The Duo needs layout adjustments. |
| Remote work | SFTP and Mac scripts (`paired_lsp.py`, `paired_tasks.py`, `paired_debug.py`, `paired_repl.py`, `paired_toolchains.py`, `mac_login.py`) and `zed-git` | `remote` client and `remote_server` on the host | iOS has no SSH binary or child processes. Run the transport in the app. |
| Language servers | Python relays for This Mac | `project` through `remote_server` | Start servers on the remote host. |
| Symbols | Tree-sitter index in `symbols.rs` | `Project::symbols` | The remote server already supports this. |
| Agent | OpenAI-compatible client in `agent*.rs` | `agent`, `agent_ui`, `acp_thread`, `language_models` | External ACP agents require a process on the host. |
| Local Git | Custom `git2` views | `git` and `git_ui` | iOS has no Git executable. |
| Extensions | `wasmi` interpreter in `extension_wasm.rs` | `extension_host` with Wasmtime | Use the Pulley interpreter in Wasmtime 48 because iOS restricts JIT compilation. |
| Terminal | Missing | `terminal` and `terminal_view` | The shell needs a PTY on the host. |
| Accounts and collaboration | Missing | `client`, `collab_ui` and `call` | Desktop sign-in starts a local HTTP server for the browser callback. |
| Icon | Desktop icon cropped by an external `package.sh` | `crates/zed/resources` | Package the artwork in an iOS asset catalog. |

### 1.2 First build of the iOS target

The initial `cargo check --keep-going -p zed --target aarch64-apple-ios` checked 658 crates. Four blockers prevented checks of dependent crates.

| Blocker | Source | Planned action |
| --- | --- | --- |
| Missing `gpui::PlatformScreenCaptureFrame` | Calls enabled `screen-capture` | Disable it on iOS until GPUI supports capture. |
| Missing CMake for `wasmtime-c-api-impl` | Tree-sitter's `wasm` feature in `grammars`, `languages` and `edit_prediction_context` | Install CMake and test Wasmtime with Pulley on iOS. |
| 11 errors in `minidump-writer` | `crashes` | Exclude the crate on iOS and use MetricKit for crash reports. |
| One error in `crash-handler` | `crashes` | Use the same exclusion. |

## 2. Principles

1. **One application.** Build `crates/zed` for `aarch64-apple-ios` and `aarch64-apple-ios-sim`. Place `cfg(target_os = "ios")` beside existing platform code. Follow the examples in the `zed` module and the `[target.'cfg(...)'.dependencies]` sections of `crates/zed/Cargo.toml`.
2. **Reuse Zed components.** Change shared crates only for a desktop improvement or an iOS constraint identified in section 1.1.
3. **Run processes on the host.** Language servers, command-line Git, tasks, debuggers, terminals and external agents run through `remote_server`. Local projects retain editing, search, Git through `git2`, the Agent with an online provider and WebAssembly extensions.
4. **Adapt layout to the Duo.** Select `workspace` dock positions by posture. Display the workspace panel buttons in the Duo rail as the desktop status bar does.
5. **Share tests.** Verify shared behavior with existing GPUI tests on macOS, then exercise the same command in the simulator.

## 3. Target architecture

| Component | Desktop | iOS implementation |
| --- | --- | --- |
| Entry point | `crates/zed/src/main.rs` | Use the same entry point. Delegate `UIApplication`, scenes and windows to `gpui_platform_ios`. Exclude single-instance handling, the CLI, updates and command installation. |
| Windows and input | AppKit | Use UIKit input and hardware keyboards. Verify gestures, long-press context menus and IME behavior in `editor`. |
| Workspace | `workspace` | Handle posture changes in `crates/zed/src/zed/ios/layout.rs`. Position the left, right and bottom docks and hide them when space runs out. |
| Files | `fs::RealFs` | Use `RealFs` in the sandbox, a Projects directory, a document picker and persistent access bookmarks in `documents.rs`. |
| SSH | `remote::transport::ssh` starts the SSH binary | Implement `RemoteConnection` with in-process `remote::transport::russh`. Start the server proxy, send files, forward ports, verify host fingerprints and read keys from Keychain. |
| Remote server | Download the binary matching the client | Use `download_server_binary_locally` and transfer it to the host. Publish matching macOS and Linux binaries for the branch. |
| Remote project operations | `project` locally or through `remote_server` | Use `remote_server` for languages, Git, tasks, debugging, search and symbols. Remove Python relays. |
| Local Git | Git CLI and `git2` | Implement `GitRepository` with `git2` for local operations exposed by `git_ui`. |
| Terminal | `alacritty_terminal`, local PTY and SSH subprocess | Feed `alacritty_terminal` from the transport's SSH channel and remote PTY. |
| Extensions | `extension_host` with Wasmtime and Cranelift | Enable Pulley and `pulley64`. Run extension language servers on the remote host. |
| Agent | `agent`, `agent_ui`, `language_models`, `agent_servers` | Use the same crates. Route terminal tools and ACP agents to the host. Local projects have file tools. |
| Accounts and collaboration | `client` receives browser callbacks over local HTTP | Support `ASWebAuthenticationSession` and the `zed://` scheme. Defer calls until screen capture and LiveKit work on iOS. |
| Crash reports and updates | `crashes`, `auto_update` | Exclude those crates. Use MetricKit, TestFlight and eventually the App Store. |
| Resources | `crates/zed/resources` | Put `Info.plist`, entitlements and icon generation in `crates/zed/resources/ios`. |

## 4. Target layout

### 4.1 Zed repository

```text
zed/
├── crates/
│   ├── zed/
│   │   ├── Cargo.toml
│   │   ├── resources/ios/
│   │   └── src/zed/ios/
│   ├── remote/src/transport/russh.rs
│   ├── terminal/src/
│   ├── git/src/
│   ├── extension_host/src/
│   └── client/src/
├── script/
│   ├── bundle-ios
│   └── ios/
└── docs/src/development/ios.md
```

Follow Zed's existing platform conventions. `script/bundle-ios` replaces `package.sh` and follows `script/bundle-mac`. Platform docs belong under `docs/src/development`. Remove `crates/zed_ios` in the final stage.

### 4.2 Workspace

```text
~/Documents/Devs/OpenSources/zed-ios/
├── upstreams/
│   ├── zed/      Zed application
│   └── gpui/     GPUI platform support
├── tools/        Workspace scripts pending migration to upstreams/zed/script/ios
├── spec/         Specifications and parity matrix
└── artifacts/    Local builds, screenshots, logs and evidence
```

Keep scripts in place until the first migration stage. Cargo and Rust live in `.cargo/` and `.rustup/`. Moving the checkout triggers a rebuild because Cargo records absolute paths.

## 5. Milestones

Each milestone ends with simulator and device builds and acceptance tests in all four Duo configurations.

| Stage | Work | Acceptance criteria |
| --- | --- | --- |
| 0. Organization | Branch `ios/target` from current Zed. Review 63 files outside `zed_ios`, port general fixes individually and retire app-specific code. Arrange the workspace as in section 4.2. | `script/check-ios` runs `cargo check -p zed` for both iOS targets. |
| 1. Build | Resolve section 1.2 and subsequent blockers. Document conditional exclusions in `docs/src/development/ios.md`. | `cargo check -p zed --target aarch64-apple-ios` passes independently of `zed_ios`. |
| 2. Launch | Bundle `Zed.app` with the real workspace, local projects, settings, themes, macOS shortcuts and Duo docks. | Launch in all four postures. Run `workspace`, `editor` and `project_panel` GPUI tests on macOS. |
| 3. Remote | Implement `russh` and transfer `remote_server`. | Match desktop diagnostics, renaming, symbols, search, Git and tasks over SSH to a Mac and a Linux container. |
| 4. Terminal | Use a remote PTY in `terminal`. | Verify resizing, Unicode, Ctrl+C, closing and reconnecting. |
| 5. Agent | Use Zed's Agent panel and providers with remote tools and ACP agents. | Pass desktop Agent scenarios with a test model and a remote project. |
| 6. Extensions | Use Pulley and the extension catalog. | Install, update and remove a theme, grammar and remote language server extension. |
| 7. Local Git | Implement `GitRepository` with `git2`. | Check status, diffs, staging, commits, branches and stashes on iPhone. |
| 8. Account | Add iOS authentication to `client`. | Verify sign-in, sign-out and Zed predictions. Calls remain out of scope. |
| 9. Removal | Remove `crates/zed_ios`, Python services and `zed-git`. Move remaining tests to `script/ios`. | Replay the parity matrix and document the iOS constraint behind every remaining difference. |

## 6. Tests

- Use Zed's GPUI tests on Mac as the reference for shared behavior.
- Keep focused Duo simulator scenarios in `script/ios` for startup, posture changes, SSH, the terminal and the Agent.
- Map all 1,411 actions to evidence in [actions.csv](actions.csv). Use the same scenario for each shared action on desktop and iOS.
- Compare the iOS icon against `crates/zed/resources/app-icon@2x.png` with `test-icon.sh` before migrating it to `script/ios`.

## 7. Open questions at the baseline

- Wasmtime 48 build support and Pulley performance for grammars and extensions.
- ACP support in the selected Zed version.
- Compatibility of `russh` with host fingerprints, SSH options and port forwarding.
- Publishing matching `remote_server` binaries and verifying versions on the client.
- LiveKit and WebRTC on iOS.
- App Store rules for downloading `remote_server`. The binary runs exclusively on the remote host.

## 8. Progress recorded on December 14, 2026

### Evening

Stages 0–2 were complete. The `ios/target` branch started at upstream `75db219` and contained 35 unpublished commits. The `archive/zed_ios` tag preserved the old branch and tools in both repositories.

| Stage | Result |
| --- | --- |
| 0 | Reviewed the [49 shared files](ios-duo-review.md) and ported three general fixes with tests. Added `script/check-ios`. |
| 1 | Both iOS checks passed without warnings. Upstream had resolved the screen capture blocker. The development guide documented exclusions. |
| 2 | `script/bundle-ios` built the simulator and device apps. Zed opened Documents with the macOS keymap, respected safe areas and restored sessions after reinstallation. Docks closed when the editor would have fewer than 60 columns and reopened when space allowed. Pickers and modals fit the folded display. |

Desktop checks, host and simulator Clippy, and affected crate tests passed. Linux and Windows cross-compilation lacked the required C toolchains, as on upstream. Platform changes were additive or covered by shared Mac tests.

GPUI gaps at the time included failing `prompt_for_paths` and `prompt_for_new_path`, Ctrl instead of Command for `Modifiers::secondary`, a single scene and window, and unimplemented `reveal_path` and `open_with_system` actions. The next step required a test SSH host and server binaries.

### Overnight

The branch reached 50 commits.

- **Stage 3.** iOS used in-process `remote::transport::russh` and desktop retained the SSH binary. Both shared host preparation. Development bundles included the locally built server. Tests against this Mac using `tools/ssh-host.sh` covered fingerprints, diagnostics, definitions, renaming, search, saving, Git commits and reconnection.
- **Stage 6.** Extensions and grammars ran through Pulley without executable memory. Tests against the live catalog covered themes, icon themes, grammars, version rollback, updates, removal and remote language servers.

The editor started reporting text length to GPUI so iOS could deliver keystrokes. Long presses opened the editor context menu. Modals fit the window, the status bar followed the theme and local projects stopped launching Prettier.

At that point, remote terminals, tasks, debuggers and ACP agents still depended on stage 4. GPUI did not yet deliver hardware key events. Linux server binaries and release distribution were pending. The SSH connection error dialog still clipped long messages.
