# Touch interaction, second pass

This review follows [stages 1–12](touch-interactions.md). Apply the rules in [AGENTS.md](../AGENTS.md). Implement reusable changes in Zed or GPUI, preserve desktop behavior, add GPUI tests and record user-visible GPUI changes in the release notes.

## Findings on the iPhone Duo

1. The software keyboard opens as soon as a text field gains focus. For example, opening the thread list focuses “Search all threads” and interrupts navigation.
2. The native Back button closes only the focused panel. Panels opened through “View > Toggle Left/Right Dock” do not take focus, and the thread list is separate from the panels. The user can get stuck.
3. Panel dividers are 6 points wide and pane dividers are 4 points wide. Both are hard to grab and require a long press before dragging.
4. Controls near screen corners remain difficult to tap.

## Decisions

| Area | Decision |
| --- | --- |
| Keyboard | Open it when the user taps editable text or starts typing through New File, the command palette or a search field for files, tabs, the current file or the project. |
| Back | The Back button and edge swipe dismiss a modal first, then panels and the thread list in reverse opening order, then navigate back in the active file. |
| Thread list | Place its button in the vertical bar's native panel group. |
| Corners | Measure controls in both orientations on both displays before changing their layout. |

## Stages

### 13. Request the keyboard explicitly

In `gpui_platform_ios`, `TextInputStateChange::FocusGained` no longer opens the software keyboard. Only `PlatformWindow::show_soft_keyboard`, called by `Window::request_virtual_keyboard`, does so. This follows the editing gesture contract in `EntityInputHandler`. With a hardware keyboard connected, make the input view first responder on focus so it receives typed keys. iOS suppresses the software keyboard in that case. Track connections and disconnections through a public API such as GameController's `GCKeyboard.coalescedKeyboard`.

Request the keyboard from `workspace::NewFile` in `crates/zed/src/zed.rs`, the command palette, file search, tab switcher, file search bar and project search. The editor already requests it when the user taps text (Zed `7b7aeb9`).

Test the iOS backend or the pure keyboard decision logic. In Zed, check each entry point through `VisualTestContext::virtual_keyboard_requests` and verify that focusing the thread list sends no request.

### 14. Close panels with Back

The workspace records panel and thread list opening order. `BackAction` in `crates/zed/src/zed/ios/back_button.rs` closes the modal, then the last open panel or thread list, then navigates back in the active pane. An edge swipe follows the same path through `BackNavigation`. Show a close icon while anything can be dismissed.

In a workspace GPUI test, open two panels and the thread list without focusing them. Close them in reverse order, then navigate back in history.

### 15. Add the thread list to the native panel group

Include the thread list button, open state and action first in `PlatformPanelButtons`. Display its SF Symbol in the native group through `navigation_bar.rs`. Hide the status bar copy when the platform displays the button. Preserve the desktop layout. Cover the button in `test_platform_shows_panel_buttons`.

### 16. Make resize handles draggable by touch

Provide a generic GPUI resize handle with a touch area of at least 24 points. Like `min_touch_target`, it leaves layout unchanged. Claim a `TouchDragEvent` on first contact so the user can drag immediately. Preserve mouse behavior.

Use this API in `crates/workspace/src/dock.rs` and `crates/workspace/src/pane_group.rs`. Verify that a drag starting within the expanded area resizes the panel immediately, while dragging outside the area scrolls. Exercise a real panel handle in a workspace test.

### 17. Measure corner clearance

For folded, unfolded portrait and unfolded landscape, list controls whose touch area crosses a rounded corner or comes within 44 points of it. Record measured frames and screenshots in `artifacts/revue-coins.md`. Base fixes on those measurements.

## Coordination

Stages 13–16 ran in parallel in a shared working tree. Each contributor changed only their assigned files, ran Cargo for their crates and committed the stage without `upstreams/zed/Cargo.lock`. Stage 17 had exclusive use of the simulator until the corner review was complete. Simulator checks for the other stages followed.

## Results

| Stage | GPUI | Zed | Simulator evidence |
| --- | --- | --- | --- |
| 13. Keyboard requests | `622027d6` | `b75fb77` | In unfolded landscape, opening the thread list kept the keyboard closed, the palette opened it and Back dismissed it. Native input tests passed. |
| 14. Back | | `ce9275b`, `fb9186a` | In unfolded landscape, the thread list, bottom panel and right panel closed in reverse opening order. |
| 15. Thread list | | `ce9275b` | In unfolded landscape, the button appeared first and showed its selected state when open. |
| 16. Resize handles | `01a42993` | `640c997`, `ec16a4c` | In unfolded landscape, both the bottom panel and pane divider moved in both directions without a long press. |
| 17. Corners | | | `artifacts/revue-coins.md` records 55-point inner radii and 8- and 59-point outer radii. |
| 18. Bottom controls | | `2618cbb`, `38803e1` | In unfolded landscape, the status bar cleared the home indicator. In unfolded portrait, the top bar showed threads, Agent and Terminal. “…” contained the other panels and menus. The status indicators sat 38 points above the bottom. Folded, the vertical bar held the panels with the same 38-point status bar clearance. Back closed panels opened through the native bar in both postures. |

### Implementation decisions

- Split-pane variants of `NewFile` also request the keyboard. The current-pane tab switcher has no input and makes no request. With `GCKeyboard` connected, focused fields immediately accept hardware input.
- Back closes the last panel opened regardless of focus. A thread list hidden for lack of space retains its position in that order.
- A single tap inside the 24-point handle target belongs to the handle.
- Thread list icon buttons use their tooltip text as labels. The project menu is named “Project Options”.
- Stage 18 received user approval. Bottom bar backgrounds extend to the edge, with controls above the home indicator. The native top bar in unfolded portrait also shows panel buttons.
