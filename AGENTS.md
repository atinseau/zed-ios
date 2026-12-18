# Zed for iOS

## Repository language

**Write all repository content in English.** This rule applies to every new or
modified file in this repository and to our changes in the Zed and GPUI forks.
Use English for file and directory names, code identifiers, comments, tests,
fixtures, CLI commands and flags, help, logs, errors, documentation, release
notes, branch names, commit messages and pull requests. Translate existing
French wording when you touch a file. Preserve upstream localization resources,
literal test data and external identifiers when their exact spelling matters.
Use the user's preferred language for conversation.

## Project

Build Zed itself for iOS. The iPhone Duo is the reference device. Read
`README.md` and `spec/ios-target.md` before starting. The application source
lives in the `upstreams/zed/` fork.

- Change behavior where Zed defines it, following the project's conventions.
  Do not patch dependencies in `.cargo/`, apply external fixes, mask symptoms
  with hardcoded values or build parallel views or crates.
- Preserve desktop behavior, settings, shortcuts, actions and public APIs.
  Zed must still build and run on macOS, Linux and Windows.
- Isolate iOS code with `cfg(target_os = "ios")`, platform-specific
  `[target.'cfg(target_os = "ios")'.*]` sections in Cargo manifests,
  `crates/zed/resources/ios` or `crates/zed/src/zed/ios`.
- Change a shared crate only for a desktop improvement or an identified iOS
  constraint. Include GPUI tests with each such change.
- Zed pins `zed-industries/gpui` in `upstreams/zed/Cargo.toml`. Fix GPUI gaps in
  `upstreams/gpui/` on `ios/native-views`. The workspace uses the local checkout through
  `[patch]` in `.cargo/config.toml`. Follow `upstreams/gpui/AGENTS.md` and include an
  entry for `upstreams/gpui/RELEASE_NOTES.md` using the release note format required
  by that revision.
- Never commit the removal of GPUI `source` lines from `upstreams/zed/Cargo.lock` caused
  by the local Cargo patch.
- The submodules track `atinseau/zed` and `atinseau/gpui`. Use `upstream`
  only to fetch from `zed-industries`. After committing in a fork, push to
  `origin` before committing the new submodule reference in the root repository.

## Verification

- Source `tools/env.sh` before running any Cargo command.
- From `upstreams/zed/`, run `script/check-ios` for both iOS targets, then
  `cargo check -p zed` and `./script/clippy` for macOS.
- This Mac has no Linux or Windows cross-compiler. Test common code on macOS
  and verify platform-specific code on its target platform.

## Releases

When the user asks for `/release`, follow the [release skill](.agents/skills/release/SKILL.md).
Run builds and tests locally. Publish only the unsigned iPhone IPA, simulator ZIP,
source manifest and checksums. Keep personal development IPAs on the Mac.
