# Touch interaction and accessibility on iPhone Duo

This specification records the December 15, 2026 review. Screenshot numbers, measured frames and accessibility trees refer to `artifacts/captures/revue/`. Follow [AGENTS.md](../AGENTS.md) when working on Zed or GPUI. The [second](touch-interactions-2.md) and [third](touch-interactions-3.md) passes document later changes.

## 1. Findings

### 1.1 Duo configurations

| Posture | Orientation | Window in points | Corner radii in points | System bar |
| --- | --- | --- | --- | --- |
| Folded | Portrait | 466 × 678 | 8 at hinge, 59 outside | Vertical, right |
| Folded | Landscape, both directions | 678 × 466 | 8 and 59 depending on rotation | Vertical, right |
| Partially open | Portrait | 669 × 951 | 55 | Horizontal, top |
| Unfolded | Portrait | 669 × 951 | 55 | Horizontal, top |
| Unfolded | Landscape | 951 × 669 | 55 | Vertical, right |

iOS places the status bar at the top when the vertical bar is absent.

### 1.2 Problems

| ID | Observation | Where | Evidence | Cause |
| --- | --- | --- | --- | --- |
| P1 | Back, the command palette, Quick Open, tab switcher and “…” disappear. Only an undiscoverable left-edge swipe closes Settings. | Unfolded portrait and partially open | 50, 60, 62, 63, `arbre-accessibilite-partiel.txt` | `gpui_platform_ios` hides navigation when the vertical bar is absent through `setNavigationBarHidden` in `ios/window.rs`. |
| P2 | VoiceOver sees only five native buttons. The editor appears as a 1 × 1 point text field at the origin. | All | `arbre-accessibilite-deplie-paysage.txt` | The backend lacks `a11y_init` and `a11y_tree_update`. |
| P3 | Long presses open no context menu in Project, Git, Outline or Terminal. Touch users cannot create, rename or delete files there. | All | 23 | These panels listen for `MouseButton::Right`. Only `ui::right_click_menu` and the editor handle long presses. |
| P4 | The tab close target measures 16 points, arrows, `+`, split, zoom and status controls 22, and rail buttons 32. The review uses a 44-point target. | All | XCUITest measurements and screenshots | Mouse-sized controls. |
| P5 | Rounded corners clip status bar controls and the window title. Between 63% and 70% of the thread list target falls outside the screen. | Unfolded, partially open and folded landscape | 09, 41 | Content extends into the curved edge. |
| P6 | The keyboard can cover Agent input, the bottom dock and status bar. | All, from code review | 66 | Zed ignores `WindowInsets::ime` and `Window::fully_visible_bounds`. |
| P7 | Tab overflow and active panes are difficult to identify. Tabs and pane dividers cannot be dragged. `+`, split and zoom disappear on focus loss. The picker previews the highlighted tab and shows a close icon on that row alone. | All | 03, 08, 10, 11, 15, 17, 18 | Hover and keyboard focus drive visibility. `on_drag` only responds to the mouse. |
| P8 | The rail scrolls without an indicator. Project is hidden in unfolded landscape and four of seven buttons are hidden in folded landscape. | Unfolded landscape and folded | 03, 21, 40, 42 | No scroll indicator. |
| P9 | Menus extend under the native vertical bar. | Folded portrait | 31 | `anchored` uses window edges and ignores safe areas. |
| P10 | After folding, two panes are about 187 points wide each. The sidebar leaves 294 points for the editor in folded landscape. A dock closed by folding stays closed in unfolded portrait. | Folded and unfolded portrait | 30, 41, 68, 69 | Minimum center sizing does not protect individual panes. |
| P11 | iOS text size and Increase Contrast have no effect. In the light theme, line numbers measure 1.98:1 and comments 2.19:1. | All | 61 | GPUI does not forward these preferences. Desktop shares theme colors. |
| P12 | Local projects show “Failed to spawn terminal… pw not found”. Menu shortcuts do not respond to a hardware keyboard. | All | 64 | Local processes are unavailable on iOS and `gpui_platform_ios` does not deliver key events. |

