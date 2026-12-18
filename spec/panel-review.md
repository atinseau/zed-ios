# Panels, thread sidebar and modals on iOS

The December 17, 2026 review used build `c292786` on Zed – Duo QA running iOS 27.1. In unfolded landscape, the window measured 951 × 669 points with roughly 870 points available to the left of the vertical bar. Folded portrait measured 466 × 678 points with about 380 points available. The recording and screenshots are in `artifacts/captures/panneaux/`.

The following sequences show consecutive timestamped frames from `bascules.mov`.

1. `1-fils-par-dessus-projet.png` shows Project docked on the left, the intermediate frame and the thread sidebar covering Project.
2. `2-fermeture-projet.png` shows four layouts in 50 ms while the hidden Project panel closes.
3. `3-reouverture-projet.png` shows Project reopening, the compressed editor and Project floating.
4. `4-fermeture-fils.png` shows the sidebar closing while Agent briefly retains its reduced width.

## 1. Desktop layout

- The window (`MultiWorkspace`) contains a full-height thread sidebar outside the workspace. Its default side is left (`agent.threads_sidebar.position`).
- The workspace contains a title bar, a center with panes and tabs, three docks and a status bar. Each dock holds several panels and displays one at a time.
- By default Agent is on the left, Project, Outline, Git and Collaboration are on the right, and Terminal and Debugger are at the bottom.
- A zoomed panel covers the center. One modal at a time appears at the top center, including the command palette, Quick Open and pickers. Context menus, dropdowns and notifications use overlay layers. Settings and About open separate windows.
- Narrow windows shrink docks through `clamp_panel_size` and also shrink the center. All panels stay docked.

## 2. Changes in the iOS fork

- The minimum center size is 60 columns by 8 lines in the buffer font, about 540 points wide by default (`crates/zed/src/zed/ios/layout.rs`).
- `Workspace::fit_docks_to_min_center_size` initially placed panels beside the center in opening order while preserving its minimum. Remaining panels floated along their edge with a shadow (`c9944b7`, `c0cbcf0`, `fa1b915`).
- Tapping the center, focusing a pane or opening another dock closed a floating panel. Opening the thread sidebar closed floating docks.
- The native navigation bar took over panel and sidebar buttons from the status bar and rail. Back closed the most recently opened panel.

Desktop workspaces have no minimum center size and retain their existing behavior.

## 3. Observed combinations

| Posture | Opening order | Result |
| --- | --- | --- |
| Unfolded landscape | Project (240 points) | Docked. |
| Unfolded landscape | Thread sidebar (300 points) | Docked. |
| Unfolded landscape | Agent | Always floated. Its flexible width took half the workspace and left fewer than 540 points for the center. |
| Unfolded landscape | Threads, then Project | Threads stayed docked. Project floated beside it over the editor. |
| Unfolded landscape | Project on the left, then Threads | Threads floated over Project and hid it. See sequence 1. |
| Unfolded landscape | Agent docked on the left, then Threads | The sidebar covered Agent except for its right edge. See the December 17 user screenshot. |
| Unfolded landscape | Floating Agent, then Threads | Agent closed and Threads docked. |
| Unfolded landscape | Threads, then Agent | Agent floated at 280 points instead of 430. |
| Folded portrait | Project, Threads, Terminal | Each side panel floated and replaced the previous floating panel. Terminal docked at the bottom. |

## 4. Findings

