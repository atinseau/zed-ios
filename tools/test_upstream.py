"""Offline integration tests using two temporary Git forks."""

import tempfile
import unittest
from pathlib import Path

import upstream
from upstream import GPUI, git


def commit(repo, message):
    git(repo, "add", ".")
    git(repo, "commit", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def init(repo):
    repo.mkdir(exist_ok=True)
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "Test")
    git(repo, "config", "user.email", "test@example.org")
    git(repo, "config", "commit.gpgsign", "false")


def write_zed(repo, pin, version, packages):
    (repo / "Cargo.toml").write_text(
        f'[workspace.dependencies]\ngpui = {{git="{GPUI}", rev="{pin}"}}\n'
    )
    (repo / "Cargo.lock").write_text(
        "".join(
            f'[[package]]\nname="{name}"\nsource="git+{GPUI}?rev={pin}#{pin}"\n'
            for name in packages
        )
    )
    (repo / "crates/zed/Cargo.toml").write_text(f'[package]\nversion="{version}"\n')


class UpstreamTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        init(self.root)
        workspace = self.root / "upstreams"
        workspace.mkdir()
        self.zed = workspace / "zed"
        self.gpui = workspace / "gpui"
        for repo in [self.zed, self.gpui]:
            init(repo)
            git(
                self.root,
                "config",
                "--file",
                ".gitmodules",
                f"submodule.{repo.name}.path",
                f"upstreams/{repo.name}",
            )
        packages = ["gpui", "gpui_platform_ios"]
        for name in packages:
            folder = self.gpui / "crates" / name
            folder.mkdir(parents=True)
            (folder / "Cargo.toml").write_text(f'[package]\nname="{name}"\n')
        base = commit(self.gpui, "GPUI")
        (self.zed / "crates/zed").mkdir(parents=True)
        write_zed(self.zed, base, "1.34.0", packages)
        commit(self.zed, "Zed")
        for repo in [self.zed, self.gpui]:
            git(repo, "switch", "-c", "ios")
            (repo / "patch").write_text("iOS")
            commit(repo, "iOS")
            git(repo, "switch", "main")
        folder = self.gpui / "crates/metal"
        folder.mkdir()
        (folder / "Cargo.toml").write_text('[package]\nname="gpui_renderer_metal"\n')
        self.pin = commit(self.gpui, "Metal")
        (folder / "later").write_text("must stay out of the merge")
        commit(self.gpui, "After the pinned revision")
        write_zed(self.zed, self.pin, "1.35.0", [*packages, "gpui_renderer_metal"])
        self.target = commit(self.zed, "1.35.0")
        for repo in [self.zed, self.gpui]:
            git(repo, "update-ref", "refs/remotes/upstream/main", "main")
            git(repo, "switch", "ios")
            git(
                self.root,
                "update-index",
                "--add",
                "--cacheinfo",
                "160000",
                git(repo, "rev-parse", "HEAD"),
                repo.relative_to(self.root).as_posix(),
            )
        (self.root / ".cargo").mkdir()
        (self.root / ".cargo/config.toml").write_text(f'[patch."{GPUI}"]\n')
        commit(self.root, "Stable pair")
        self.base, self.targets = upstream.plan(self.root, "upstream/main", True)
        self.candidate = self.root / "artifacts/sync" / self.target[:12]

    def test_isolation_lock_and_repeated_sync(self):
        (self.zed / "patch").write_text("work in progress")
        upstream.prepare(self.root, self.base, self.targets)
        with self.assertRaisesRegex(ValueError, "Unfinished merge"):
            upstream.verify(self.candidate, self.target)
        for name in upstream.FORKS:
            repo = self.candidate / "upstreams" / name
            git(repo, "commit", "-m", "Merge upstream")
            self.assertEqual((repo / "patch").read_text(), "iOS")
            self.assertEqual(
                git(self.root / "upstreams" / name, "rev-parse", "HEAD"),
                self.base[name],
            )
        upstream.verify(self.candidate, self.target)
        self.assertEqual(
            upstream.candidate_revision(self.root, None, False), self.target[:12]
        )
        self.assertEqual(
            upstream.candidate_revision(self.candidate, None, True), self.target[:12]
        )
        self.assertEqual((self.zed / "patch").read_text(), "work in progress")
        self.assertFalse(
            (self.candidate / "upstreams/gpui/crates/metal/later").exists()
        )
        self.assertIn(
            'path = "upstreams/gpui/crates/metal"',
            (self.candidate / ".cargo/config.toml").read_text(),
        )
        with self.assertRaisesRegex(ValueError, "already prepared"):
            upstream.prepare(self.root, self.base, self.targets)
        zed = self.candidate / "upstreams/zed"
        (zed / "Cargo.lock").write_text('[[package]]\nname="gpui"\n')
        commit(zed, "Accidentally remove Git sources")
        with self.assertRaisesRegex(ValueError, "GPUI Git sources"):
            upstream.verify(self.candidate, self.target)

    def test_no_update_does_not_create_branches(self):
        upstream.prepare(self.root, self.base, self.base)
        self.assertEqual(git(self.root, "branch", "--list", "codex/sync-*"), "")
        self.assertFalse(self.candidate.exists())

    def test_conflict_is_reported_without_changing_the_index(self):
        git(self.zed, "switch", "main")
        (self.zed / "patch").write_text("upstream")
        target = commit(self.zed, "Conflict")
        git(self.zed, "switch", "ios")
        self.assertEqual(upstream.conflicts(self.zed, "HEAD", target), ["patch"])
        self.assertEqual(git(self.zed, "status", "--porcelain"), "")
        upstream.prepare(self.root, self.base, dict(self.targets, zed=target))
        candidate = self.root / "artifacts/sync" / target[:12]
        self.assertTrue(git(candidate / "upstreams/zed", "ls-files", "-u"))
        self.assertEqual(git(self.zed, "status", "--porcelain"), "")

    def test_mixed_pins_are_rejected(self):
        with (self.zed / "Cargo.toml").open("a") as manifest:
            manifest.write(f'other = {{git="{GPUI}", rev="{self.pin}"}}\n')
        commit(self.zed, "Inconsistent pins")
        with self.assertRaisesRegex(ValueError, "exactly one full GPUI revision"):
            upstream.gpui_revision(self.zed, "HEAD")


if __name__ == "__main__":
    unittest.main()
