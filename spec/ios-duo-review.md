# Reviewing changes outside `crates/zed_ios`

This review covers the old `ios/duo` branch at `archive/zed_ios` and supports stage 0 of the [iOS target](ios-target.md).

## Method

The command `git -C upstreams/zed diff 07bdb60 archive/zed_ios -- . ':!crates/zed_ios' ':!Cargo.lock'` identified 49 files with 3,600 additions and 619 deletions. For each file, `git log 07bdb60..archive/zed_ios -- <file>` established intent. Running `git grep` against `archive/zed_ios -- crates/zed_ios` confirmed that the separate app used all new public APIs.

General fixes had to reproduce a desktop bug in a test that failed on `ios/target` at `75db219` and passed after the change.

## Classification

| Class | Meaning | Decision |
| --- | --- | --- |
| A | General desktop fix | Port three fixes to `ios/fixes` with separate commits and tests. |
| B | Specific to `zed_ios` | Drop public APIs for the separate app, action moves to `zed_actions`, Python relays, workspace-free Vim, embedded previews and Duo exchange tests. |
| C | iOS constraint in Zed | Defer UIKit input, touch targets, keyboard-aware bounds and build changes in `client`, `fs` and `settings` to the relevant stages. |

## Class A fixes

The `ios/fixes` worktree at `/Users/arthur/.codex/worktrees/ios-fixes/zed` started from `ios/target` at `75db219`.

| Commit | Fix | Regression test |
| --- | --- | --- |
| `9cca866` | Keep the final snippet tabstop after an adjacent placeholder | `test_snippet_final_tabstop_after_adjacent_placeholder` |
| `daf87f7` | Redraw when an empty response hides signature help | `test_signature_help_notifies_when_hidden_by_empty_response` |
| `2c9a26f` | Keep focus while displaying a table parse error | `test_preview_keeps_focus_while_showing_parse_error` |

1. In `const ${1:name} = ${2:42}; $1$0`, editing `$1` left the empty `$0` stop before the mirrored text. Tab selected `total`. The anchor now follows text inserted immediately before it.
2. An empty signature response hid the state without `cx.notify()`. The panel stayed on screen until the next redraw, often the next cursor blink. Disabling blinking made the delay longer.
3. Replacing the table with an error message dropped its `FocusHandle` and broke keyboard actions such as closing the tab. Retain `track_focus` only. The error state does not expose `TableView` actions and therefore needs no `key_context("TableView")`.

## File inventory

