"""Plan, build, verify and publish Zed iOS releases from a local Mac."""

import argparse
import contextlib
import hashlib
import json
import os
import plistlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import upstream

ROOT = upstream.ROOT
REPOSITORY = "atinseau/zed-ios"
DEVICE = "Zed-iOS.ipa"
SIMULATOR = "Zed-iOS-simulator.zip"
ASSETS = (DEVICE, SIMULATOR, "release.json", "SHA256SUMS")
VERSION = r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def release_notes(changelog, version):
    sections = re.split(r"^## (.+)$", changelog, flags=re.MULTILINE)
    entries = [
        body.strip()
        for header, body in zip(sections[1::2], sections[2::2], strict=True)
        if re.fullmatch(rf"{re.escape(version)} - \d{{4}}-\d{{2}}-\d{{2}}", header)
    ]
    require(
        len(entries) == 1 and entries[0] and "- " in entries[0],
        f"Expected one dated section with release notes for {version} in CHANGELOG.md",
    )
    require(
        not re.search(r"\b(TODO|TBD|FIXME)\b", entries[0]),
        "Replace unfinished changelog text",
    )
    return entries[0]


def versions(root):
    zed = upstream.fork(root, "zed")
    base = upstream.version(zed, upstream.pinned_commit(root, zed))
    require(re.fullmatch(VERSION, base), f"Invalid Zed version {base}")
    tags = upstream.git(
        root, "tag", "--list", "ios-v*", "--merged", "HEAD", "--sort=-version:refname"
    ).splitlines()
    tags = [t for t in tags if re.fullmatch(rf"ios-v{VERSION}-[1-9]\d*", t)]
    number = max(
        (int(t.rsplit("-", 1)[1]) for t in tags if t.startswith(f"ios-v{base}-")),
        default=0,
    )
    return (tags[0] if tags else None), f"{base}-{number + 1}"


def plan(root):
    previous, version = versions(root)
    print(f"Next release · ios-v{version}")
    if not previous:
        return
    print(f"Changes since {previous}")
    for name in upstream.FORKS:
        repo = upstream.fork(root, name)
        previous_path = upstream.git(
            root,
            "config",
            f"--blob={previous}:.gitmodules",
            "--get",
            f"submodule.{name}.path",
        )
        before = upstream.git(root, "rev-parse", f"{previous}:{previous_path}")
        after = upstream.pinned_commit(root, repo)
        print(f"\n{name} · {before[:10]} → {after[:10]}")
        print(
            upstream.git(repo, "log", "--no-merges", "--oneline", f"{before}..{after}")
            or "No changes"
        )
    print("\nWorkspace")
    print(
        upstream.git(root, "log", "--first-parent", "--oneline", f"{previous}..HEAD")
        or "No changes"
    )


def snapshot(root, version):
    require(
        re.fullmatch(rf"{VERSION}-[1-9]\d*", version), "Use a version like 1.35.0-2"
    )
    require(
        not upstream.git(root, "status", "--porcelain", "--ignore-submodules=dirty"),
        "Commit workspace changes and pin the forks before building",
    )
    pins = {}
    for name in upstream.FORKS:
        repo = upstream.fork(root, name)
        pins[name] = upstream.pinned_commit(root, repo)
        require(
            upstream.git(repo, "rev-parse", "HEAD") == pins[name],
            f"Unpinned {name} checkout",
        )
    zed = upstream.fork(root, "zed")
    require(
        upstream.version(zed, "HEAD") == version.split("-")[0],
        "Version differs from the pinned Zed version",
    )
    upstream.verify(root, pins["zed"])
    notes = release_notes((root / "CHANGELOG.md").read_text(), version)
    return {
        "version": version,
        "commit": upstream.git(root, "rev-parse", "HEAD"),
        **pins,
    }, notes