## 2. Principles

1. Fix platform gaps in `upstreams/gpui/` on `ios/native-views` with tests and an entry for `upstreams/gpui/RELEASE_NOTES.md`. Change Zed behavior in its owning crate.
2. Preserve desktop behavior. Use safe areas, corner radii, system bar items, keyboard overlap, pointer type or defaults in the `"ios"` block of `assets/settings/default.json`.
3. Detect touch through the primary pointer, following CSS `pointer: coarse`. Shared UI components should use that capability on any platform. Reserve `cfg(target_os = "ios")` for actual iOS constraints.
4. Use native navigation buttons and menus wherever UIKit supplies them.
5. Test each stage with GPUI on Mac, all six simulator configurations and the physical device.

## 3. Implementation stages

### 1. Existing iOS settings

For P7, document both overrides in the `"ios"` block of `assets/settings/default.json`.

| Setting | iOS value | Reason |
| --- | --- | --- |
| `active_pane_modifiers.border_size` | `2.0` | A border identifies the input pane without hover. |
| `tab_switcher.show_file_preview` | `false` | A highlighted tab should remain a candidate until selected. |

Check both overrides and desktop defaults in `test_default_settings_ios_overrides` in `settings_store.rs`.

### 2. Rounded corners

For P5, add `rounded_corner_inset(corner, distance)` to `WindowInsets`. At a vertical `distance` from an edge of radius `r`, the horizontal inset is `r − √(r² − (r − distance)²)` when `distance < r`, otherwise zero.

In `workspace::status_bar` and `title_bar`, add the appropriate inset at the bar's mid-height to each side. Preserve the background behind the home indicator through `inset_by_safe_area`. Desktop windows report no corner radius.

Test `rounded_corner_inset` at zero, inside the curve and beyond it. In `workspace`, simulate 55-point corners on a 951 × 669 window. The first status button starts at least 17 points from the left and stays in its original position without rounded corners.

### 3. Menus in visible bounds

For P9, constrain `anchored` menus, dropdowns and tooltips to `Window::fully_visible_bounds`. On desktop `fully_visible_bounds` covers the window. Verify placement with and without an 84-point right inset.

### 4. Software keyboard

For P6, make `inset_by_safe_area` in `workspace.rs` account for `WindowInsets::ime.bottom`. Keep the center, docks and status bar above the keyboard. Restore the original position and background behind the home indicator when it disappears. Desktop `ime` is zero.

In `workspace`, simulate a 300-point keyboard and verify the status bar moves up 300 points and returns. Check the physical device when Device Hub attaches a hardware keyboard.

### 5. Native navigation in every posture

For P1, show the navigation bar in `gpui_platform_ios` whenever it has items. Without the vertical bar, place it below the status bar and include it in the safe area. With a vertical bar, retain the `UIWindow` inset. Update `WindowInsets::bar_items` on posture changes.

Keep the vertical rail below the native controls. In horizontal mode use the free strip above the controls. Simulate a 128-point top inset with native controls occupying the last 50 points. Rail buttons must stay within the first 78 points. Verify Back, three commands and More in every posture through XCUITest. The horizontal bar costs about 50 points in unfolded portrait and partially open configurations.

### 6. Coarse pointers

For P4, P7 and P8, expose `Window::primary_pointer_is_coarse`. Return true on `gpui_platform_ios`, query `(pointer: coarse)` on `gpui_platform_web` and return false on macOS, Linux and Windows. Simulate both values in tests.

Allow expanded touch targets without layout changes. Check real bounds before expanded bounds and use the closest eligible center for overlaps. For coarse pointers only, apply these changes.

