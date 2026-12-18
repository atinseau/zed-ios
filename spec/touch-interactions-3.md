# Touch interaction, third pass

This review follows [stages 13–18](touch-interactions-2.md). Apply the rules in [AGENTS.md](../AGENTS.md). Make reusable changes in Zed or GPUI, preserve desktop behavior and include GPUI tests and release notes.

## Findings on the iPhone Duo

1. The workspace reserves a minimum of 60 code columns and 8 lines in `crates/zed/src/zed/ios/layout.rs`. On a small screen, a panel or thread list that would shrink this area disappears silently through `Dock::closed_for_space` or `MultiWorkspace::sidebar_closed_for_space`. Zed still considers it open.
2. Opening the thread list hides the project panel and replaces it with a nearly identical message. It looks like the same message moved.
3. Moving the thread list to the other side can hide it and bring the project panel back. The user sees no list.
4. Back closes the last panel opened, even when hidden. Tapping the close icon can leave the visible UI unchanged, making the thread list appear impossible to dismiss.
5. The “…” and “New Thread” buttons on project headers in the thread list use `visible_on_hover`. A touch user cannot see them.

## Decisions

Follow the iPadOS sidebar model. A panel that cannot fit beside the editor opens over it, on the same edge and at its requested size. Keep hover controls visible when the primary pointer is coarse.

## Layout rules

- Enable this model only when the workspace has a minimum center size. The desktop default leaves it unset.
- An open panel remains visible either beside the center or floating over its edge.
- Place panels on each axis in the opening order already recorded by `Workspace::opened_panels`. The left and right docks and thread list share the horizontal axis. The bottom dock uses the vertical axis. Start with the oldest and place each beside the center if the minimum still fits. Float the rest. Opening another panel leaves earlier panels in place.
- Recalculate layout on rotation or folding without closing panels.
- Dismiss a floating panel on a tap in the center, even if the center already has focus. As with zoomed panels, also dismiss it when a center pane gains focus or another panel opens.
- Panel buttons, Back and session persistence all treat a floating panel as open.

## Stages

### 19. Float panels over the editor

In `crates/workspace`, replace `Dock::closed_for_space` and `Dock::opened_explicitly` with a `floating` state on the open dock. `Workspace::fit_docks_to_min_center_size` applies the rules on each axis in `opened_panels` order. `DockFit` tracks only the size already allocated.

Exclude floating docks from the row in `render_dock`. Draw them along the center edge below the zoomed panel, using a shadow and `occlude`. A flexible panel keeps its normal share of the width. Dismiss other floating docks through `dismiss_zoomed_items_to_reveal`. Handle focus changes in `handle_pane_focused` and taps through `capture_any_mouse_down`. Remove the special case in `capture_dock_state`. Document this layout in `crates/zed/src/zed/ios/layout.rs`.

Update workspace GPUI tests to cover floating docks, opening order, resizing without dismissal, center focus, opening another dock, session persistence and an unset minimum size.

### 20. Float the thread list over the workspace

In `MultiWorkspace`, replace `sidebar_closed_for_space`, `sidebar_kept_open` and `sidebar_fitted_width` with the list's floating state. The active workspace positions the list with left and right docks in `opened_panels` order. Draw a floating list over the workspace edge with a shadow. Keep `sidebar_open` independent of available space. Dismiss the floating list on center focus or when opening a dock. Opening the list dismisses floating docks.

Replace `test_sidebar_hides_while_it_leaves_too_little_room` with an unfold, fold and unfold sequence. The list starts beside the workspace, floats while folded, then returns beside it. Also open the project panel followed by the thread list and verify the project panel stays visible.

### 21. Show hover controls on touch screens

In `crates/ui`, retain the `visible_on_hover` group in `ButtonLike`. At render time, hide controls only on devices with a fine primary pointer, following `ListItem`. This covers `IconButton`, `Button` and `Disclosure`. Test that a mouse click outside the hover state misses the button while a coarse pointer can activate it.

### Fix found during testing without a project

When bounds change, the workspace clamps stored dock sizes to its width. On the first frame of opening the thread list on a folded Duo, the workspace shrank to 82 points before the list floated. This left the project panel at 76 points. With a minimum center size, constrain the floating dock to the available width while preserving its saved size. Keep the existing desktop behavior.

## Verification

Use the Zed – Duo QA simulator in both postures. Start without a project, open the project panel and then the thread list, move the list to the right and press Back.

## Results

| Stage | Zed | Simulator evidence |
| --- | --- | --- |
| 19. Panels | `c9944b7` | In unfolded landscape, the project panel stayed beside the editor. Agent floated and closed on an editor tap. Folded, the project panel floated and closed on an editor tap even with focus already there, or when Terminal opened. |
| 20. Thread list | `c0cbcf0` | In unfolded landscape, the list floated above the workspace without moving the project panel. Back closed the list and then the panel. Folded, tapping the editor dismissed the floating list. |
| 21. Hover controls | `179fc05` | In unfolded landscape and folded mode, every project header showed “+” and “…”. Tapping “…” opened the menu. Moving the list to the right while folded kept it visible. |
| Dock sizes | `fa1b915` | In unfolded landscape without a project, the project panel retained 240 points after opening the list while folded. The list floated on either side. Back closed panels in order and the console showed no panic. The folded case also ran before the fix with the panel, list, side change and Back. |