def package(app, output, version):
    device = output.name == DEVICE
    require(
        app.name == "Zed.app" and app.is_dir() and not app.is_symlink(),
        f"Missing bundle {app}",
    )
    info = plistlib.loads((app / "Info.plist").read_bytes())
    require(
        info["CFBundleShortVersionString"] == version.split("-")[0],
        "Wrong application version",
    )
    require(
        info["DTPlatformName"] == ("iphoneos" if device else "iphonesimulator"),
        "Wrong Apple platform",
    )
    require(
        info["CFBundleIdentifier"] == "dev.zed.Zed-Dev", "Unexpected app identifier"
    )
    require((app / "zed").is_file(), "Missing Zed executable")
    for path in app.rglob("*"):
        require(
            not path.is_symlink()
            and path.suffix.lower()
            not in {".mobileprovision", ".p12", ".key", ".pem", ".provisionprofile"},
            f"Private or linked file in bundle: {path.name}",
        )
    identity = upstream.run(
        ROOT, "codesign", "-dv", str(app), check=True, stderr=subprocess.PIPE
    ).stderr
    require(
        "Signature=adhoc" in identity and "Authority=" not in identity,
        "Refusing an identity-signed bundle",
    )
    upstream.run(
        ROOT, "codesign", "--verify", "--strict", "--deep", str(app), check=True
    )
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        staged = Path(temp) / "Payload" / app.name if device else Path(temp) / app.name
        shutil.copytree(app, staged)
        if device:
            upstream.run(
                ROOT, "codesign", "--remove-signature", str(staged), check=True
            )
            signature = upstream.run(
                ROOT, "codesign", "-d", str(staged), stderr=subprocess.PIPE
            )
            require(signature.returncode != 0, "Device executable is still signed")
        with zipfile.ZipFile(
            output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6
        ) as archive:
            for file in sorted(staged.rglob("*")):
                if file.is_file():
                    archive.write(file, file.relative_to(temp))


def verify_archive(path, version):
    device = path.name == DEVICE
    prefix = "Payload/Zed.app/" if device else "Zed.app/"
    with zipfile.ZipFile(path) as archive:
        files = archive.namelist()
        require(len(files) == len(set(files)), f"Duplicate entry in {path.name}")
        for member in archive.infolist():
            name = member.filename
            require(
                name.startswith(prefix)
                and ".." not in Path(name).parts
                and not stat.S_ISLNK(member.external_attr >> 16),
                f"Unexpected archive path {name}",
            )
            require(
                not name.lower().endswith(
                    (".mobileprovision", ".p12", ".key", ".pem", ".provisionprofile")
                ),
                f"Private file in {path.name}",
            )
            require(
                not device or "_CodeSignature/" not in name,
                "The public IPA must be unsigned",
            )
        info = plistlib.loads(archive.read(prefix + "Info.plist"))
        require(
            info["CFBundleIdentifier"] == "dev.zed.Zed-Dev", "Unexpected app identifier"
        )
        require(
            info["CFBundleShortVersionString"] == version.split("-")[0]
            and info["DTPlatformName"] == ("iphoneos" if device else "iphonesimulator"),
            "Bundle metadata mismatch",
        )
        require(
            archive.getinfo(prefix + "zed").external_attr >> 16 & 0o111,
            "Missing executable permissions",
        )
        require(
            prefix + "remote_server/zed-remote-server-macos-aarch64.gz" in files,
            "Missing remote server",
        )
        require(archive.testzip() is None, f"Corrupt archive {path.name}")


