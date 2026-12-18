# iOS patch register

These commits identify the main adaptations. To review a fork's complete changes after a merge, run `git diff --stat <upstream revision> HEAD`. Check behavior even when Git merges a file cleanly.

| Behavior | Starting points | Regression checks |
| --- | --- | --- |
| Zed for iOS and Duo layout | Zed `crates/zed/src/zed/ios`, `38803e1`, `1c6f3b4` | Build both targets. Open a project, fold and unfold the Duo, then check docks and keyboard insets. |
| SSH and remote terminals | Zed `3d4b92d`, `e485e7e`, `171aa0b` | Restart the matching server. Open a shell, type, delete, resize and reconnect. |
| Extensions and grammars | Zed `0db0f66`, `59653ac` | Verify Pulley, install an extension and check syntax highlighting. |
| Input and accessibility | Zed `049aa08`, `7b7aeb9`. GPUI `41e3f7a5`, `622027d6`, `dcf116b9` | Test UIKit input, software and hardware keyboards, and VoiceOver announcements. |
| Gestures, bars and windows | GPUI `01a42993`, `b04750ff`, `7aa9caef`, `48bf35d4` | Run GPUI touch target, long press and window tests. Test the UIKit window stack and verify the overflow menu on the Duo. |
| Markdown preview | Zed `786df3d` from [zed#67345](https://github.com/zed-industries/zed/pull/67345) and local follow-up `aa29963` | Compare the upstream implementation. Open a long document and immediately scroll to a heading. |

Retain adaptations required by iOS. Submit general GPUI and Zed improvements upstream separately, with their tests. Preserve authorship and the pull request reference when importing a patch. When upstream supplies equivalent behavior, remove the duplicate implementation during the merge, retain test coverage and update this register. Preserve the forks' published history.
