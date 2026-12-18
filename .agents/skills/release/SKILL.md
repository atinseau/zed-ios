---
name: release
description: Prepare or publish a Zed iOS release on the local Mac, including changelog, versioned tags, unsigned IPA, simulator ZIP and checksums. Use when asked for /release or a Zed iOS release. For upstream merges use the sync guide instead.
---

# Zed iOS release

Work from the repository root. Read [the release guide](../../../docs/releases.md) and [the patch register](../../../spec/patches.md). Use English for project files. All checks and builds run locally. Do not add a hosted workflow.

1. Fetch the root tags from origin and run `tools/release plan`. Check the master commit and both submodule pins. If the proposed version already exists remotely, inspect its tag and release before deciding whether to resume. Never reuse a tag for new code.
2. Review changes in all three repositories. Write the dated `CHANGELOG.md` section with user-visible effects, installation changes and known limitations. Deduplicate upstream and port commits. Keep internal cleanup out of the feature list. Commit the notes with the intended source references.
3. Check `tools/release notes VERSION`. Run the tests in the release guide, then `tools/release build VERSION` and `tools/release verify VERSION`. Install the local ZIP on the QA simulator. Exercise changes affecting touch, keyboards or SSH on the Duo when available. Report missing checks. Stop publication on any failed check or artifact mismatch.
4. A request to prepare a release ends with local files, checksums and notes. If publication is requested, push the tested master commit, then run `tools/release publish VERSION`. Only the four files selected by the command belong on GitHub. Never upload development IPAs, certificates, profiles or local logs.
5. Verify the public tag, rendered release notes, download links and SHA-256 digests. Report the release URL and the signing requirement. If an upload failed, inspect the draft and retry the same verified release. Stop on a conflicting asset, a changed commit or an existing public release.