def build(root, version, output):
    pins, _ = snapshot(root, version)
    require(
        not output.exists(),
        f"{output} already exists. Verify it or move it aside before rebuilding.",
    )
    zed = upstream.fork(root, "zed")
    env = os.environ.copy()
    for key in (
        "ZED_IOS_SIGNING_IDENTITY",
        "ZED_IOS_PROVISIONING_PROFILE",
        "ALLOW_MISSING_LICENSES",
        "ZED_IOS_REMOTE_SERVER_TARGETS",
    ):
        env.pop(key, None)
    env["ZED_COMMIT_SHA"] = pins["zed"]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / "release"
        stage.mkdir()
        upstream.run(
            zed, "cargo", "tree", "-p", "zed", "--depth", "0", env=env, check=True
        )
        for platform, target, name in (
            ("simulator", "aarch64-apple-ios-sim", SIMULATOR),
            ("device", "aarch64-apple-ios", DEVICE),
        ):
            upstream.run(
                zed,
                "script/bundle-ios",
                "-t",
                platform,
                "-p",
                "release-fast",
                env=env,
                check=True,
            )
            package(
                zed / "target" / target / "release-fast/bundle/ios/Zed.app",
                stage / name,
                version,
            )
            verify_archive(stage / name, version)
        require(
            snapshot(root, version)[0] == pins,
            "Source revisions changed during the build",
        )
        (stage / "release.json").write_text(json.dumps(pins, indent=2) + "\n")
        (stage / "SHA256SUMS").write_text(
            "".join(f"{digest(stage / name)}  {name}\n" for name in ASSETS[:-1])
        )
        stage.rename(output)
    print(f"Verified local artifacts · {output}")


def verify(root, version, output):
    pins, notes = snapshot(root, version)
    require(
        output.is_dir() and not output.is_symlink(), "Run tools/release build first"
    )
    require(
        sorted(file.name for file in output.iterdir()) == sorted(ASSETS),
        "Unexpected or missing release files",
    )
    require(
        all(
            (output / name).is_file() and not (output / name).is_symlink()
            for name in ASSETS
        ),
        "Invalid release file",
    )
    require(
        json.loads((output / "release.json").read_text()) == pins,
        "Artifacts belong to another commit",
    )
    sums = "".join(f"{digest(output / name)}  {name}\n" for name in ASSETS[:-1])
    require((output / "SHA256SUMS").read_text() == sums, "Checksum mismatch")
    for name in (DEVICE, SIMULATOR):
        verify_archive(output / name, version)
    print(f"Verified {version} · {pins['commit'][:10]}")
    return pins, notes


def release_body(pins, notes):
    repo = f"https://github.com/{REPOSITORY}"
    sources = " · ".join(
        f"[{label} source](https://github.com/atinseau/{name}/tree/{pins[name]})"
        for name, label in (("zed", "Zed"), ("gpui", "GPUI"))
    )
    return f"""{notes}

## Install

- **iPhone** · Download [{DEVICE}]({repo}/releases/download/ios-v{pins["version"]}/{DEVICE}) and sign it for your device. The public IPA is unsigned.
- **Apple silicon Mac** · Download [{SIMULATOR}]({repo}/releases/download/ios-v{pins["version"]}/{SIMULATOR}) for the iOS Simulator.

[Installation guide]({repo}/blob/{pins["commit"]}/README.md#install) · [Changelog]({repo}/blob/{pins["commit"]}/CHANGELOG.md)

## Source and verification

{sources} · [Workspace]({repo}/tree/{pins["commit"]})

Use `SHA256SUMS` to verify downloads. The GitHub-generated source archives omit submodules. Clone the tag with `--recurse-submodules` for the complete build tree.
"""


def gh(*args):
    return upstream.run(
        ROOT, "gh", *args, check=True, stdout=subprocess.PIPE
    ).stdout.strip()


