# iOS patch register

These commits identify the main adaptations. To review a fork's complete changes after a merge, run `git diff --stat <upstream revision> HEAD`. Check behavior even when Git merges a file cleanly.

| Behavior | Starting points | Regression checks |
| --- | --- | --- |
| Zed for iOS and Duo layout | Zed `crates/zed/src/zed/ios`, `38803e1`, `1c6f3b4` | Build both targets. Open a project, fold and unfold the Duo, then check docks and keyboard insets. |
| SSH shutdown | Zed `f01b078` from [zed#68347](https://github.com/zed-industries/zed/pull/68347) | Run `test_quit_disconnects_released_project`. Check that quitting releases the SSH connection even after the project has been dropped. |
| SSH uploads | Zed `b43872e` from [zed#68137](https://github.com/zed-industries/zed/pull/68137) | Test file and directory uploads, invalid paths, quoting and the fallback for long OpenSSH batches. Exercise the native iOS SFTP client against a test SSH server. |
| SSH terminals and tasks | Zed `3d4b92d` and `e485e7e` | Start a terminal and a task over a `russh` PTY. Check `RemoteConnection::start_staged_pty`, `StagedLaunch`, `StagedProcess`, `ExternalPty`, `PtySender` and `LaunchShell`. Resize, interrupt and reconnect using the matching server. |
| Software keyboard in terminals | Zed `171aa0b` and GPUI `dcf116b9` | Tap the terminal, type and delete. Verify that Delete in an empty input sends Backspace to the PTY. |
| Terminal accessory keys | GPUI `3a06b9f7` and `acfafff8`, Zed `d411801` | Check compact keycaps, full-height touch targets and equal outer margins on both Duo displays. Check `TextInputConfiguration.accessory_keys`, `AccessoryKey::Key` and `AccessoryKey::Modifiers`. Verify Escape, Control, Tab and arrows in the UIKit toolbar. Check that Control applies to the next key and then releases. |
| Extensions and grammars | Zed `0db0f66`, `59653ac` | Verify Pulley, install an extension and check syntax highlighting. |
| Input and accessibility | Zed `049aa08`, `7b7aeb9`. GPUI `41e3f7a5`, `622027d6`, `dcf116b9` | Test UIKit input, software and hardware keyboards, and VoiceOver announcements. |
| Gestures, bars and windows | GPUI `01a42993`, `b04750ff`, `7aa9caef`, `48bf35d4` | Run GPUI touch target, long press and window tests. Test the UIKit window stack and verify the overflow menu on the Duo. |
| Markdown preview | Zed `786df3d` by Itay Karp from [zed#67345](https://github.com/zed-industries/zed/pull/67345) and local follow-up `aa29963` | Verify that layout skips distant root blocks. Open a long document and immediately jump to a heading. Autoscroll must stay within the new document height. |

Retain adaptations required by iOS. Submit general GPUI and Zed improvements upstream separately, with their tests. Preserve authorship and the pull request reference when importing a patch. When upstream supplies equivalent behavior, remove the duplicate implementation during the merge, retain test coverage and update this register. Preserve the forks' published history.

## Merge baseline

The 1.35.0 integration includes the keyboard toolbar from GPUI `3a06b9f7` and Zed `d411801`. GPUI `fd47454a` exports `AccessoryKey` for Zed and UIKit. Zed `68046f5` keeps the upstream upload checks in the OpenSSH adapter. The iOS transport passes paths directly to the SFTP library. Preserve these commits when merging subsequent updates.

The separate `codex/markdown-preview-limits` worktree is experimental. Its additional rendering changes and benchmarks are outside the published iOS baseline.

## Zed iOS 1.35.0 validation

The release pairs Zed `68046f5` with GPUI `fd47454a` on top of upstream Zed `b43872e` and its GPUI pin `ae352876`. Both iOS targets, the macOS check, workspace Clippy, GPUI tests, UIKit simulator tests and the SSH transport, shutdown and PTY regressions passed.

On the unfolded physical Duo in landscape, the signed build connected to an existing SSH profile with an explicit username, uploaded its matching macOS server and opened the test project. The terminal displayed Escape, Control, Tab and four arrows. Touch tests verified modifier selection and release, Ctrl+C, cursor movement, deletion and tab completion in the remote shell. The folded Duo simulator also passed the launch check.
