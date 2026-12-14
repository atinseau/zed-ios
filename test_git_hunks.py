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

    def compare(self, base="Head", **fields):
        return self.call({"Compare": {"base":base, **fields}})["comparison"]

    def test_agent_branch_diff_matches_git_merge_base_across_pages(self):
        self.seed(b"base\n")
        self.git("branch", "-M", "main")
        self.git("checkout", "-qb", "duo")
        for i in range(35):
            (self.root / f"{i:02}.py").write_text(f"value = {i}\n")
        self.git("add", ".")
        self.git("commit", "-qm", "duo")
        self.git("branch", "main-tip", "main")
        self.git("checkout", "-q", "main")
        (self.root / "upstream").write_text("absent de la revue")
        self.git("add", ".")
        self.git("commit", "-qm", "upstream")
        self.git("checkout", "-q", "duo")
        (self.root / "34.py").write_text("index = 1\n")
        self.git("add", "34.py")
        (self.root / "00.py").write_text("x" * 812 + "🦀\n")
        (self.root / "agent.key").write_text("UNTRACKED_PRIVATE")
        expected = self.git("diff", "--merge-base", "main", "--").decode()
        status = self.call("Status")
        scope = self.compare("DefaultBranch")["query"]
        result = self.call({"ReviewBranch": dict(scope, page=1)}, status["revision"])
        self.assertEqual(result["branch_patch"], dict(base="main", text=expected))
        self.assertEqual(self.call("Status")["revision"], status["revision"])
        self.git("branch", "-f", "main", "main-tip")
        self.assertIn("périmée", self.call({"ReviewBranch": scope}, status["revision"], fail=True))

    def test_agent_branch_diff_rejects_stale_untracked_only_invalid_and_oversize(self):
        self.seed(b"base\n")
        self.git("branch", "-M", "main")
        self.git("checkout", "-qb", "duo")
        (self.root / "local.env").write_text("SECRET")
        def review_error(base="DefaultBranch"):
            query = self.compare(base)["query"]
            revision = self.call("Status")["revision"]
            return self.call({"ReviewBranch": query}, revision, fail=True)
        self.assertIn("Aucune modification suivie", review_error())
        self.assertIn("branche", review_error("Head"))
        query = self.compare("DefaultBranch")["query"]
        revision = self.call("Status")["revision"]
        self.file.write_bytes(b"edited\n")
        self.assertIn("changé", self.call({"ReviewBranch": query}, revision, fail=True))
        self.file.write_bytes(b"abc\xff\n")
        self.assertIn("UTF-8", review_error())
        self.file.write_bytes(b"x" * 33000)
        self.assertIn("32 Kio", review_error())

    def stash(self, operation, *, dirty=(), fail=False, revision=None):
        if revision is None:
            revision = self.call("Status")["revision"]
        return self.call({"Stash": dict(operation=operation, dirty=list(dirty))}, revision, fail)

    def test_stash_all_interoperates_with_git_and_restores_partial_index(self):
        self.seed(b"base\n")
        self.file.write_bytes(b"staged\n")
        self.git("add", ".")
        self.file.write_bytes(b"working\n")
        extra = self.root / "folder" / "new 🦀.txt"
        extra.parent.mkdir()
        extra.write_bytes(b"extra\r\n")
        saved = self.stash({"Save": dict(kind="All", message="sauvegarde")})
        self.assertEqual(self.file.read_bytes(), b"base\n")
        self.assertFalse(extra.exists())
        key = saved["stashes"]["entries"][0]["key"]
        self.assertEqual(self.git("rev-parse", "stash").decode().strip(), key["id"])
        self.assertEqual(self.git("show", "stash^2:" + self.file.name), b"staged\n")
        self.assertEqual(self.git("show", "stash:" + self.file.name), b"working\n")
        self.assertEqual(self.git("show", "stash^3:folder/" + extra.name), b"extra\r\n")
        for scope, path, text in [("Work", self.file.name, "+working"), ("Index", self.file.name, "+staged"),
                                  ("Unstaged", self.file.name, "-staged"), ("Untracked", "folder/" + extra.name, "+extra")]:
            page = self.call({"Stashes": dict(selected=key, scope=scope, file=path)})["stashes"]
            self.assertIn(text, page["patch"])
        self.call({"Stashes": dict(selected=key, scope="Index", file="../outside")}, fail=True)
        self.git("stash", "apply", "--index", "-q")
        self.assertEqual(self.file.read_bytes(), b"working\n")
        self.assertEqual(extra.read_bytes(), b"extra\r\n")
        self.git("stash", "push", "-u", "-qm", "depuis Git")
        key = self.call({"Stashes": dict(filter="depuis")})["stashes"]["entries"][0]["key"]
        restored = self.stash({"Apply": dict(key=key, pop=True, restore_index=True)})
        self.assertEqual(self.git("show", ":" + self.file.name), b"staged\n")
        self.assertEqual(self.file.read_bytes(), b"working\n")
        self.assertEqual(extra.read_bytes(), b"extra\r\n")
        self.assertEqual(len(restored["stashes"]["entries"]), 1)
        self.assertIn(b"sauvegarde", self.git("stash", "list"))

    def test_stash_tracked_preserves_created_files_and_ignored_files(self):
        self.seed(b"base\n")
        self.file.unlink()
        (self.root / ".git/info/exclude").write_text("*.log\n")
        (self.root / "secret.log").write_bytes(b"ignored")
        (self.root / "new.txt").write_bytes(b"index")
        self.git("add", "new.txt")
        (self.root / "new.txt").write_bytes(b"work")
        (self.root / "loose.txt").write_bytes(b"untracked")
        saved = self.stash({"Save": dict(kind="Tracked", message="")})
        self.assertEqual(self.file.read_bytes(), b"base\n")
        self.assertEqual(self.git("show", ":new.txt"), b"index")
        self.assertEqual((self.root / "new.txt").read_bytes(), b"work")
        self.assertEqual((self.root / "loose.txt").read_bytes(), b"untracked")
        self.assertNotIn(b"new.txt", self.git("ls-tree", "-r", "--name-only", "stash^2"))
        self.stash({"Save": dict(kind="Tracked", message="")}, fail=True)
        key = saved["stashes"]["entries"][0]["key"]
        self.stash({"Apply": dict(key=key, pop=False, restore_index=False)})
        self.assertFalse(self.file.exists())
        self.assertEqual((self.root / "secret.log").read_bytes(), b"ignored")
        self.assertEqual(self.git("show", ":new.txt"), b"index")

    def test_stash_staged_separates_hunks_in_one_file(self):
        gap = b"middle\n" * 20
        self.seed(b"one\n" + gap + b"two\n")
        self.file.write_bytes(b"ONE\n" + gap + b"two\n")
        self.git("add", ".")
        self.file.write_bytes(b"ONE\n" + gap + b"TWO\n")
        saved = self.stash({"Save": dict(kind="Staged", message="first")})
        self.assertEqual(self.file.read_bytes(), b"one\n" + gap + b"TWO\n")
        self.assertEqual(self.git("show", ":" + self.file.name), b"one\n" + gap + b"two\n")
        self.assertEqual(self.git("show", "stash:" + self.file.name), b"ONE\n" + gap + b"two\n")
        key = saved["stashes"]["entries"][0]["key"]
        self.stash({"Apply": dict(key=key, pop=True, restore_index=True)})
        self.assertEqual(self.file.read_bytes(), b"ONE\n" + gap + b"TWO\n")
        self.assertEqual(self.git("show", ":" + self.file.name), b"ONE\n" + gap + b"two\n")
        self.assertEqual(self.git("stash", "list"), b"")

    def test_stash_rejects_stale_draft_lock_and_overlapping_hunks(self):
        self.seed(b"base\n")
        self.file.write_bytes(b"staged\n")
        self.git("add", ".")
        stale = self.call("Status")["revision"]
        self.file.write_bytes(b"working\n")
        save = {"Save": dict(kind="All", message="refus")}
        before = (self.root / ".git/index").read_bytes()
        self.stash(save, dirty=[self.file.name], fail=True)
        self.stash(save, revision=stale, fail=True)
        self.stash({"Save": dict(kind="Staged", message="")}, fail=True)
        lock = self.root / ".git/index.lock"
        lock.write_text("external")
        self.stash(save, fail=True)
        self.assertEqual(lock.read_text(), "external")
        self.assertEqual((self.root / ".git/index").read_bytes(), before)
        self.assertEqual(self.git("stash", "list"), b"")
        self.assertEqual(self.file.read_bytes(), b"working\n")

    def test_stash_pinned_drop_and_non_head_pop(self):
        self.seed(b"base\n")
        for i in range(3):
            self.file.write_text(f"edition {i}\n")
            self.git("stash", "push", "-qm", f"essai {i}")
        entries = self.call({"Stashes": {}})["stashes"]["entries"]
        old = entries[1]["key"]
        self.stash({"Drop": entries[0]["key"]})
        before = self.git("stash", "list")
        self.stash({"Drop": old}, fail=True)
        self.stash({"Apply": dict(key=old, pop=True, restore_index=False)}, fail=True)
        self.assertEqual(self.git("stash", "list"), before)
        recent = self.call({"Stashes": {}})["stashes"]["entries"]
        self.stash({"Apply": dict(key=recent[1]["key"], pop=True, restore_index=False)})
        self.assertEqual(self.file.read_text(), "edition 0\n")
        self.assertIn(b"essai 1", self.git("stash", "list"))
        self.stash({"Drop": recent[0]["key"]})
        self.assertEqual(self.git("stash", "list"), b"")

    def test_stash_index_only_pop_requires_restoring_the_index(self):
        self.seed(b"base\n")
        self.file.write_bytes(b"index only\n")
        self.git("add", ".")
        self.file.write_bytes(b"base\n")
        save = self.stash({"Save": dict(kind="All", message="index only")})
        key = save["stashes"]["entries"][0]["key"]
        self.stash({"Apply": dict(key=key, pop=True, restore_index=False)}, fail=True)
        self.assertIn(b"index only", self.git("stash", "list"))
        self.stash({"Apply": dict(key=key, pop=True, restore_index=True)})
        self.assertEqual(self.git("show", ":" + self.file.name), b"index only\n")
        self.assertEqual(self.file.read_bytes(), b"base\n")
        self.assertEqual(self.git("stash", "list"), b"")

    def test_stash_pop_preserves_unique_index_even_with_other_changes(self):
        self.seed(b"base\n")
        other = self.root / "other"
        other.write_bytes(b"one\n")
        self.git("add", ".")
        self.git("commit", "-qm", "two files")
        self.file.write_bytes(b"index only\n")
        self.git("add", self.file.name)
        self.file.write_bytes(b"base\n")
        other.write_bytes(b"two\n")
        saved = self.stash({"Save": dict(kind="All", message="mixed")})
        key = saved["stashes"]["entries"][0]["key"]
        self.stash({"Apply": dict(key=key, pop=True, restore_index=False)}, fail=True)
        self.assertEqual(other.read_bytes(), b"one\n")
        self.assertEqual(self.git("show", "stash^2:" + self.file.name), b"index only\n")
        self.stash({"Apply": dict(key=key, pop=True, restore_index=True)})
        self.assertEqual(self.git("show", ":" + self.file.name), b"index only\n")
        self.assertEqual(other.read_bytes(), b"two\n")
        self.assertEqual(self.git("stash", "list"), b"")

    def test_stash_pop_never_discards_conflicts_or_clobbers_untracked(self):
        self.seed(b"base\n")
        self.file.write_bytes(b"stash\n")
        extra = self.root / "extra"
        extra.write_bytes(b"secret")
        self.git("stash", "push", "-u", "-qm", "safe")
        key = self.call({"Stashes": {}})["stashes"]["entries"][0]["key"]
        pop = {"Apply": dict(key=key, pop=True, restore_index=False)}
        self.stash(pop, dirty=[self.file.name], fail=True)
        self.file.write_bytes(b"independent\n")
        self.stash(pop, fail=True)
        self.assertEqual(self.file.read_bytes(), b"independent\n")
        self.assertFalse(extra.exists())
        self.file.write_bytes(b"base\n")
        extra.write_bytes(b"other")
        self.stash(pop, fail=True)
        self.assertEqual(extra.read_bytes(), b"other")
        extra.unlink()
        extra.symlink_to(self.file)
        self.stash(pop, fail=True)
        self.assertTrue(extra.is_symlink())
        self.assertEqual(self.file.read_bytes(), b"base\n")
        self.assertEqual(self.git("rev-parse", "stash").decode().strip(), key["id"])

    def test_modified_files_distinguish_type_change(self):
        self.seed(b"base\n")
        target = self.root / "other.txt"
        target.write_text("unchanged")
        self.file.unlink()
        self.file.symlink_to(target.name)
        for staged in [False, True]:
            if staged:
                self.git("add", "--", self.file.name)
            changes = [c for c in self.call("Status")["files"] if c["path"] == self.file.name]
            self.assertEqual([(c["staged"],c["kind"]) for c in changes], [(staged,"T")])
        self.assertEqual(target.read_text(), "unchanged")

    def test_comparison_merge_base_vs_head(self):
        self.seed(b"base\n")
        self.git("branch", "-M", "main")
        self.git("branch", "feature")
        (self.root / "upstream").write_text("only on main")
        self.git("add", "upstream")
        self.git("commit", "-qm", "upstream")
        self.git("checkout", "-q", "feature")
        self.file.write_bytes(b"feature\n")
        self.git("commit", "-qam", "branch")
        self.assertEqual(self.compare()["total"], 0)
        page = self.compare("DefaultBranch")
        self.assertEqual(page["label"], "main")
        self.assertEqual(page["ancestor"], self.git("merge-base", "main", "HEAD").decode().strip())
        self.assertEqual([x["path"] for x in page["files"]], [self.file.name])
        self.assertIn("+feature", self.call({"Compare": dict(page["query"],file=self.file.name)})["comparison"]["patch"])
        self.file.write_bytes(b"index\n")
        self.git("add", "--", self.file.name)
        self.file.write_bytes(b"saved\n")
        (self.root / "duo x 🦀.txt").write_text("other file")
        self.assertIn("périmée",self.call({"Compare":dict(page["query"],file=self.file.name)},fail=True))
        before = (self.root / ".git/index").read_bytes()
        for base, old in [("Head","feature"),("DefaultBranch","base")]:
            page = self.compare(base)
            self.assertEqual(page["total"], 2)
            result = self.call({"Compare": dict(page["query"],file=self.file.name)})["comparison"]
            self.assertIn("-"+old+"\n+saved",result["patch"])
            self.assertNotIn("other file",result["patch"])
            self.assertNotIn("+index",result["patch"])
        for base, total, expected in [("Staged",1,"-feature\n+index"),("Unstaged",2,"-index\n+saved")]:
            page = self.compare(base)
            self.assertEqual(page["total"], total)
            result = self.call({"Compare":dict(page["query"],file=self.file.name)})["comparison"]
            self.assertIn(expected, result["patch"])
        self.assertEqual(before,(self.root / ".git/index").read_bytes())
        self.assertEqual(self.git("branch","--show-current"),b"feature\n")

    def test_comparison_default_and_stale_remote(self):
        self.seed(b"base\n")
        self.git("branch","-M","main")
        first = self.git("rev-parse","HEAD").decode().strip()
        self.git("branch","team",first)
        self.git("config","init.defaultBranch","team")
        self.assertEqual(self.compare("DefaultBranch")["label"],"team")
        for remote in ["origin","upstream"]:
            ref = f"refs/remotes/{remote}/trunk"
            self.git("update-ref",ref,first)
            self.git("symbolic-ref",f"refs/remotes/{remote}/HEAD",ref)
            self.assertEqual(self.compare("DefaultBranch")["label"],remote+"/trunk")
        branch = {"Branch":{"name":"origin/trunk","remote":True,"tip":first}}
        self.assertEqual(self.compare(branch)["total"],0)
        self.file.write_text("changed")
        self.git("commit","-qam","moved")
        self.git("update-ref","refs/remotes/origin/trunk","HEAD")
        self.assertIn("changé",self.call({"Compare":{"base":branch}},fail=True))
        for bad in ["../main","origin/trunk~1","origin/trunk^{tree}","origin/trunk:abc"]:
            self.call({"Compare":{"base":{"Branch":dict(branch["Branch"],name=bad)}}},fail=True)

    def test_comparison_pages_and_unborn(self):
        self.file.write_text("untracked\n")
        first = self.compare()
        self.assertEqual(first["total"], 1)
        self.assertIsNone(first["ancestor"])
        self.seed(b"initial\n")
        self.file.unlink()
        for i in range(40):
            (self.root / f"{i:02}.txt").write_text(f"new {i}\n")
        first = self.compare()
        self.assertEqual(first["total"],41)
        self.assertEqual(len(first["files"]),32)
        self.call({"Compare":dict(first["query"],file=self.file.name)},fail=True)
        for path in ["../outside", ".git/config", "/etc/passwd"]:
            self.call({"Compare":dict(first["query"],file=path)},fail=True)
        second = self.call({"Compare":dict(first["query"],page=1,file=self.file.name)})["comparison"]
        self.assertEqual(len(second["files"]),9)
        self.assertIn("-initial",second["patch"])
        added = self.call({"Compare":dict(first["query"],file="00.txt")})["comparison"]
        self.assertIn("+new 0",added["patch"])

    def test_comparison_index_reverted_in_worktree(self):
        self.seed(b"base\n")
        self.file.write_bytes(b"index\n")
        self.git("add","--",self.file.name)
        self.file.write_bytes(b"base\n")
        self.assertEqual(self.git("diff","HEAD"),b"")
        self.assertEqual(self.compare()["total"],0)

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

    def test_batch_unborn_ignored_and_executable(self):
        (self.root / ".gitignore").write_text("*.tmp\n")
        (self.root / "ignored.tmp").write_text("private\n")
        self.file.write_bytes("été 🦀\r\n".encode())
        self.file.chmod(0o755)
        (self.root / "nested").mkdir()
        (self.root / "nested" / "data.bin").write_bytes(b"\x00\x01\xff")
        before = self.call("Status")
        staged = self.call("StageAll", before["revision"])
        self.assertEqual(len(staged["files"]), 3)
        self.assertTrue(all(f["staged"] for f in staged["files"]))
        self.assertEqual(self.indexed(), self.file.read_bytes())
        self.assertTrue(self.git("ls-files", "-s", "--", self.file.name).startswith(b"100755"))
        self.assertEqual(self.git("show", ":nested/data.bin"), b"\x00\x01\xff")
        tree = self.git("write-tree")
        self.call("UnstageAll", staged["revision"])
        self.assertEqual(self.git("ls-files"), b"")
        self.git("add", "--all")
        self.assertEqual(self.git("write-tree"), tree)

    def test_batch_partial_deletion_and_reset_against_git(self):
        gone = self.root / "gone"
        gone.write_text("remove\n")
        self.git("add", "gone")
        self.seed(b"base\n")
        base = self.git("rev-parse", "HEAD^{tree}")
        self.file.write_text("intermediate\n")
        self.git("add", "--", self.file.name)
        self.file.write_text("last\n")
        gone.unlink()
        (self.root / "new").write_bytes(b"added\n")
        initial = self.call("Status")
        self.assertEqual(len(initial["files"]), 4)
        staged = self.call("StageAll", initial["revision"])
        self.assertEqual(len(staged["files"]), 3)
        self.assertTrue(all(f["staged"] for f in staged["files"]))
        expected = self.git("write-tree")
        self.assertEqual(self.indexed(), b"last\n")
        self.call("UnstageAll", staged["revision"])
        self.assertEqual(self.git("write-tree"), base)
        self.assertFalse(gone.exists())
        self.assertEqual(self.file.read_bytes(), b"last\n")
        self.git("add", "--all")
        self.assertEqual(self.git("write-tree"), expected)

    def test_batch_rollback_and_stale_index(self):
        self.seed(b"original\n")
        self.file.write_bytes(b"partial\n")
        self.git("add", "--", self.file.name)
        self.file.write_bytes(b"worktree\n")
        index = self.root / ".git" / "index"
        lock = index.with_suffix(".lock")
        before = self.call("Status")
        saved = index.read_bytes()
        (self.root / "z-large").write_bytes(b"x" * (2 * 1024 * 1024 + 1))
        self.call("StageAll", before["revision"], True)
        status = self.call("Status")
        self.assertIn("z-large", self.call("StageAll", status["revision"], True))
        self.assertEqual(index.read_bytes(), saved)
        self.assertFalse(lock.exists())
        lock.write_bytes(b"owned by git")
        self.call("UnstageAll", status["revision"], True)
        self.assertEqual(lock.read_bytes(), b"owned by git")
        self.assertEqual(index.read_bytes(), saved)
        lock.unlink()
        self.assertEqual(self.indexed(), b"partial\n")
        self.assertEqual(self.file.read_bytes(), b"worktree\n")

    def test_batch_file_directory_swap(self):
        self.seed(b"before\n")
        self.file.unlink()
        self.file.mkdir()
        (self.file / "src").write_bytes(b"later\n")
        before = self.call("Status")
        staged = self.call("StageAll", before["revision"])
        self.assertEqual(self.git("show", ":" + self.file.name + "/src"), b"later\n")
        self.call("UnstageAll", staged["revision"])
        self.assertEqual(self.indexed(), b"before\n")
        self.assertEqual((self.file / "src").read_bytes(), b"later\n")

    def divergent(self):
        self.seed(b"base\r\n")
        self.git("branch", "-M", "main")
        self.git("checkout", "-qb", "duo/test")
        self.file.write_bytes("révision 🚀\n".encode())
        self.added = self.root / "other.txt"
        self.added.write_text("extra\n")
        self.git("add", ".")
        self.git("commit", "-qm", "Duo")
        self.git("checkout", "-q", "main")
        return self.call({"Branches": dict(page=0, scope="All", filter="")})

    def switch(self, state, name="duo/test", fail=False, dirty=()):
        tip = next(b["tip"] for b in state["picker"]["entries"] if b["name"] == name)
        return self.call({"Switch": dict(name=name, tip=tip, dirty=dirty)}, state["revision"], fail)

    def test_branch_switch_and_rename(self):
        page = self.divergent()
        self.assertEqual(self.git("branch", "--show-current"), b"main\n")
        self.assertEqual([x["name"] for x in page["picker"]["entries"]], ["main", "duo/test"])
        active = self.switch(page)
        self.assertEqual(active["branch"], "duo/test")
        self.assertEqual(self.git("status", "--porcelain"), b"")
        self.assertEqual(self.file.read_bytes(), self.git("show", "HEAD:"+self.file.name))
        self.assertEqual(set(active["switched_paths"]), {self.file.name, self.added.name})
        change = dict(name="duo/test", tip=self.git("rev-parse","HEAD").decode().strip(), new_name="main")
        self.call({"RenameBranch":change},active["revision"],True)
        change["new_name"] = "travail/été"
        renamed = self.call({"RenameBranch":change},active["revision"])
        self.assertEqual(renamed["branch"],change["new_name"])
        self.assertEqual(self.git("branch","--show-current").decode().strip(),change["new_name"])
        state = self.call({"Branches":dict(page=0,scope="Local",filter="MAIN")})
        self.switch(state,"main")
        self.assertFalse(self.added.exists())
        self.assertEqual(self.file.read_bytes(), b"base\r\n")
        self.assertEqual(self.git("status","--porcelain"), b"")

    def test_branch_refuses_changed_branch_or_overwrites(self):
        state = self.divergent()
        self.switch(state,fail=True,dirty=[self.file.name])
        for lock in ["HEAD.lock", "index.lock", "refs/heads/duo/test.lock"]:
            path = self.root / ".git" / lock
            path.write_bytes(b"lock")
            self.switch(state,fail=True)
            self.assertEqual(path.read_bytes(),b"lock")
            path.unlink()
        (self.root/".git/info/exclude").write_text("other.txt\n")
        self.added.write_text("untracked\n")
        self.switch(state,fail=True)
        self.assertEqual(self.added.read_text(),"untracked\n")
        self.added.unlink()
        self.git("branch","-f","duo/test","main")
        self.switch(state,fail=True)
        self.assertEqual(self.git("branch","--show-current"),b"main\n")
        self.assertEqual(self.file.read_bytes(),b"base\r\n")

    def test_branch_staged_and_unstaged(self):
        self.divergent()
        self.file.write_text("staged")
        self.git("add",".")
        self.file.write_text("changed")
        state = self.call({"Branches":dict(page=0,scope="All",filter="")})
        self.switch(state,fail=True)
        self.assertEqual(self.indexed(),b"staged")
        self.assertEqual(self.file.read_text(),"changed")
        self.assertEqual(self.git("branch","--show-current"),b"main\n")

    def test_branch_tracks_existing_remote_without_network(self):
        page = self.divergent()
        self.git("remote", "add", "origin", "/nonexistent/duo-remote")
        self.git("update-ref", "refs/remotes/origin/duo/feature", "duo/test")
        target = self.git("rev-parse","duo/test").decode().strip()
        create = dict(remote="origin/duo/feature",name="main",tip=target)
        self.call({"TrackBranch":create},page["revision"],True)
        create["name"] = "work"
        self.call({"TrackBranch":dict(create,tip="a"*40)},page["revision"],True)
        reply = self.call({"TrackBranch":create},page["revision"])
        self.assertEqual(reply["branch"],"main")
        self.assertEqual(reply["picker"]["entries"][0]["upstream"],create["remote"])
        self.assertEqual(self.git("rev-parse","--abbrev-ref","work@{upstream}"),b"origin/duo/feature\n")
        self.assertEqual(self.file.read_bytes(),b"base\r\n")
        self.switch(reply,"work")
        self.assertEqual(self.git("rev-parse","HEAD").decode().strip(),target)
        self.assertEqual(self.file.read_bytes(),self.git("show","HEAD:"+self.file.name))

    def test_branch_scope_and_paging(self):
        self.divergent()
        for i in range(35):
            self.git("update-ref","refs/remotes/origin/Example-%02d"%i,"HEAD")
        def page(i):
            return self.call({"Branches":dict(page=i,scope="Remote",filter="origin EXAM")})["picker"]
        a,b = page(0),page(1)
        self.assertTrue(a["more"])
        self.assertFalse(b["more"])
        self.assertEqual(len(set(x["name"] for x in a["entries"]+b["entries"])),35)
        self.assertTrue(all(x["remote"] for x in a["entries"]+b["entries"]))

    def test_blame_matches_porcelain_without_worktree_text(self):
        self.seed("alpha\r\nlait\r\nligne à conserver\r\nfin".encode())
        self.file.write_bytes("alpha\r\ncafé 🦀\r\nligne à conserver\r\nfin".encode())
        self.git("add", "--", self.file.name)
        self.git("commit", "-qm", "Deuxième")
        self.file.write_bytes(b"index seulement\n")
        self.git("add", "--", self.file.name)
        self.file.write_bytes(b"working contents\n")
        status = self.call("Status")["revision"]
        before = (self.root / ".git/index").read_bytes()
        cmd = {"Blame": self.file.name}
        data = self.call(cmd)["attribution"]
        lines = self.git("--literal-pathspecs", "blame", "--line-porcelain", "HEAD", "--", self.file.name).splitlines()
        expected = [l.split()[0].decode() for l in lines if l and len(l.split()[0]) == 40 and l[40:41] == b" "]
        actual = []
        for span in data["spans"]:
            actual += [data["commits"][span["commit"]]["sha"]] * (span["end"] - span["start"])
        self.assertEqual(len(expected), 4)
        self.assertEqual(expected, actual)
        self.assertEqual(data["head"], self.git("rev-parse", "HEAD").decode().strip())
        self.assertNotIn("ligne à conserver", json.dumps(data, ensure_ascii=False))
        self.assertNotIn("working contents", json.dumps(data))
        page = self.call({"BlameCommit": actual[1]})["log"]
        self.assertEqual(page["detail"]["message"].strip(), "Deuxième")
        self.assertEqual(self.call("Status")["revision"], status)
        self.assertEqual((self.root / ".git/index").read_bytes(), before)
        self.assertEqual(self.file.read_bytes(), b"working contents\n")

    def test_blame_only_tracked_blobs_and_reachable_commits(self):
        self.seed(b"file\n")
        alias = self.root / "alias"
        alias.symlink_to("missing")
        self.git("add", "--", "alias")
        self.git("commit", "-qm", "link")
        alias.unlink()
        for path in ["alias", ".git/config", "../outside", "missing", "a\x00b"]:
            self.call({"Blame": path}, fail=True)
        hidden = self.git("commit-tree", "HEAD^{tree}", "-m", "unreachable").decode().strip()
        for oid in [hidden, "HEAD", "0" * 40, "HEAD:README"]:
            self.call({"BlameCommit": oid}, fail=True)

    def test_file_history_matches_git(self):
        self.seed(b"before\r\n")
        (self.root / "other").write_text("non pertinent")
        self.git("add", "other")
        self.git("commit", "-qm", "autre fichier")
        self.file.write_bytes("après 🦀\r\n".encode())
        self.git("add", "--", self.file.name)
        self.git("commit", "-qm", "Modification\n\nCorps du message")
        self.file.write_bytes(b"index\n")
        self.git("add", "--", self.file.name)
        self.file.write_bytes(b"worktree\n")
        key = self.call("Status")["revision"]
        before = (self.root / ".git/index").read_bytes()
        path = self.file.name
        expected = self.git("--literal-pathspecs", "log", "--format=%H", "--", path).decode().splitlines()
        page = self.call({"History": {"path": path}}, key)["log"]
        self.assertEqual(len(expected), 2)
        self.assertEqual([e["id"] for e in page["entries"]], expected)
        self.assertEqual(page["entries"][0]["author"], "Duo QA")
        for term in ("qa CORPS", expected[0][:10], "modification"):
            hits = self.call({"History": dict(path=path, filter=term)}, key)["log"]["entries"]
            self.assertEqual([e["id"] for e in hits], expected[:1])
            self.assertIsNone(hits[0]["graph"])
        self.assertFalse(self.call({"History": dict(path=path, filter="autre")}, key)["log"]["entries"])
        self.call({"History": dict(filter="a" * 257)}, key, fail=True)
        cmd = {"History": dict(path=path, selected=expected[0], file=path)}
        detail = self.call(cmd, key)["log"]["detail"]
        self.assertEqual(detail["message"].strip(), "Modification\n\nCorps du message")
        diff = self.git("--literal-pathspecs", "show", "--format=", expected[0], "--", path).decode()
        self.assertEqual(detail["patch"].split("@@", 1)[1], diff.split("@@", 1)[1])
        self.assertEqual((self.root / ".git/index").read_bytes(), before)
        self.assertEqual(self.file.read_bytes(), b"worktree\n")
        self.file.write_bytes(b"concurrent update\n")
        self.call(cmd, key, fail=True)

    def test_history_file_pages_and_object_scope(self):
        for i in range(52):
            (self.root / f"{i:02}.txt").write_text(f"ligne {i}\n")
        self.git("add", ".")
        self.git("commit", "-qm", "lot")
        oid = self.git("rev-parse", "HEAD").decode().strip()
        key = self.call("Status")["revision"]
        cmd = dict(selected=oid, part=1, file="51.txt")
        detail = self.call({"History": cmd}, key)["log"]["detail"]
        self.assertEqual(detail["total"], 52)
        self.assertFalse(detail["more"])
        self.assertEqual(len(detail["files"]), 4)
        self.assertIn("+ligne 51", detail["patch"])
        for bad in (dict(file="00.txt"), dict(file="../51.txt"), dict(selected=oid[:8]),
                    dict(selected="HEAD"), dict(part=2), dict(parent=1)):
            self.call({"History": {**cmd, **bad}}, key, fail=True)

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

    def merge_fixture(self):
        names = [self.file.name, "copie.txt"]
        self.git("branch", "-m", "main")
        for branch, content in (("base", "base"), ("incoming", "entrant"), ("main", "actuel")):
            if branch == "incoming":
                self.git("checkout", "-qb", "incoming")
            if branch == "main":
                self.git("checkout", "-q", "main")
            for name in names:
                (self.root / name).write_text(content + "\n")
            self.git("add", "--all")
            self.git("commit", "-qm", content)
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("merge", "--no-edit", "incoming")
        partial = self.root / "partial"
        partial.write_bytes(b"index\n")
        self.git("add", "partial")
        partial.write_bytes(b"index\nworktree\n")
        return names

    def resolution(self, path):
        import hashlib
        return {"Resolve": dict(path=path.name, digest=hashlib.sha256(path.read_bytes()).hexdigest())}

    def test_merge_two_parents_and_partial_index(self):
        first, second = self.merge_fixture()
        parents = self.git("rev-parse", "HEAD", "MERGE_HEAD").splitlines()
        status = self.call("Status")
        self.assertEqual(status["merge_head"].encode(), parents[1])
        self.assertEqual({f["path"] for f in status["files"] if f["kind"] == "!"}, {first, second})
        self.call({"FinishMerge": "too early"}, status["revision"], True)
        for name in [first, second]:
            path = self.root / name
            path.write_bytes("fusion 🦀\r\n".encode())
            after = self.call(self.resolution(path), self.call("Status")["revision"])
            self.assertEqual(self.git("show", ":" + name), path.read_bytes())
            self.assertEqual(self.git("show", ":partial"), b"index\n")
            self.assertEqual((self.root / "partial").read_bytes(), b"index\nworktree\n")
            if name == first:
                self.assertIn(second.encode(), self.git("-c", "core.quotePath=false", "ls-files", "-u"))
                self.call({"FinishMerge": "too early"}, after["revision"], True)
        self.assertEqual(self.git("ls-files", "-u"), b"")
        self.call({"Commit": "ordinary"}, after["revision"], True)
        done = self.call({"FinishMerge": "Fusion sur Duo"}, after["revision"])
        self.assertNotIn("merge_head", done)
        self.assertEqual(self.git("show", "-s", "--format=%P", "HEAD").split(), parents)
        self.assertEqual(self.git("show", "HEAD:partial"), b"index\n")
        self.assertEqual(self.git("diff", "--name-only"), b"partial\n")
        for name in ("MERGE_HEAD", "AUTO_MERGE", "MERGE_MODE", "MERGE_MSG"):
            self.assertFalse((self.root / ".git" / name).exists(), name)

    def test_merge_rejects_stale_markers_and_lock(self):
        self.merge_fixture()
        status = self.call("Status")
        index = self.root / ".git/index"
        original, head = index.read_bytes(), self.git("rev-parse", "HEAD")
        cmd = self.resolution(self.file)
        self.call(cmd, status["revision"], True)
        for data in [b"=======\r\n", b"before\r<<<<<<< HEAD\r", b">>>>>>> feature\n", b"||||||| base\n", b"abc\0bin"]:
            self.file.write_bytes(data)
            self.call(self.resolution(self.file), self.call("Status")["revision"], True)
        self.file.write_text("manual resolution\n")
        current = self.call("Status")["revision"]
        self.call(self.resolution(self.file), status["revision"], True)
        self.call(cmd, current, True)
        self.call({"Resolve": dict(path="../partial", digest="")}, current, True)
        lock = self.root / ".git/index.lock"
        lock.write_bytes(b"other writer")
        self.call(self.resolution(self.file), current, True)
        self.assertEqual(lock.read_bytes(), b"other writer")
        self.assertEqual(self.git("rev-parse", "HEAD"), head)
        self.assertEqual(index.read_bytes(), original)

    def test_merge_rejects_changed_parent(self):
        self.merge_fixture()
        self.file.write_text("manual resolution\n")
        current = self.call("Status")["revision"]
        (self.root / ".git/MERGE_HEAD").write_bytes(self.git("rev-parse", "HEAD"))
        self.call(self.resolution(self.file), current, True)
        self.assertTrue(self.git("ls-files", "-u"))

if __name__ == "__main__":
    unittest.main()