| ID | Observation | Evidence | Cause |
| --- | --- | --- | --- |
| C1 | Threads covered an open, selected left dock and the window title. Tapping the dock button closed the hidden panel. | Sequence 1 and user screenshot | The sidebar used the window edge without accounting for docks on that edge. |
| C2 | Layout depended on opening order. Closing Project docked Threads and shifted the workspace 300 points. | Sequences 1–3 | Opening order determined docking priority. |
| C3 | One tap affected two panels. Opening Threads closed floating Agent and opening a dock closed floating Threads. | Both simulator postures | Automatic dismissal rules in section 2. |
| C4 | Toggles produced an intermediate frame with a compressed or offset editor or stale Agent width. Each lasted 25–80 ms in a development build. | `bascules.mov` at 9.212, 11.890, 14.595 and 19.408 seconds, sequences 1–4 | `fit_docks_to_min_center_size` ran after layout using the last rendered bounds. Decisions took effect one frame later. |
| C5 | A strip of the center remained visible, often mid-word. It measured 80–140 points folded or half a tab unfolded. There was no indication that a tap would dismiss the panel. | Simulator | Only the shadow distinguished a floating panel. |
| C6 | Opening Threads changed Agent from 430 to 280 points. Closing Threads restored 430. | Sequence 4 | Floating width depended on a fraction of current workspace width. |
| C7 | Long presses on native buttons showed only the title. Desktop context menus also offered docking, width, button visibility and sidebar side. | `PanelButtons` in `dock.rs` and `sidebar_side_context_menu` | `NavigationBarItem` carried a single action. |
| C8 | The palette and Quick Open stayed centered above all content. Settings covered the display in its own window. | Simulator | Modal positioning worked. Auxiliary windows remain a separate issue. |

## 5. Desktop features available on iOS at review time

| Feature | Access |
| --- | --- |
| Toggle panels | Four native buttons in unfolded landscape, with the others under “…” |
| Move a panel | Settings › Panels, “workspace: move focused panel to next position” or `settings.json`. Moving Project left worked. |
| Flexible or fixed width | Settings via `agent.flexible` and `terminal.flexible` |
| Hide panel button | Settings via `button: false` |
| Thread sidebar side | Long press ◧ at the bottom of the sidebar for Left or Right, or use Settings › AI › Threads Sidebar Position. The long press was verified in code only. |
| Resize a dock or the sidebar | Touch handles or the increase/decrease dock size actions |
| Zoom a panel | ⤢ in the header |
| Shortcuts such as ⌘B, ⌘R and ⌘J | Hardware keyboard or … › View |
| Shortcut tooltips | Long press for the title |

All functions remained available. Finding the old context menu settings required navigating through … › Zed › Settings › Open Settings › Panels.

## 6. Proposals

1. **Compute layout before drawing (C4).** On each toggle or resize, use current window dimensions, insets, sidebar and dock sizes. Test the first frame in `workspace` with GPUI.
2. **Keep panels on the same edge visible (C1–C3).** Place the sidebar closest to the window edge, then the dock. When space runs out, float the panel nearest the center beside the docked panel. For example, opening Threads next to a docked Agent should dock Threads and float Agent beside it. Allow one floating panel at a time.
3. **Dim the exposed center (C5).** Add a light scrim, following iPadOS sidebars. A tap dismisses the floating panel. A slide animation was optional.
4. **Keep floating widths stable (C6).** Use each panel's saved or default width, capped at the workspace width.
5. **Add native long-press menus (C7).** Give `gpui_platform_ios`'s `NavigationBarItem` an optional menu through `UIBarButtonItem.menu`. In `navigation_bar.rs`, reuse the desktop Dock Left, Right, Bottom, Flex Width, Fixed Width and Hide Button actions, plus Left and Right for Threads.

## 7. Decisions considered

The alternatives on a shared edge were to float the inner panel beside the outer panel, replace the previous panel or retain opening order while preventing overlap. The review also considered limiting automatic dismissal to overlapping floating panels, adding a scrim and slide animation, and limiting the native menu to docking.

## 8. Outcome

On December 17 the team adopted all five proposals with the inner panel floating beside the outer one, a scrim and a full native long-press menu. The transition has no slide animation.

- `cf1a037` in `workspace` computes placement before drawing, prioritizes Threads at the edge, preserves the adjacent dock, stabilizes floating width and dims the center.
- `b04750ff` in `gpui_platform_ios` adds `NavigationBarItem::menu`.
- `0c274b2` shares `PanelButton::menu` and `SidebarButton::menu` between desktop status bar context menus and the native iOS bar.

Simulator checks confirmed that opening and closing panels no longer produced an intermediate frame. Dock Left, Right, Bottom, Flex Width, Fixed Width, Hide Button and both sidebar positions were available. See `artifacts/captures/panneaux/`.