def publish(root, version, output):
    pins, notes = verify(root, version, output)
    tag = f"ios-v{version}"
    require(
        upstream.git(root, "branch", "--show-current") == "master",
        "Publish from master",
    )
    require(
        upstream.git(root, "remote", "get-url", "origin")
        in (
            f"git@github.com:{REPOSITORY}.git",
            f"https://github.com/{REPOSITORY}.git",
            f"https://github.com/{REPOSITORY}",
        ),
        "Unexpected origin",
    )
    require(
        gh("api", "user", "--jq", ".login") == REPOSITORY.split("/")[0],
        "Only the repository owner can publish",
    )
    require(
        gh("api", f"repos/{REPOSITORY}/git/ref/heads/master", "--jq", ".object.sha")
        == pins["commit"],
        "Push the tested master commit first",
    )
    if not upstream.git(root, "tag", "--list", tag):
        require(
            versions(root)[1] == version,
            "Run tools/release plan to find the next build",
        )
        upstream.git(root, "tag", "-a", tag, "-m", f"Zed iOS {version}")
    require(
        upstream.git(root, "rev-parse", f"{tag}^{{commit}}") == pins["commit"],
        "Tag already points elsewhere",
    )
    upstream.git(root, "push", "origin", f"refs/tags/{tag}")

    def details():
        release_id = gh(
            "release",
            "view",
            tag,
            "--repo",
            REPOSITORY,
            "--json",
            "databaseId",
            "--jq",
            ".databaseId",
        )
        data = json.loads(gh("api", f"repos/{REPOSITORY}/releases/{release_id}"))
        require(data["tag_name"] == tag, "Unexpected release tag")
        return data

    tags = gh(
        "release",
        "list",
        "--repo",
        REPOSITORY,
        "--limit",
        "100",
        "--json",
        "tagName",
        "--jq",
        ".[].tagName",
    ).splitlines()
    if tag not in tags:
        upstream.run(
            root,
            "gh",
            "release",
            "create",
            tag,
            "--repo",
            REPOSITORY,
            "--verify-tag",
            "--draft",
            "--title",
            f"Zed for iOS {version}",
            "--notes-file",
            "-",
            input=release_body(pins, notes),
            check=True,
        )
    release = details()
    require(release["draft"], "Published releases cannot be replaced")
    require(
        release["body"].strip().replace("\r\n", "\n")
        == release_body(pins, notes).strip(),
        "Draft notes differ from CHANGELOG.md",
    )
    expected = {name: "sha256:" + digest(output / name) for name in ASSETS}
    for asset in release["assets"]:
        require(
            asset["name"] in expected
            and asset.get("digest") == expected[asset["name"]],
            "Review unexpected or mismatched draft assets",
        )
    for name in ASSETS:
        if not any(a["name"] == name for a in release["assets"]):
            gh("release", "upload", tag, "--repo", REPOSITORY, str(output / name))
    remote = details()
    require(
        {a["name"]: a.get("digest") for a in remote["assets"]} == expected,
        "GitHub asset digests do not match the local release",
    )
    require(
        remote["draft"]
        and remote["body"].strip().replace("\r\n", "\n")
        == release_body(pins, notes).strip(),
        "Review the changed draft before publishing",
    )
    gh("release", "edit", tag, "--repo", REPOSITORY, "--draft=false", "--latest")
    result = details()
    require(not result["draft"], "GitHub still reports a draft")
    print(result["html_url"])


def main():
    parser = argparse.ArgumentParser(prog="tools/release", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser(
        "plan", help="show the next tag and changes since the previous release"
    )
    for name in ("notes", "build", "verify", "publish"):
        commands.add_parser(name).add_argument(
            "version", help="Zed version and build number, e.g. 1.35.0-2"
        )
    args = parser.parse_args()
    if args.command == "plan":
        return plan(ROOT)
    if args.command == "notes":
        with contextlib.redirect_stdout(sys.stderr):
            pins, notes = snapshot(ROOT, args.version)
        print(release_body(pins, notes), end="")
        return
    output = ROOT / "artifacts/releases" / f"ios-v{args.version}"
    return {"build": build, "verify": verify, "publish": publish}[args.command](
        ROOT, args.version, output
    )


if __name__ == "__main__":
    try:
        main()
    except (
        OSError,
        ValueError,
        KeyError,
        subprocess.CalledProcessError,
        zipfile.BadZipFile,
    ) as error:
        sys.exit(f"Release failed · {error}")
