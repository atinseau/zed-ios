# Updating Zed and GPUI

The root repository pins a pair of tested commits. Each iOS branch tracks its counterpart on `origin`. Fetch changes from `upstream/main`. Always use the GPUI revision in the target Zed commit's `Cargo.toml`.

## Preview an update

Run the following commands at the repository root. You need Git with `merge-tree --write-tree` support and uv with Python 3.11 or later. The wrapper sources `tools/env.sh`.

| Command | Behavior |
| --- | --- |
| `tools/upstream status` | Fetches upstream branches and reports versions, revisions and existing local candidates. |
| `tools/upstream check` | Simulates both merges. Conflicts appear in the report and count as a successful simulation. |
| `tools/upstream sync --zed e3fce01cb7a8` | Prepares both merges at the specified Zed commit. Omit `--zed` to use the current head of main. |
| `tools/upstream validate --zed e3fce01cb7a8` | Tests an existing candidate. The revision is optional when there is only one candidate. |

Use `--offline` with the first three commands to use existing Git references. Online runs add a fetch-only `upstream` remote if missing. Deepen shallow clones if Git cannot find a common ancestor. Review any change in GPUI ancestry or rollback to an older revision manually.

The starting point is the pair of submodule references recorded in the root commit. Local edits and fork commits outside this pair stay in their original worktrees. To include a change, publish its fork commit and record its submodule reference first.

## Prepare and test a candidate

`sync` creates three worktrees on `codex/sync-<first 12 characters of the Zed SHA>` under `artifacts/sync/<12 characters>/`. Keep these Git worktrees throughout review. Repeating the command with the same branch name leaves existing merges untouched. The command performs no pushes.

1. Review `git status` in the candidate's `upstreams/gpui` and `upstreams/zed` directories. Git may reuse a previous conflict resolution through `rerere`. Review it before staging. A fork that already includes the target needs no merge commit.
2. Resolve conflicts in the component that owns the behavior. Check the [patch register](patches.md). Use the same `rev` for every GPUI dependency in Zed, including `gpui_platform_ios`. Inspect the regenerated paths in `.cargo/config.toml`.
3. Stage each resolved file explicitly. Review `git diff --cached --check` and `git diff --cached`, then run `git commit` in each fork with a pending merge. Keep the upstream GPUI Git sources in the committed `Cargo.lock`. Leave local path substitutions and their extra dependencies unstaged.
4. From the original repository root, run `tools/upstream validate`. To repeat one step, use `--only sources`, `--only gpui`, `--only build`, `--only native` or `--only duo`. In a separate clone of a candidate branch, initialize the submodules and Rust toolchain, then use `--here --zed <upstream commit>`.
5. Check menus, VoiceOver, text input and the remote terminal in all four Duo postures. Save evidence in `artifacts/`. The automatic smoke test checks the process and captures the outer display. Switch postures in Device Hub.

Full validation checks ancestry and dependencies, runs GPUI tests on macOS, checks both iOS targets and macOS, runs Clippy and the terminal keyboard test, builds the simulator app and tests UIKit on the candidate's QA Duo. Each candidate uses the main checkout's Rust tools and separate `target` directories. Set `CARGO_BUILD_JOBS=8` to limit parallelism. Run the offline Git integration tests with `uv run --managed-python python -B tools/test_upstream.py`.

## Publish after review

Push the candidate branches of both forks to their respective `origin` remotes. In the root candidate worktree, stage just `upstreams/zed`, `upstreams/gpui` and `.cargo/config.toml`. Verify the hashes, commit the pair and push the root branch for review. The permanent branches remain available during testing.

After approval, verify that each permanent branch is still an ancestor of its tested candidate. If any branch has advanced independently, integrate its changes and repeat validation. Fast-forward `origin/ios/native-views` and `origin/ios/target` first, then `origin/master`. Stop if any push fails. Never force-push or overwrite a tag. Use the [local release workflow](../docs/releases.md) to prepare the changelog and publish an annotated tag with verified downloads.

## Restore the first release

Clone the tag into a separate directory to inspect the original build without changing your checkout.

```bash
git clone --branch ios-v1.34.0-1 --recurse-submodules git@github.com:atinseau/zed-ios.git zed-ios-1.34
cd zed-ios-1.34
```

The tag predates the tools directory rename. Follow its README to install the toolchain and run `script/check-ios` from the Zed submodule. Certificates, downloaded tools and signed development IPAs remain local. To roll back the stable branch, create a new root commit restoring both submodule references and the matching GPUI overrides for the current layout, then repeat validation.
