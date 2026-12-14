"""Sign one local development IPA without contacting the Apple Developer portal."""
import datetime
import fnmatch
import hashlib
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import zipfile

BUILD=Path(__file__).resolve().parent.parent/"artefacts/build"
SOURCE=BUILD/"iphoneos/Zed.app"

def read_profile(path):
    data=subprocess.run(["security","cms","-D","-i",str(path)],capture_output=True,check=True)
    return plistlib.loads(data.stdout)

def signing_material(bundle):
    identities=subprocess.check_output(["security","find-identity","-v","-p","codesigning"])
    found=[]
    now=datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
    for folder in ("Library/Developer/Xcode/UserData/Provisioning Profiles","Library/MobileDevice/Provisioning Profiles"):
        for path in (Path.home()/folder).glob("*.mobileprovision"):
            profile=read_profile(path)
            ent=profile["Entitlements"]
            prefix=profile["ApplicationIdentifierPrefix"][0]
            aid=f"{prefix}.{bundle}"
            if not (profile["ExpirationDate"]>now and "iOS" in profile["Platform"] and
                    profile.get("ProvisionedDevices") and ent.get("get-task-allow") and
                    fnmatch.fnmatchcase(aid,ent["application-identifier"]) and
                    any(fnmatch.fnmatchcase(aid,pattern) for pattern in ent["keychain-access-groups"])):
                continue
            for cert in profile["DeveloperCertificates"]:
                fingerprint=hashlib.sha1(cert).hexdigest().upper()
                if fingerprint.encode() in identities:
                    found.append((path,profile,fingerprint,aid))
    if len(found)!=1:
        raise SystemExit(f"Profils de développement compatibles trouvés ({len(found)}). Un seul est attendu.")
    return found[0]

def main():
    os.umask(0o077)
    metadata=plistlib.loads((SOURCE/"Info.plist").read_bytes())
    if metadata.get("CFBundleSupportedPlatforms")!=["iPhoneOS"]:
        raise SystemExit(f"Vérifiez la cible dans {SOURCE}.")
    path,profile,identity,aid=signing_material(metadata["CFBundleIdentifier"])
    team=profile["TeamIdentifier"][0]
    ent={"application-identifier":aid,"com.apple.developer.team-identifier":team,
         "keychain-access-groups":[aid],"get-task-allow":True}
    with tempfile.TemporaryDirectory(dir=BUILD) as folder:
        root=Path(folder)
        payload=root/"Payload"
        app=payload/"Zed.app"
        shutil.copytree(SOURCE,app)
        shutil.copyfile(path,app/"embedded.mobileprovision")
        rights=root/"development.plist"
        rights.write_bytes(plistlib.dumps(ent))
        subprocess.run(["codesign","--force","--sign",identity,"--timestamp=none",
            "--entitlements",rights,"--generate-entitlement-der",app],check=True)
        archive=root/"Zed-Duo-Development.ipa"
        with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED) as out:
            for file in sorted(app.rglob("*")):
                if file.is_file():
                    out.write(file,file.relative_to(root))
        with zipfile.ZipFile(archive) as ipa:
            ipa.extractall(root/"verify")
        extracted=root/"verify/Payload/Zed.app"
        (extracted/metadata["CFBundleExecutable"]).chmod(0o755)
        subprocess.run(["codesign","--verify","--strict",extracted],check=True)
        actual=plistlib.loads(subprocess.check_output(["codesign","-d","--entitlements","-","--xml",extracted],stderr=subprocess.DEVNULL))
        if actual!=ent or read_profile(extracted/"embedded.mobileprovision")["UUID"]!=profile["UUID"]:
            raise SystemExit("Vérification du profil ou des droits impossible")
        os.replace(archive,BUILD/archive.name)
    print("IPA de développement signé et vérifié après extraction.")
    print("Appareils enregistrés",len(profile["ProvisionedDevices"]))
    print("Expiration du profil (UTC)",profile["ExpirationDate"].date())

if __name__=="__main__":
    main()
