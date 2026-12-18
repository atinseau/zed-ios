"""Sync both forks from the commits pinned by zed-ios."""

import argparse
import os
import plistlib
import re
import shlex
import subprocess
import sys
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GPUI = "https://github.com/zed-industries/gpui"
FORKS = ("gpui", "zed")


def run(directory, *args, check=False, **kwargs):
    return subprocess.run(args, check=check, cwd=directory, text=True, **kwargs)


def git(repo, *args):
    return run(repo, "git", *args, check=True, stdout=subprocess.PIPE).stdout.strip()


def fork(root, name):
    """Use the checkout's own layout, including candidates created before a move."""
    path = Path(
        git(root, "config", "--file", ".gitmodules", "--get", f"submodule.{name}.path")
    )
    if path.is_absolute() or ".." in path.parts or path.name != name:
        raise ValueError(f"Unexpected submodule path for {name}: {path}")
    return root / path


def pinned_commit(root, repo):
    return git(root, "rev-parse", f"HEAD:{repo.relative_to(root).as_posix()}")


def manifest(repo, rev, filename="Cargo.toml"):
    return tomllib.loads(git(repo, "show", f"{rev}:{filename}"))


def gpui_revision(zed, rev):
    dependencies = manifest(zed, rev)["workspace"]["dependencies"]
    pins = {
        dep.get("rev")
        for dep in dependencies.values()
        if isinstance(dep, dict) and dep.get("git") == GPUI
    }
    if len(pins) != 1 or not re.fullmatch("[0-9a-f]{40}", next(iter(pins)) or ""):
        raise ValueError(f"{rev} must pin exactly one full GPUI revision")
    return pins.pop()


def version(zed, rev):
    return manifest(zed, rev, "crates/zed/Cargo.toml")["package"]["version"]


def fetch(repo):
    if "upstream" not in git(repo, "remote").splitlines():
        git(
            repo,
            "remote",
            "add",
            "upstream",
            f"https://github.com/zed-industries/{repo.name}.git",
        )
        git(repo, "remote", "set-url", "--push", "upstream", "DISABLE")
    git(
        repo,
        "fetch",
        "--no-tags",
        "--no-recurse-submodules",
        "upstream",
        "refs/heads/main:refs/remotes/upstream/main",
    )


def ancestor(repo, before, after):
    result = run(repo, "git", "merge-base", "--is-ancestor", before, after)
    if result.returncode:
        raise ValueError(f"{repo.name} · {before} is not an ancestor of {after}")


def plan(root, revision, offline):
    base = {name: pinned_commit(root, fork(root, name)) for name in FORKS}
    for name in FORKS:
        repo = fork(root, name)
        if not (repo / ".git").exists():
            raise ValueError("Initialize submodules with git submodule update --init")
        if not offline:
            fetch(repo)
    zed = fork(root, "zed")
    target = git(
        zed, "rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}"
    )
    ancestor(zed, target, "upstream/main")
    previous = git(zed, "merge-base", base["zed"], "upstream/main")
    ancestor(zed, previous, target)
    pin = gpui_revision(zed, target)
    if not offline and run(fork(root, "gpui"), "git", "cat-file", "-e", pin).returncode:
        git(fork(root, "gpui"), "fetch", "--no-tags", "upstream", pin)
    ancestor(fork(root, "gpui"), gpui_revision(zed, base["zed"]), pin)
    targets = {"zed": target, "gpui": pin}
    print(f"Zed {version(zed, base['zed'])} → {version(zed, target)}")
    for name in FORKS:
        repo = fork(root, name)
        git(repo, "merge-base", base[name], targets[name])
        count = git(repo, "rev-list", "--count", f"{base[name]}..{targets[name]}")
        print(
            f"{name} · {base[name][:10]} + {targets[name][:10]} · {count} upstream commit{'s' if count != 1 else ''}"
        )
    candidates = git(
        root, "branch", "--format=%(refname:short)", "--list", "codex/sync-*"
    )
    for branch in candidates.splitlines():
        print(f"Local sync branch · {branch}")
    return base, targets


