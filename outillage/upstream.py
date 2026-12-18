"""Synchroniser les deux forks à partir du couple de commits enregistré par zed-ios."""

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
        raise ValueError(f"{rev} doit épingler une seule révision complète de GPUI")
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
        raise ValueError(f"{repo.name} · {before} n’est pas un ancêtre de {after}")


def plan(root, revision, offline):
    base = {name: git(root, "rev-parse", f"HEAD:{name}") for name in FORKS}
    for name in FORKS:
        repo = root / name
        if not (repo / ".git").exists():
            raise ValueError(
                "Initialiser les sous-modules avec git submodule update --init"
            )
        if not offline:
            fetch(repo)
    zed = root / "zed"
    target = git(
        zed, "rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}"
    )
    ancestor(zed, target, "upstream/main")
    previous = git(zed, "merge-base", base["zed"], "upstream/main")
    ancestor(zed, previous, target)
    pin = gpui_revision(zed, target)
    if not offline and run(root / "gpui", "git", "cat-file", "-e", pin).returncode:
        git(root / "gpui", "fetch", "--no-tags", "upstream", pin)
    ancestor(root / "gpui", gpui_revision(zed, base["zed"]), pin)
    targets = {"zed": target, "gpui": pin}
    print(f"Zed {version(zed, base['zed'])} → {version(zed, target)}")
    for name in FORKS:
        repo = root / name
        git(repo, "merge-base", base[name], targets[name])
        count = git(repo, "rev-list", "--count", f"{base[name]}..{targets[name]}")
        print(
            f"{name} · {base[name][:10]} + {targets[name][:10]} · {count} commits amont"
        )
    candidates = git(
        root, "branch", "--format=%(refname:short)", "--list", "codex/sync-*"
    )
    for branch in candidates.splitlines():
        print(f"Branche de synchronisation locale · {branch}")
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
    candidate = root / "artefacts" / "sync" / suffix
    if all(
        git(root / name, "rev-list", "--count", f"{base[name]}..{targets[name]}") == "0"
        for name in FORKS
    ):
        print("Les révisions sont déjà intégrées.")
        return
    if candidate.exists() or any(
        git(repo, "branch", "--list", branch)
        for repo in [root, *(root / name for name in FORKS)]
    ):
        raise ValueError(f"Synchronisation déjà préparée · {branch} · {candidate}")
    for name in FORKS:
        repo = root / name
        if git(repo, "rev-parse", "HEAD") != base[name] or git(
            repo, "status", "--porcelain"
        ):
            print(
                f"{name} · seules les sources du commit racine {base[name][:12]} seront reprises."
            )
        git(root / name, "config", "--local", "rerere.enabled", "true")
        git(root / name, "config", "--local", "rerere.autoupdate", "false")
    git(root, "worktree", "add", "-b", branch, str(candidate), "HEAD")
    print(f"Candidat · {candidate}", flush=True)
    for name in FORKS:
        repo = candidate / name
        git(root / name, "worktree", "add", "-b", branch, str(repo), base[name])
        result = run(repo, "git", "merge", "--no-ff", "--no-commit", targets[name])
        if result.returncode and not git(repo, "ls-files", "-u"):
            result.check_returncode()
    update_config(candidate, targets)
    print("Inspecter chaque fusion et la terminer dans son dossier avant validation.")


def gpui_packages(zed, rev):
    pin = gpui_revision(zed, rev)
    packages = manifest(zed, rev, "Cargo.lock")["package"]
    names = {
        p["name"] for p in packages if p.get("source") == f"git+{GPUI}?rev={pin}#{pin}"
    }
    if "gpui" not in names or "gpui_platform_ios" not in names:
        raise ValueError(f"{rev} · sources Git GPUI manquantes dans Cargo.lock")
    return names


def patches(gpui, revision, names):
    paths = {}
    files = git(gpui, "ls-tree", "-r", "--name-only", revision, "crates").splitlines()
    for filename in files:
        if filename.endswith("/Cargo.toml"):
            name = manifest(gpui, revision, filename).get("package", {}).get("name")
            if name in names:
                if name in paths:
                    raise ValueError(f"Plusieurs chemins GPUI pour {name}")
                paths[name] = {"path": str(Path("gpui") / Path(filename).parent)}
    if names - paths.keys():
        raise ValueError(f"Crates GPUI introuvables · {sorted(names - paths.keys())}")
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
        raise ValueError(
            f"Vérifier manuellement {config} avant de régénérer les chemins GPUI"
        )
    names = gpui_packages(candidate / "zed", targets["zed"])
    entries = patches(candidate / "gpui", targets["gpui"], names)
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
    # La substitution peut aussi ajouter les dépendances propres au backend iOS.
    def normalized(lock):
        for package in lock["package"]:
            if package["name"] in names:
                package.pop("source", None)
                package.pop("dependencies", None)
        return lock

    local = tomllib.loads((zed / "Cargo.lock").read_text())
    if normalized(local) != normalized(manifest(zed, "HEAD", "Cargo.lock")):
        raise ValueError("Changements hors GPUI dans le Cargo.lock de travail")