- Expand `ui::ButtonLike` targets to 44 × 44 points for tabs, the status bar and the rail.
- Show `ui::ListItem` content from `end_slot_on_hover` persistently, including a close button on every picker row.
- Keep `+`, split and zoom in `default_render_tab_bar_buttons` in `pane.rs` regardless of focus.
- Show the `ui` scrollbar when tabs or the rail overflow. Scroll the active panel button into view.

Test each behavior with coarse and fine pointers.

### 7. Long press and secondary click

For P3, dispatch a right `MouseDownEvent` and `MouseUpEvent` at the touch origin when no handler claims the initial long press. Existing handlers in `ui::right_click_menu` and the editor must receive no duplicate click. This enables existing panel menus on `gpui_platform_ios` and `gpui_platform_web` without desktop changes. Test claimed and unclaimed presses and a real `project_panel` entry.

### 8. Touch dragging

For P7, start `on_drag` after a long press followed by movement. Dismiss any context menu when dragging starts and drop on release. Ordinary movement still scrolls. Resize handles can claim `TouchDragEvent` immediately because they do not scroll. Expand their coarse targets as in stage 6. Test drag and drop, scrolling, tab reordering and pane resizing while preserving mouse behavior.

### 9. Layout when folding

For P10, extend `Workspace::set_min_center_size` behavior. When the center cannot accommodate every pane's minimum width and height, display only the active pane. Keep the split tree in the session and restore the other panes when space permits. Apply the same space constraints to the thread list and docks. Desktop workspaces set no minimum.

Test two panes and the thread list at 951 points, then 466, then 951 again. In unfolded portrait, a 240-point project panel cannot fit beside 60 columns, as documented in `docs/src/development/ios.md`. See D2.

### 10. Local terminals and hardware keyboards

For P12, handle the local process restriction with `cfg(target_os = "ios")` in `project` and `terminal_view`. Explain that shells run remotely, offer to open a remote project and hide Open in Terminal for local projects. Retain remote terminals.

In `gpui_platform_ios` use `pressesBegan:`, `pressesEnded:` and `pressesCancelled:` to emit `KeyDown`, `KeyUp` and `ModifiersChanged`. Pass unhandled text through `UIKeyInput`. Use Command for `Modifiers::secondary` on Apple platforms and Control on Linux and Windows. Test the iOS empty state, platform modifiers and ⌘⇧P with the Mac keyboard captured by Device Hub.

### 11. System accessibility preferences

For P11, expose the scale derived from `preferredContentSizeCategory` in `gpui_platform_ios` and update it when preferences change. Other platforms return 1. Report increased contrast through `UITraitCollection.accessibilityContrast`. Scale editor and UI fonts after applying user settings, preserving stored values. Test effective sizes with a simulated scale in `theme`.

### 12. VoiceOver

For P2, implement `a11y_init` and `a11y_tree_update` in `gpui_platform_ios`. Use `accesskit_consumer` to build `UIAccessibilityElement` objects exposed through the Metal view's `accessibilityElements`. Convert roles, labels, values and states. Route activation, increments, decrements and scrolling back through `ActionRequest`.

Post `UIAccessibilityLayoutChangedNotification` on tree changes and `UIAccessibilityScreenChangedNotification` when windows or modals open. Position the input view at the focused editor using input handler bounds. Test the pure Rust conversion on Mac and use XCUITest to inspect labels and activate a tab in the simulator.

## 4. Order and dependencies