def conflicts(repo, base, target):
    result = run(
        repo,
        "git",
        "merge-tree",
        "--write-tree",
        "--name-only",
        base,
        target,
        stdout=subprocess.PIPE,
    )
    if result.returncode not in (0, 1):
        result.check_returncode()
    return result.stdout.split("\n\n", 1)[0].splitlines()[1:]


def prepare(root, base, targets):
    suffix = targets["zed"][:12]
    branch = f"codex/sync-{suffix}"
    candidate = root / "artifacts" / "sync" / suffix
    if all(
        git(fork(root, name), "rev-list", "--count", f"{base[name]}..{targets[name]}")
        == "0"
        for name in FORKS
    ):
        print("Both revisions are already integrated.")
        return
    if candidate.exists() or any(
        git(repo, "branch", "--list", branch)
        for repo in [root, *(fork(root, name) for name in FORKS)]
    ):
        raise ValueError(f"Sync already prepared · {branch} · {candidate}")
    for name in FORKS:
        repo = fork(root, name)
        if git(repo, "rev-parse", "HEAD") != base[name] or git(
            repo, "status", "--porcelain"
        ):
            print(
                f"{name} · using the pinned commit {base[name][:12]} and leaving local changes untouched."
            )
        git(repo, "config", "--local", "rerere.enabled", "true")
        git(repo, "config", "--local", "rerere.autoupdate", "false")
    git(root, "worktree", "add", "-b", branch, str(candidate), "HEAD")
    print(f"Candidate · {candidate}", flush=True)
    for name in FORKS:
        repo = fork(candidate, name)
        git(fork(root, name), "worktree", "add", "-b", branch, str(repo), base[name])
        result = run(repo, "git", "merge", "--no-ff", "--no-commit", targets[name])
        if result.returncode and not git(repo, "ls-files", "-u"):
            result.check_returncode()
    update_config(candidate, targets)
    print("Review and finish each merge in its worktree before running validate.")


def gpui_packages(zed, rev):
    pin = gpui_revision(zed, rev)
    packages = manifest(zed, rev, "Cargo.lock")["package"]
    names = {
        p["name"] for p in packages if p.get("source") == f"git+{GPUI}?rev={pin}#{pin}"
    }
    if "gpui" not in names or "gpui_platform_ios" not in names:
        raise ValueError(f"{rev} · Cargo.lock is missing GPUI Git sources")
    return names


def patches(candidate, revision, names):
    gpui = fork(candidate, "gpui")
    paths = {}
    files = git(gpui, "ls-tree", "-r", "--name-only", revision, "crates").splitlines()
    for filename in files:
        if filename.endswith("/Cargo.toml"):
            name = manifest(gpui, revision, filename).get("package", {}).get("name")
            if name in names:
                if name in paths:
                    raise ValueError(f"Multiple GPUI paths for {name}")
                paths[name] = {
                    "path": (
                        gpui.relative_to(candidate) / Path(filename).parent
                    ).as_posix()
                }
    if names - paths.keys():
        raise ValueError(f"Missing GPUI crates · {sorted(names - paths.keys())}")
    return paths


def update_config(candidate, targets):
    config = candidate / ".cargo/config.toml"
    original = config.read_text()
    header = f'[patch."{GPUI}"]'
    comments, marker, _ = original.partition(header)
    if (
        not marker
        or tomllib.loads(comments)
        or list(tomllib.loads(original)) != ["patch"]
        or list(tomllib.loads(original)["patch"]) != [GPUI]
    ):
        raise ValueError(f"Review {config} before regenerating GPUI paths")
    names = gpui_packages(fork(candidate, "zed"), targets["zed"])
    entries = patches(candidate, targets["gpui"], names)
    config.write_text(
        comments
        + marker
        + "\n"
        + "".join(
            f'{name} = {{ path = "{entry["path"]}" }}\n'
            for name, entry in sorted(entries.items())
        )
    )