def verify(candidate, target):
    zed = candidate / "zed"
    gpui = candidate / "gpui"
    if not (candidate / ".git").exists():
        raise ValueError(
            f"Candidat absent · {candidate} · lancer sync --zed {target[:12]}"
        )
    pin = gpui_revision(zed, target)
    for name, rev in [("gpui", pin), ("zed", target)]:
        repo = candidate / name
        if not (repo / ".git").exists():
            raise ValueError(f"Sous-module absent · {repo}")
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
            raise ValueError(f"Fusion à terminer · {repo}")
        ancestor(repo, rev, "HEAD")
        if git(repo, "ls-files", "--others", "--exclude-standard"):
            raise ValueError(f"Fichiers non suivis à examiner · {repo}")
        ancestor(repo, git(candidate, "rev-parse", f"HEAD:{name}"), "HEAD")
        run(repo, "git", "diff", "--cached", "--exit-code", "--quiet", check=True)
        paths = ["--", ".", ":(exclude)Cargo.lock"] if name == "zed" else []
        run(repo, "git", "diff", "--exit-code", "--quiet", *paths, check=True)
    if gpui_revision(zed, "HEAD") != pin or version(zed, target) != version(
        zed, "HEAD"
    ):
        raise ValueError(
            "La version ou la révision GPUI de la fusion diffère de la cible"
        )
    names = gpui_packages(zed, "HEAD")
    if not gpui_packages(zed, target) <= names:
        raise ValueError("Le commit Zed a perdu des sources GPUI du Cargo.lock amont")
    check_local_lock(zed, names)
    config = tomllib.loads((candidate / ".cargo/config.toml").read_text())
    if config["patch"][GPUI] != patches(gpui, "HEAD", names):
        raise ValueError(
            "La configuration Cargo du candidat ne couvre pas le GPUI épinglé"
        )
    print(
        f"Sources vérifiées · Zed {version(zed, 'HEAD')} · GPUI {pin[:12]} · {len(names)} crates",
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
    duo = candidate / "outillage/duo.sh"
    device = run(
        candidate, str(duo), "creer", "qa", check=True, stdout=subprocess.PIPE
    ).stdout.strip()
    run(candidate, "xcrun", "simctl", "bootstatus", device, "-b", check=True)
    execute(
        candidate / "gpui",
        "cargo test --locked -p gpui_platform_ios --target aarch64-apple-ios-sim "
        "--lib --test text_input --test window",
        CARGO_TARGET_AARCH64_APPLE_IOS_SIM_RUNNER=f"xcrun simctl spawn {device}",
    )
    if native_only:
        return
    zed = candidate / "zed"
    app = zed / "target/aarch64-apple-ios-sim/debug/bundle/ios/Zed.app"
    info = plistlib.loads((app / "Info.plist").read_bytes())
    if info["CFBundleShortVersionString"] != version(zed, "HEAD"):
        raise ValueError("Version de Zed.app différente de celle des sources")
    result = run(
        candidate,
        str(duo),
        "installer",
        str(app),
        "qa",
        check=True,
        stdout=subprocess.PIPE,
    )
    print(result.stdout.strip())
    pid = int(result.stdout.strip().split(": ")[-1])
    # simctl rend la main avant la première image et les éventuels plantages au démarrage.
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
        raise ValueError("Zed a quitté le simulateur au démarrage")
    run(
        candidate,
        str(duo),
        "capture",
        str(candidate / "artefacts/duo.png"),
        "plie",
        "qa",
        check=True,
    )


def validate(candidate, target, only):
    verify(candidate, target)
    if only == "sources":
        return
    zed = candidate / "zed"
    gpui = candidate / "gpui"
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
            raise ValueError("Cargo utilise encore une copie distante de GPUI")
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
            for path in (root / "artefacts/sync").glob("*")
            if re.fullmatch("[0-9a-f]{12}", path.name) and (path / ".git").exists()
        ]
        if len(candidates) == 1:
            return candidates[0]
    raise ValueError("Préciser le commit du candidat avec --zed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["status", "check", "sync", "validate"])
    parser.add_argument("--zed", help="commit de main à intégrer ou à valider")
    parser.add_argument(
        "--offline", action="store_true", help="utiliser les références locales"
    )
    parser.add_argument(
        "--only",
        choices=["sources", "gpui", "build", "native", "duo"],
        help="limiter validate à une étape",
    )
    parser.add_argument(
        "--here",
        action="store_true",
        help="valider le checkout courant d’une branche candidate",
    )
    args = parser.parse_args()
    if (args.only or args.here) and args.command != "validate":
        parser.error("--only et --here s’appliquent à validate")
    if args.command == "validate":
        revision = candidate_revision(ROOT, args.zed, args.here)
        target = git(
            ROOT / "zed",
            "rev-parse",
            "--verify",
            "--end-of-options",
            f"{revision}^{{commit}}",
        )
        validate(
            ROOT if args.here else ROOT / "artefacts/sync" / target[:12],
            target,
            args.only,
        )
        return
    base, targets = plan(ROOT, args.zed or "upstream/main", args.offline)
    if args.command == "check":
        for name in FORKS:
            paths = conflicts(ROOT / name, base[name], targets[name])
            print(f"{name} · {len(paths)} fichiers en conflit", *paths, sep="\n  ")
    elif args.command == "sync":
        prepare(ROOT, base, targets)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Échec de la synchronisation · {error}")
