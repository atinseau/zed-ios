"""Offline release checks. No GitHub writes or signing identities required."""

import json
import plistlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import release
import upstream
from test_upstream import commit, init


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.version = "1.35.0-2"
        self.notes = "### Improved\n\n- Group terminal keys."

    def archive(self, name=release.DEVICE, extra=()):
        archive = self.root / name
        device = name == release.DEVICE
        prefix = "Payload/Zed.app/" if device else "Zed.app/"
        with zipfile.ZipFile(archive, "w") as bundle:
            info = {
                "CFBundleShortVersionString": "1.35.0",
                "CFBundleIdentifier": "dev.zed.Zed-Dev",
                "DTPlatformName": "iphoneos" if device else "iphonesimulator",
            }
            bundle.writestr(prefix + "Info.plist", plistlib.dumps(info))
            binary = zipfile.ZipInfo(prefix + "zed")
            binary.external_attr = 0o100755 << 16
            bundle.writestr(binary, b"binary")
            bundle.writestr(
                prefix + "remote_server/zed-remote-server-macos-aarch64.gz", b"remote"
            )
            for path in extra:
                bundle.writestr(prefix + path, b"unexpected")
        return archive

    def test_extract_one_release_only(self):
        section = f"## {self.version} - 2026-12-18\n\n{self.notes}\n"
        changelog = (
            "# Changelog\n\n## Unreleased\n- Later\n"
            + section
            + "\n## 1.35.0-1 - 2026-12-18\n- Old\n"
        )
        self.assertEqual(release.release_notes(changelog, self.version), self.notes)
        for invalid in ("", section + section, section.replace("Group", "TODO")):
            with self.assertRaises(ValueError):
                release.release_notes(invalid, self.version)

    def test_reject_private_material_and_path_traversal(self):
        for path in (
            "embedded.mobileprovision",
            "_CodeSignature/CodeResources",
            "../../outside",
            "private.p12",
        ):
            with self.subTest(path=path), self.assertRaises(ValueError):
                release.verify_archive(self.archive(extra=[path]), self.version)
        with self.assertRaisesRegex(ValueError, "metadata"):
            release.verify_archive(self.archive(), "1.36.0-1")

    def test_integrity_and_commit_binding(self):
        pins = {
            "version": self.version,
            "commit": "1" * 40,
            "zed": "2" * 40,
            "gpui": "3" * 40,
        }
        self.archive(release.DEVICE)
        self.archive(release.SIMULATOR)
        (self.root / "release.json").write_text(json.dumps(pins))
        (self.root / "SHA256SUMS").write_text(
            "".join(
                f"{release.digest(self.root / name)}  {name}\n"
                for name in release.ASSETS[:-1]
            )
        )
        with patch.object(release, "snapshot", return_value=(pins, self.notes)):
            self.assertEqual(
                release.verify(self.root, self.version, self.root), (pins, self.notes)
            )
            (self.root / "personal.ipa").touch()
            with self.assertRaisesRegex(ValueError, "Unexpected"):
                release.verify(self.root, self.version, self.root)
            (self.root / "personal.ipa").unlink()
            (self.root / release.DEVICE).write_bytes(b"modified")
            with self.assertRaisesRegex(ValueError, "Checksum"):
                release.verify(self.root, self.version, self.root)
        with (
            patch.object(
                release,
                "snapshot",
                return_value=(dict(pins, commit="4" * 40), self.notes),
            ),
            self.assertRaisesRegex(ValueError, "another commit"),
        ):
            release.verify(self.root, self.version, self.root)

    def test_build_numbers_are_numeric_and_reset_for_each_zed_version(self):
        init(self.root)
        zed = self.root / "upstreams/zed"
        (zed / "crates/zed").mkdir(parents=True)
        init(zed)
        upstream.git(
            self.root,
            "config",
            "--file",
            ".gitmodules",
            "submodule.zed.path",
            "upstreams/zed",
        )

        def pin(version):
            (zed / "crates/zed/Cargo.toml").write_text(
                f'[package]\nversion="{version}"\n'
            )
            commit(zed, version)
            upstream.git(
                self.root,
                "update-index",
                "--add",
                "--cacheinfo",
                "160000",
                upstream.git(zed, "rev-parse", "HEAD"),
                "upstreams/zed",
            )
            commit(self.root, version)

        pin("1.35.0")
        for build in (1, 9, 10):
            upstream.git(self.root, "tag", f"ios-v1.35.0-{build}")
        self.assertEqual(release.versions(self.root), ("ios-v1.35.0-10", "1.35.0-11"))
        pin("1.36.0")
        self.assertEqual(release.versions(self.root), ("ios-v1.35.0-10", "1.36.0-1"))

    def test_resume_only_a_matching_draft(self):
        pins = {
            "version": self.version,
            "commit": "a" * 40,
            "zed": "b" * 40,
            "gpui": "c" * 40,
        }
        tag = f"ios-v{self.version}"
        body = release.release_body(pins, self.notes)
        self.assertIn(f"/releases/download/{tag}/{release.DEVICE}", body)
        self.assertIn(f"/gpui/tree/{pins['gpui']}", body)
        for name in release.ASSETS:
            (self.root / name).write_text(name)

        def asset(name):
            return {
                "name": name,
                "digest": "sha256:" + release.digest(self.root / name),
            }

        draft = {
            "tag_name": tag,
            "draft": True,
            "body": body,
            "assets": [asset(release.DEVICE)],
            "html_url": "test",
        }
        uploads = []

        def git(root, command, *args):
            return {
                "branch": "master",
                "remote": f"https://github.com/{release.REPOSITORY}.git",
                "tag": tag,
                "rev-parse": pins["commit"],
                "push": "",
            }[command]

        def gh(command, action, *args):
            if command == "api":
                return {
                    "user": "atinseau",
                    f"repos/{release.REPOSITORY}/git/ref/heads/master": pins["commit"],
                    f"repos/{release.REPOSITORY}/releases/1": json.dumps(draft),
                }[action]
            self.assertEqual(command, "release")
            if action == "list":
                return tag
            if action == "view":
                return "1"
            if action == "upload":
                name = Path(args[-1]).name
                uploads.append(name)
                draft["assets"].append(asset(name))
            elif action == "edit":
                self.assertEqual(uploads, list(release.ASSETS[1:]))
                draft["draft"] = False
            else:
                self.fail(action)

        with (
            patch.object(release, "verify", return_value=(pins, self.notes)),
            patch.object(upstream, "git", side_effect=git),
            patch.object(release, "gh", side_effect=gh),
            patch.object(
                upstream,
                "run",
                side_effect=AssertionError("unexpected external command"),
            ),
        ):
            draft["assets"][0]["digest"] = "different"
            with self.assertRaisesRegex(ValueError, "mismatched"):
                release.publish(self.root, self.version, self.root)
            self.assertEqual(uploads, [])
            draft["assets"][0] = asset(release.DEVICE)
            release.publish(self.root, self.version, self.root)
            self.assertFalse(draft["draft"])
            with self.assertRaisesRegex(ValueError, "cannot be replaced"):
                release.publish(self.root, self.version, self.root)
