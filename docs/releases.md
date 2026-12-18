# Local releases

Release preparation runs on an Apple silicon Mac. GitHub Actions is disabled.
The repository skill is [`$release`](../.agents/skills/release/SKILL.md). In Codex,
select **release** in the skills menu or ask for `/release`. The same commands
work in a terminal.

## Choose a version

Start with a full clone on `master`, initialized submodules, the tools in the
[build guide](../README.md#build-from-source) and the GitHub CLI signed in as
the owner for publication.

```bash
git fetch origin --tags
tools/release plan
```

The version comes from Zed's manifest. The build number starts at 1 for
each new Zed version. The plan compares the workspace and both forks with
the previous tag, using the paths recorded at that revision.

Write a section in [CHANGELOG.md](../CHANGELOG.md) with a heading such as
`## 1.35.0-2 - 2026-12-18`. Use short bullets organized by user impact.
Commit the notes and pin the tested fork revisions before packaging.

## Run checks locally

```bash
uv run --managed-python python -B -m unittest discover -s tools
tools/upstream validate --here --zed "$(git -C upstreams/zed rev-parse HEAD)" --only build
tools/upstream validate --here --zed "$(git -C upstreams/zed rev-parse HEAD)" --only gpui
```

For transport changes, run the SSH and PTY regressions as well.

```bash
source tools/env.sh
(
  cd "$ZED"
  cargo test --locked -p remote --features russh --lib transport::
  cargo test --locked -p remote_server --lib test_quit_disconnects_released_project
  cargo test --locked -p terminal --lib test_external_pty
  cargo test --locked -p terminal_view --lib keyboard
)
```

## Build and inspect

Replace the example version with the output of the plan.

```bash
version=1.35.0-2
tools/release notes "$version"
tools/release build "$version"
tools/release verify "$version"
qa=$(tools/duo.sh create qa)
tools/install --from "artifacts/releases/ios-v$version" simulator "$qa"
```

The notes command previews the GitHub release text with versioned downloads
and exact source links. The build produces two optimized bundles. It clears signing overrides and
rejects embedded provisioning profiles. The simulator retains its ad hoc
signature. The iPhone IPA has no signature and must be signed by its user.
Both include the matching remote server for macOS on Apple silicon.

The local output directory contains only `Zed-iOS.ipa`,
`Zed-iOS-simulator.zip`, `release.json` and `SHA256SUMS`. Keep personal
development builds in `artifacts/build/`. For a hardware test use
`tools/install --from "artifacts/releases/ios-v$version" device "$UDID"`
with your own signing identity and profile. Check the [relevant behaviors](../spec/patches.md).

## Publish

After checking the build, push the exact tested commit to master.

```bash
git push origin master
tools/release publish "$version"
```

Publication verifies the source revisions and archives again. It creates an
annotated tag, uploads the four files to a draft, compares their remote
digests with the local files, then publishes the release as latest. Repeating
the command can resume a matching draft. A published release or mismatched
artifact stops the command. Do not overwrite assets or move tags.

To recover an older version, use the corresponding release or a recursive
checkout of its tag. For a corrective release, commit a fix and advance the
build number. See the [sync guide](../spec/upstream-sync.md) for restoring
submodule revisions.