| Stage | Modified crates | Depends on | Size |
| --- | --- | --- | --- |
| 1. iOS settings | `assets/settings` | None | Small |
| 2. Rounded corners | `gpui`, `workspace`, `title_bar` | None | Small |
| 3. Menus in the visible area | `gpui` | None | Small |
| 4. Software keyboard | `workspace` | None | Small |
| 5. Navigation bar | `gpui_platform_ios`, `workspace` | None | Medium |
| 6. Coarse pointer | `gpui`, `gpui_platform_ios`, `gpui_platform_web`, `ui`, `workspace` | None | Medium |
| 7. Long press | `gpui` | None | Small |
| 8. Touch dragging | `gpui`, `workspace` | Stage 6 for the handles | Medium |
| 9. Layout when folding | `workspace`, `crates/zed/src/zed/ios` | None | Medium |
| 10. Terminal and keyboard | `project`, `terminal_view`, `gpui`, `gpui_platform_ios` | None | Medium |
| 11. System preferences | `gpui`, `gpui_platform_ios`, `theme`, `settings_content` | None | Medium |
| 12. VoiceOver | `gpui_platform_ios` | None | Large |

Prioritize tabs through stages 1, 6 and 8, then follow table order. Keep Zed and GPUI commits separate. Update `docs/src/development/ios.md` with each stage, especially its GPUI gaps section.

## 5. Verification

Source `tools/env.sh` before running Cargo. Run `cargo test -p <crate> --lib` for affected crates, `./script/clippy` and `cargo check -p zed` for desktop, `script/check-ios` for both iOS targets and `cargo clippy` in `upstreams/gpui/` for affected GPUI crates.

The simulator test `testPilote` under `artifacts/fps-defilement` replays the review in each configuration and records a screenshot and accessibility tree. Use Device Hub for posture changes. Confirm corner taps and the software keyboard on the physical device because the simulator accepts taps outside visible corners and may hide the keyboard.

| Issue | Acceptance criteria |
| --- | --- |
| P1 | Back, the three commands and More work in all six configurations. |
| P2 | VoiceOver reads and activates tabs, status and rail controls, and project entries. |
| P3 | Long presses open menus in Project, Git, Outline and Terminal. |
| P4 | Every button has at least a 44 × 44 point target without stealing taps from neighbors. |
| P5 | Every title and status bar control responds on the first tap on hardware. |
| P6 | The active field, bottom dock and status bar stay above the keyboard. |
| P7 | Tab overflow and active panes are visible. Reordering and resizing work. `+`, split and zoom stay put. Each picker row can close. |
| P8 | The rail indicates overflow and shows the active panel button. |
| P9 | Menus stay clear of native bars and the keyboard. |
| P10 | The editor retains its minimum size after folding. Panes and the thread list return on unfolding. |
| P11 | System text size affects Zed. |
| P12 | Local projects show no terminal error. A hardware keyboard opens the palette with ⌘⇧P. |

## 6. Decisions

| ID | Decision and rationale |
| --- | --- |
| D1 | Use the native horizontal bar in unfolded portrait and partially open postures despite the 50-point cost. It supports VoiceOver, large content labels, Button Shapes, Bold Text, Increase Contrast, Switch Control and keyboard navigation. It also works on iPhones without the vertical bar. |
| D2 | Retain a 60-column center minimum. A 50-column minimum would only fit at the default font size and would clip many lines. The panel remains a tap away. |
| D3 | Scale both UI and editor text with iOS preferences, following Apple's content scaling. |
| D4 | Let `theme` select a high-contrast theme as it does for light and dark appearances. Retain desktop themes. |
| D5 | Reassess tab movement after closing on hardware after stages 6 and 8. Expanded targets may suffice. |
| D6 | Choose GPUI API names per stage under `upstreams/gpui/AGENTS.md` and review them in commits. |
| D7 | Start with stages 1, 6 and 8 to prioritize tabs, then follow table order. |

## 7. Remaining review gaps

Check partially open landscape, actual VoiceOver navigation, the visible software keyboard, physical corner taps and populated Git and Agent panels. The review simulator had no configured repository or model.

## 8. Progress recorded on December 15, 2026