def check_local_lock(zed, names):
    # The local patch can also add iOS backend dependencies.
    def normalized(lock):
        for package in lock["package"]:
            if package["name"] in names:
                package.pop("source", None)
                package.pop("dependencies", None)
        return lock

    local = tomllib.loads((zed / "Cargo.lock").read_text())
    if normalized(local) != normalized(manifest(zed, "HEAD", "Cargo.lock")):
        raise ValueError("The working Cargo.lock contains changes outside GPUI")


def verify(candidate, target):
    if not (candidate / ".git").exists():
        raise ValueError(
            f"Candidate not found · {candidate} · run sync --zed {target[:12]}"
        )
    zed = fork(candidate, "zed")
    pin = gpui_revision(zed, target)
    for name, rev in [("gpui", pin), ("zed", target)]:
        repo = fork(candidate, name)
        if not (repo / ".git").exists():
            raise ValueError(f"Missing submodule · {repo}")
        merging = run(
            repo,
            "git",
            "rev-parse",
            "--verify",
            "--quiet",
            "MERGE_HEAD",
            stdout=subprocess.DEVNULL,
        )
        if merging.returncode == 0 or git(repo, "ls-files", "-u"):
            raise ValueError(f"Unfinished merge · {repo}")
        ancestor(repo, rev, "HEAD")
        if git(repo, "ls-files", "--others", "--exclude-standard"):
            raise ValueError(f"Review untracked files · {repo}")
        ancestor(repo, pinned_commit(candidate, repo), "HEAD")
        run(repo, "git", "diff", "--cached", "--exit-code", "--quiet", check=True)
        paths = ["--", ".", ":(exclude)Cargo.lock"] if name == "zed" else []
        run(repo, "git", "diff", "--exit-code", "--quiet", *paths, check=True)
    if gpui_revision(zed, "HEAD") != pin or version(zed, target) != version(
        zed, "HEAD"
    ):
        raise ValueError(
            "The merged Zed version or GPUI revision differs from the target"
        )
    names = gpui_packages(zed, "HEAD")
    if not gpui_packages(zed, target) <= names:
        raise ValueError(
            "The Zed commit dropped GPUI sources from the upstream Cargo.lock"
        )
    check_local_lock(zed, names)
    config = tomllib.loads((candidate / ".cargo/config.toml").read_text())
    if config["patch"][GPUI] != patches(candidate, "HEAD", names):
        raise ValueError(
            "The candidate Cargo configuration does not match the GPUI pin"
        )
    print(
        f"Sources verified · Zed {version(zed, 'HEAD')} · GPUI {pin[:12]} · {len(names)} crates",
        flush=True,
    )


def execute(repo, command, **extra):
    print(f"→ {repo.name} · {command}", flush=True)
    env = dict(
        os.environ, CARGO_TARGET_DIR=str(repo / "target"), ZED=str(repo.parent / "zed")
    )
    env.update(extra)
    run(repo, *shlex.split(command), env=env, check=True)


def test_duo(candidate, native_only):
    duo = candidate / "tools/duo.sh"
    device = run(
        candidate, str(duo), "create", "qa", check=True, stdout=subprocess.PIPE
    ).stdout.strip()
    run(candidate, "xcrun", "simctl", "bootstatus", device, "-b", check=True)
    execute(
        fork(candidate, "gpui"),
        "cargo test --locked -p gpui_platform_ios --target aarch64-apple-ios-sim "
        "--lib --test text_input --test window",
        CARGO_TARGET_AARCH64_APPLE_IOS_SIM_RUNNER=f"xcrun simctl spawn {device}",
    )
    if native_only:
        return
    zed = fork(candidate, "zed")
    app = zed / "target/aarch64-apple-ios-sim/debug/bundle/ios/Zed.app"
    info = plistlib.loads((app / "Info.plist").read_bytes())
    if info["CFBundleShortVersionString"] != version(zed, "HEAD"):
        raise ValueError("Zed.app version differs from the source version")
    result = run(
        candidate,
        str(duo),
        "install",
        str(app),
        "qa",
        check=True,
        stdout=subprocess.PIPE,
    )
    print(result.stdout.strip())
    pid = int(result.stdout.strip().split(": ")[-1])
    # simctl returns before the first frame and may miss a startup crash.
    time.sleep(5)
    process = run(
        candidate,
        "ps",
        "-p",
        str(pid),
        "-o",
        "comm=",
        check=True,
        stdout=subprocess.PIPE,
    )
    if Path(process.stdout.strip()).name != info["CFBundleExecutable"]:
        raise ValueError("Zed exited during simulator startup")
    run(
        candidate,
        str(duo),
        "screenshot",
        str(candidate / "artifacts/duo.png"),
        "folded",
        "qa",
        check=True,
    )


