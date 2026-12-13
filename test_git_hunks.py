"""Exercise the paired Mac helper against the Git CLI in temporary repositories."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HELPER = Path(__file__).resolve().parent / "build/zed-git"


class HunkTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.file = self.root / "duo [x] 🦀.txt"
        info = self.root.stat()
        self.env = dict(PATH="/usr/bin:/bin", HOME="/var/empty", GIT_CONFIG_NOSYSTEM="1",
                        ZED_PROJECT=f"{info.st_dev}:{info.st_ino}")
        self.git("init", "-q")
        self.git("config", "user.name", "Duo QA")
        self.git("config", "user.email", "test@localhost")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "core.filemode", "true")
        self.git("config", "core.precomposeUnicode", "true")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env)

    def call(self, cmd, revision="", fail=False):
        data = json.dumps(dict(command=cmd, revision=revision)).encode()
        raw = subprocess.check_output([HELPER, "--paired-git"], cwd=self.root, env=self.env, input=data)
        reply = json.loads(raw)
        if fail:
            self.assertIn("Err", reply)
            return reply["Err"]
        self.assertIn("Ok", reply)
        return reply["Ok"]

    def seed(self, data):
        self.file.write_bytes(data)
        self.git("add", "--", self.file.name)
        self.git("commit", "-qm", "base")

    def review(self, staged=False):
        revision = self.call("Status")["revision"]
        return self.call({"Diff": dict(path=self.file.name, staged=staged)}, revision)

    def action(self, report, position=0):
        info = report["review"]
        return {"Hunk": dict(path=info["path"], staged=info["staged"],
                             token=info["blocks"][position]["token"])}

    def apply(self, report, position=0):
        return self.call(self.action(report, position), report["revision"])

    def indexed(self):
        return self.git("show", ":" + self.file.name)

    def test_partial_index_both_directions_and_commit(self):
        gap = b"unchanged\r\n" * 12
        def content(left, middle, right):
            return gap.join([left + b"\r\n", middle + b"\r\n", right])
        base = content(b"000", b"111", b"222")
        self.seed(base)
        first = content(b"aaa", b"111", b"222")
        self.file.write_bytes(first)
        other = self.root / "other.txt"
        other.write_bytes(b"already staged")
        self.git("add", "--", self.file.name, other.name)
        other.write_bytes(b"not staged")
        work = content(b"aaa", b"bbb", b"ccc")
        self.file.write_bytes(work)
        before = self.review()
        self.assertEqual(len(before["review"]["blocks"]), 2)
        more = self.apply(before, 1)
        self.assertEqual(self.indexed(), content(b"aaa", b"111", b"ccc"))
        self.assertEqual(len(more["review"]["blocks"]), 1)
        self.assertIn("+bbb", more["diff"])
        self.assertNotIn("+ccc", more["diff"])
        self.call(self.action(before), before["revision"], fail=True)
        staged = self.review(True)
        self.assertEqual(len(staged["review"]["blocks"]), 2)
        less = self.apply(staged, 1)
        self.assertEqual(self.indexed(), first)
        self.assertEqual(self.git("show", ":other.txt"), b"already staged")
        self.assertEqual(other.read_bytes(), b"not staged")
        self.assertEqual(self.file.read_bytes(), work)
        self.call({"Commit": "Duo"}, less["revision"])
        self.assertEqual(self.git("show", "HEAD:" + self.file.name), first)
        self.assertEqual(self.git("show", "HEAD:other.txt"), b"already staged")
        self.assertEqual(self.file.read_bytes(), work)
        self.git("fsck", "--no-dangling")

    def test_shifted_ranges_and_deletion(self):
        middle = b"".join(f"line {number}\n".encode() for number in range(16))
        start = b"one\ntwo\n"
        end = b"tail\nlast"
        self.seed(middle + end)
        self.file.write_bytes(start + middle)
        review = self.review()
        self.assertEqual(len(review["review"]["blocks"]), 2)
        remaining = self.apply(review, 1)
        self.assertEqual(self.indexed(), middle)
        self.apply(remaining)
        self.assertEqual(self.indexed(), start + middle)
        staged = self.review(True)
        self.assertEqual(len(staged["review"]["blocks"]), 2)
        remaining = self.apply(staged, 1)
        self.assertEqual(self.indexed(), start + middle + end)
        self.apply(remaining)
        self.assertEqual(self.indexed(), middle + end)
        self.assertEqual(self.file.read_bytes(), start + middle)

    def test_exact_bytes_and_mode(self):
        self.file.touch(mode=0o755)
        self.seed(b"")
        for data in [b"new\n", b"other", b"other\n", "🦀\nété\r\n".encode(), b"\n"]:
            self.file.write_bytes(data)
            self.apply(self.review())
            self.assertEqual(self.indexed(), data)
            self.assertTrue(self.git("ls-files", "-s").startswith(b"100755 "))
            self.apply(self.review(True))
            self.assertEqual(self.indexed(), b"")
            self.assertEqual(self.file.read_bytes(), data)

    def test_reject_stale_content_lock_and_wrong_direction(self):
        self.seed(b"old\n")
        self.file.write_bytes(b"one\n")
        before = self.review()
        action = self.action(before)
        lock = self.root / ".git/index.lock"
        lock.write_bytes(b"busy")
        self.call(action, before["revision"], fail=True)
        self.assertEqual(lock.read_bytes(), b"busy")
        lock.unlink()
        stats = self.file.stat()
        self.file.write_bytes(b"two\n")
        os.utime(self.file, ns=(stats.st_atime_ns, stats.st_mtime_ns))
        self.call(action, self.call("Status")["revision"], fail=True)
        self.assertFalse(lock.exists())
        self.assertEqual(self.indexed(), b"old\n")
        new = self.review()
        self.apply(new)
        reverse = self.action(new)
        reverse["Hunk"]["staged"] = True
        self.call(reverse, self.call("Status")["revision"], fail=True)
        self.assertEqual(self.indexed(), b"two\n")
        self.assertFalse(lock.exists())

    def test_no_partial_operation_for_ambiguous_previews(self):
        self.seed(b"before\n")
        for content in [b"\0binary", b"\xff\n", b"n" * 650, b"n\n" * 500]:
            self.file.write_bytes(content)
            preview = self.review()
            self.assertNotIn("review", preview)
            bad = {"Hunk": dict(path=self.file.name, staged=False, token="invalid")}
            self.call(bad, preview["revision"], fail=True)
            self.assertEqual(self.indexed(), b"before\n")


if __name__ == "__main__":
    unittest.main()