| Stage | GPUI commits | Zed commits |
| --- | --- | --- |
| 1. iOS settings | | `4795123` |
| 2. Rounded corners | `bb60737d` | `bcabfc1` |
| 3. Visible menu bounds | `8657749a` | |
| 4. Software keyboard | | `1c6f3b4` |
| 5. Native navigation | `55d3c6d4` | `feeee55` |
| 6. Coarse pointers | `ec0368fb`, `1cc9db17` | `a535476`, `0818024`, `172ac2d`, `095cf2e` |
| 7. Long press and secondary click | `e06b40c4` | `65f48cd` |
| 8. Touch dragging | `448aa319` | `43c9d0c`, `767d684` |
| 9. Layout when folding | | `28cbcfe` |
| 10. Local terminal and hardware keyboard | `d7ef8eb4` | `26b8b6c` |
| 11. System preferences | `c94d25b6` | `93b89b1` |
| 12. VoiceOver | `41e3f7a5` | `388f3b6` |

GPUI `38685703` measures keyboard overlap with the window. The previous implementation used the full frame height even when the keyboard was below the screen. Zed `5bded0d` documents touch support in `docs/src/development/ios.md`.

### Differences from the original plan

- Expanded targets defer to other registered targets. They can still capture a tap on an adjacent unregistered element, such as a tab label beside its close button. Deferring to all elements failed because containers also receive touches.
- The tab bar and rail show the `ui` scrollbar. Automatic scrolling to the active panel button remains open.
- Pane dividers initially accepted drags within 16 points while letting taps through. Docks used `on_drag` with a long press. Stage 16 revisits this behavior.
- Hover tooltips stay hidden after touch input. This was verified in the simulator. A long press shows a tooltip only if nothing stops secondary-click propagation. Preventing the default action alone is insufficient because focus handlers do so on every press. Moving an unclaimed long press no longer scrolls the list.
- The title and status bars use bounds from the previous frame. Insets can lag one frame after a posture change.
- The simulator hides the software keyboard with a hardware keyboard attached. `test_content_ends_above_the_software_keyboard` covers the layout. Device confirmation remains open.
- In unfolded portrait and partially open postures the horizontal bar occupies the free strip, leaving panel buttons in the status bar at this stage.
- Panes use a separate minimum of 40 columns and 8 lines through `Workspace::set_min_pane_size`. Two 60-column panes would never fit side by side. Configure this in `crates/zed/src/zed/ios/layout.rs`. The remaining pane uses zoomed bounds.
- The thread list takes priority over docks. It hides only if closing every dock still leaves too little room for the center.
- GPUI `6aa92611` repeats handled keys such as arrows and shortcuts after 0.5 seconds and every 0.1 seconds thereafter. UIKit handles repeating letters. Verify this on hardware.
- `Project::supports_terminal` returns false for local iOS projects, including Agent terminals. Session restoration skips local terminals. The iOS empty-state test compiled but its simulator binary hung during this review.
- `theme` accepts `light_high_contrast` and `dark_high_contrast`. Only iOS reported the preference at review time.
- Zed `415365f` enables accessibility by default on iOS. Desktop retains `ZED_EXPERIMENTAL_A11Y=1`. GPUI builds the tree on request. XCUITest verified pixel-to-point conversion in both postures (GPUI `57f4c917`). Tabs expose role, title and selection. Icon buttons use tooltip text (Zed `d52024e`). Nested controls are read separately and disabled controls are dimmed (GPUI `98243d00`). VoiceOver itself still requires hardware testing.
- GPUI `3e9396fe` moves the input view with the caret via `update_ime_position` and passes touches through. Dictation was unavailable in the simulator.
- On vertical bars, native panel buttons form a second group with SF Symbols and selection state (GPUI `8d94a7e9`, Zed `ddc6bb6`). Overflow items share one “…” menu with application menus. `App::set_window_appearance` keeps native controls aligned with the Zed theme.

### Remaining device work

Verify stages 4 and 12 on hardware, including software keyboard visibility, VoiceOver, caret dictation and letter repetition. Reevaluate D5.