def validate(candidate, target, only):
    verify(candidate, target)
    if only == "sources":
        return
    zed = fork(candidate, "zed")
    gpui = fork(candidate, "gpui")
    if only in (None, "gpui"):
        execute(gpui, "script/release-notes check")
        execute(gpui, "cargo test --locked -p gpui -p gpui_platform_ios --lib")
    if only in (None, "build", "duo"):
        execute(zed, "cargo tree -p zed --depth 0")
        local = tomllib.loads((zed / "Cargo.lock").read_text())
        if any(
            pkg.get("source", "").startswith("git+" + GPUI + "?")
            for pkg in local["package"]
        ):
            raise ValueError("Cargo still uses a remote copy of GPUI")
    if only in (None, "build"):
        execute(zed, "script/check-ios --locked")
        execute(zed, "cargo check --locked -p zed")
        execute(zed, "script/clippy --locked")
        execute(
            zed,
            "cargo test --locked --lib -p terminal_view clicking_a_terminal_requests_the_software_keyboard",
        )
    if only in (None, "duo"):
        execute(zed, "script/bundle-ios -t simulator")
    if only in (None, "duo", "native"):
        test_duo(candidate, only == "native")
    verify(candidate, target)


def candidate_revision(root, revision, here):
    if revision:
        return revision
    if here:
        branch = git(root, "branch", "--show-current")
        if re.fullmatch("codex/sync-[0-9a-f]{12}", branch):
            return branch.removeprefix("codex/sync-")
    else:
        candidates = [
            path.name
            for path in (root / "artifacts/sync").glob("*")
            if re.fullmatch("[0-9a-f]{12}", path.name) and (path / ".git").exists()
        ]
        if len(candidates) == 1:
            return candidates[0]
    raise ValueError("Specify the candidate commit with --zed")


def main():
    parser = argparse.ArgumentParser(prog="tools/upstream", description=__doc__)
    parser.add_argument("command", choices=["status", "check", "sync", "validate"])
    parser.add_argument("--zed", help="upstream main commit to merge or validate")
    parser.add_argument(
        "--offline", action="store_true", help="use local Git references"
    )
    parser.add_argument(
        "--only",
        choices=["sources", "gpui", "build", "native", "duo"],
        help="run a single validation step",
    )
    parser.add_argument(
        "--here",
        action="store_true",
        help="validate the current candidate checkout",
    )
    args = parser.parse_args()
    if (args.only or args.here) and args.command != "validate":
        parser.error("--only and --here require validate")
    if args.command == "validate":
        revision = candidate_revision(ROOT, args.zed, args.here)
        target = git(
            fork(ROOT, "zed"),
            "rev-parse",
            "--verify",
            "--end-of-options",
            f"{revision}^{{commit}}",
        )
        validate(
            ROOT if args.here else ROOT / "artifacts/sync" / target[:12],
            target,
            args.only,
        )
        return
    base, targets = plan(ROOT, args.zed or "upstream/main", args.offline)
    if args.command == "check":
        for name in FORKS:
            paths = conflicts(fork(ROOT, name), base[name], targets[name])
            print(
                f"{name} · {len(paths)} conflicting file{'s' if len(paths) != 1 else ''}",
                *paths,
                sep="\n  ",
            )
    elif args.command == "sync":
        prepare(ROOT, base, targets)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Sync failed · {error}")