| File | Change | Class | Rationale |
| --- | --- | --- | --- |
| `Cargo.toml` | Add `crates/zed_ios` to the workspace | B | Only the retired app needs this. |
| `README.md` | Add “Remove this line to confirm…” | B | PR template banner added by mistake. |
| `crates/agent/tests/duo_exchange.rs` | Test conversation exchange with the Duo | B | Includes `crates/zed_ios/src/shared_thread.rs`. |
| `crates/agent_ui/src/agent_ui.rs` | Move 15 scrolling, search and review actions, including Keep, Reject and `OpenAgentDiff`, to `zed_actions::agent` | B | Zed uses `agent_ui` directly. |
| `crates/agent_ui/src/conversation_view/thread_search_bar.rs` | Move three search actions to `zed_actions::agent` | B | Same dependency split. |
| `crates/client/Cargo.toml` | Enable `objc2-foundation` on iOS | C | Stage 1. `os_version` reads `NSProcessInfo`, available on iOS. Port when building `client`. |
| `crates/client/src/telemetry.rs` | Report iOS in `os_name` and use the macOS implementation for `os_version` | C | Stage 1. Follow other platforms with `cfg(target_os = "ios")`. |
| `crates/debugger_ui/src/debugger_ui.rs` | Move 13 actions to `zed_actions::debugger` | B | Supported the LLDB relay in `zed_ios`. Use `remote_server` for iOS debugging. |
| `crates/editor/src/bookmarks.rs`, `element/header.rs` | Add `StandaloneBookmarks` and `ExcerptTitles` | B | Supplied bookmarks and titles to an editor without a `Project` or workspace. |
| `crates/editor/src/clipboard.rs` | Unfold collapsed selections before copying, cutting or pasting | C | Stage 2. UIKit input only. Port with `input.rs`. |
| `crates/editor/src/clipboard.rs`, `input.rs` | Keep cursors separate across adjacent replacements in `edit_with_carets` | C | Stage 2. Only iOS input needs this. Port with the input tests. |
| `crates/editor/src/code_actions.rs` | Request code actions from a provider without a `Project` | B | The Python LSP relay needed this. Zed uses `project` and `remote_server`. |
| `crates/editor/src/code_context_menus.rs` | Fit completion and code action menus to editor width with 44-point rows | C | Stage 2. Handle narrow displays and touch targets under `cfg(target_os = "ios")`. Read editor layout width directly without an extra `render` parameter. |
| `crates/editor/src/completions.rs` | Expose `match_snippets` | B | `zed_ios` supplied snippets without a `Project`. |
| `crates/editor/src/editor.rs` | Anchor the final empty snippet stop after an adjacent placeholder | A | Reproduced on desktop and fixed in `9cca866`. |
| `crates/editor/src/editor.rs` | Add `paired_hints`, `pending_code_actions`, `signature_help_provider`, `BlameWidth`, `in_snippet` and `signature_help_visible` | B | These supported the retired app's providers and blame implementation. |
| `crates/editor/src/editor.rs` | Increase inlay hint contrast | B | A visual choice with no identified iOS constraint. Use the desktop theme. |
| `crates/editor/src/editor_tests.rs` | Add 14 `test_ios_*` tests | C | Stage 2. Port alongside `input.rs` and `clipboard.rs`. |
| `crates/editor/src/editor_tests.rs` | Add `test_duo_palette_reference` | B | Existing sort, capitalization and `SelectAllMatches` tests cover the cases. |
| `crates/editor/src/editor_tests.rs` | Add `test_snippet_adjacent_final_stop` | A | Adopted in `9cca866` as `test_snippet_final_tabstop_after_adjacent_placeholder`. |
| `crates/editor/src/element.rs` | Render detached blame and move inline blame `prepaint` | B | The `zed-git` companion supplied blame. Zed uses `git_ui` and `project`. |
| `crates/editor/src/element.rs` | Constrain popovers to the text area and measure `available_above` from the visible top | C | Stage 2. Use visible bounds from `gpui_platform_ios` accounting for keyboard and safe areas in place of `window.viewport_size()`. Desktop `viewport_bounds` starts at zero. |
| `crates/editor/src/element.rs` | Cap signature help size on iOS | C | Stage 2. Fit narrow screens alongside touch rendering in `signature_help.rs`. |
| `crates/editor/src/git.rs`, `git/blame.rs` | Add `set_buffer_blame`, `GitBlameKind::Detached` and `BufferBlameRenderer` | B | The old app's host supplied blame. |
| `crates/editor/src/inlays/inlay_hints.rs`, `inlays/paired_hints.rs` | Supply hints through the Python relay | B | Replace `paired_lsp.py` with `remote_server`. |
| `crates/editor/src/input.rs` | Support multi-cursor IME, grapheme deletion, absolute UTF-16 ranges, single-line Return, surrogate pairs, text service notifications and bounded editable ranges | C | Stage 2. Use `EntityInputHandler`. Port in small `cfg(target_os = "ios")` commits with `test_ios_*` tests after checking `gpui_platform_ios` APIs `text_input_configuration`, `text_input_editable_range` and `notify_text_input_changed`. |
| `crates/editor/src/input.rs` | Keep the keyboard in Vim and Helix normal mode via `ios_modal_commands` | C | Stage 2. UIKit dismisses it when input is disabled. Port alongside `input.rs`. |
| `crates/editor/src/signature_help.rs` | Call `cx.notify()` after an empty response hides signature help | A | Reproduced on desktop and fixed in `daf87f7`. |
| `crates/editor/src/signature_help.rs` | Add `SignatureHelpProvider`, accessors and pending request cancellation | B | Relay support. Escape cancellation could benefit desktop but affects automatic help and needs a reproducing test. |
| `crates/editor/src/signature_help.rs` | Add 44-point targets and Close on iOS | C | Stage 2. Use `cfg(target_os = "ios")` in the same rendering path. |
| `crates/fs/Cargo.toml`, `crates/fs/src/fs.rs` | Exclude `trash`, extend `cfg` for `renamex_np`, `F_GETPATH` and `MaybeUninit` and return an explicit trash error | C | Stage 1. Retain the platform gates. Try `trash-rs` on iOS first. Otherwise use `NSFileManager trashItemAtURL` on supported volumes and report unsupported operations. |
| `crates/image_viewer/src/image_viewer.rs`, `viewport.rs` | Extract zoom and pan calculations into a public module | B | For the separate viewer. No desktop reproduction justified the zero zoom guard. |
| `crates/language/src/code_cells.rs`, `language.rs` | Move Jupytext cell splitting from `repl` to `language` | B | Allowed `zed_ios` to use it independently of `repl`. |
| `crates/project/src/lsp_command.rs` | Add `InlayHint::from_paired_lsp` | B | Converted Python relay responses. |
| `crates/repl/src/repl_editor.rs` | Call `language::code_cells` | B | Followed the cell splitting move. |
| `crates/repl/src/repl_sessions_ui.rs` | Move REPL actions to `zed_actions::repl` | B | Supported the old REPL relay. |
| `crates/settings/src/settings.rs` | Use macOS keymaps on iOS | C | Stage 2. Without the gate, iOS selects the Linux keymap. Port unchanged. |
| `crates/settings/src/vscode_import.rs` | Select platform “osx” on iOS | C | Stage 1. Without this branch `platform` is undefined and compilation fails. |
| `crates/svg_preview/src/svg_preview_view.rs` | Expose `for_buffer`, `Rasterizer` and `rendered` | B | SVG preview without a workspace in `zed_ios`. |
| `crates/tabular_data_preview/src/parser.rs`, `tabular_data_preview.rs` | Expose `TabularFormat`, `for_editor`, explicit format and accessors | B | Embedded preview in the old editor. |
| `crates/tabular_data_preview/src/parser.rs`, `table_view.rs` | Cap parsing at 256 columns, 150,000 cells and 300,000 separators with French messages | B | The caps lacked iPhone memory measurements. Measure before introducing limits. |
| `crates/tabular_data_preview/src/renderer/table_cell.rs`, `table_view.rs` | Add touch cell selection, column sizing, `selected_text` and `dimensions` | B | Upstream enabled selection only in debug builds. GPUI already delivers touches as mouse events, so the existing path can handle them once enabled. |
| `crates/tabular_data_preview/src/tabular_data_preview.rs` | Apply `track_focus` to the error message | A | Reproduced on desktop and fixed in `2c9a26f` without `key_context`. |
| `crates/toolchain_selector/Cargo.toml`, `toolchain_selector.rs` | Move actions to `zed_actions::toolchain` | B | Used by the old Python environment picker. |
| `crates/vim/src/ios.rs`, `ios_ex.rs` | Support search, Ex commands and substitutions without a pane | B | The main app has a `Workspace` and panes. Use existing `vim` paths. |
| `crates/vim/src/command.rs`, `helix.rs`, `normal/search.rs`, `normal/mark.rs`, `vim.rs` | Add fallbacks for missing `pane` or `workspace`, local `ios_marks`, extracted `word_for_search` and `command_palette_hooks::init` | B | Same reason. Extracting `word_for_search` and reordering checks in `set_mark` did not change desktop behavior. |
| `crates/zed_actions/src/lib.rs` | Extend `agent`, `repl`, `toolchain` and `debugger` | B | Counterpart to the shared action moves above. |

## Open questions at review time

- GPUI tests for `editor` and `tabular_data_preview` failed with `loading asset at path "fonts/lilex/Lilex-Regular.ttf"` under `artifacts/target-fixes`. `util::dev_repo_root` climbs from the test binary to the first directory containing `.git`. This resolved to the workspace, which has no `assets` directory. The original tests ran from the crate through an ignored `target` symlink. Keep future builds in the Zed checkout.
- The stage 1 class C changes in `client`, `fs` and `settings` extend `cfg` guards. Port them when the iOS build reaches those crates.
- Most class C work concerns UIKit input in `input.rs`. Verify the input APIs in the pinned revision of `gpui_platform_ios` before porting.
