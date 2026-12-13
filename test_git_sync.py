"""Disposable TLS smart Git service for the Mac helper and the Duo simulator."""
import base64
import datetime
import http.server
import ipaddress
import os
from pathlib import Path
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import contextmanager
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
import test_git_hunks
from test_agent_stream import stream_fixture


def tls(folder):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "Duo ephemeral")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .not_valid_before(now - datetime.timedelta(minutes=1))
            .not_valid_after(now + datetime.timedelta(hours=1))
            .serial_number(x509.random_serial_number()).public_key(key.public_key())
            .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]), False)
            .sign(key, hashes.SHA256()).public_bytes(serialization.Encoding.PEM))
    path = folder / "test.pem"
    path.write_bytes(cert + key.private_bytes(serialization.Encoding.PEM,
                     serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(path)
    return ctx, cert.decode()


@contextmanager
def fixture():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        ctx, cert = tls(folder)
        env = dict(PATH="/usr/bin:/bin", HOME="/var/empty", GIT_CONFIG_NOSYSTEM="1")
        repositories = ("local.git", "ssh.git", "ui.git", "mobile.git", "empty.git", "private.git")
        for repo in repositories:
            subprocess.run(["git","init","-q","--bare","-b","main",repo], cwd=folder, env=env, check=True)
        # A non-main default branch, tag, remote topic, executable and CRLF text.
        seed = folder/"seed"
        def seed_git(*args):
            subprocess.run(["git", "-C", str(seed), *args], env=env, check=True)
        seed.mkdir()
        seed_git("init", "-q", "-b", "release/duo")
        seed_git("config", "user.name", "Duo QA")
        seed_git("config", "user.email", "test@localhost")
        (seed/"src").mkdir()
        (seed/"README.md").write_bytes("Éditeur 🦀\r\n".encode())
        (seed/"src"/"demo.rs").write_text("fn main() {}\n")
        (seed/"run").write_bytes(b"#!/bin/sh\n")
        (seed/"run").chmod(0o755)
        seed_git("add", ".")
        seed_git("commit", "-qm", "Initial")
        seed_git("tag","v1")
        seed_git("branch","topic")
        (seed/"src"/"demo.rs").write_text("fn main() { /* duo */ }\n")
        seed_git("commit","-qam","Duo")
        for dest in ("mobile.git","private.git"):
            seed_git("push","-q",str(folder/dest),"--all")
            seed_git("push","-q",str(folder/dest),"--tags")
            seed_git("--git-dir="+str(folder/dest),"symbolic-ref","HEAD","refs/heads/release/duo")
        class Git(http.server.BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                path, _, query = self.path.partition("?")
                if path not in ["/"+r+"/"+s for r in repositories
                                for s in ("info/refs","git-upload-pack","git-receive-pack")]:
                    return self.send_error(404)
                if not path.startswith(("/mobile.git/","/empty.git/")) and self.headers.get("Authorization") != "Basic "+base64.b64encode(b"duo:fixture").decode():
                    return self.send_error(401)
                size = int(self.headers.get("Content-Length",0))
                if not 0 <= size <= 4*1024*1024:
                    return self.send_error(413)
                cgi = dict(env, GIT_PROJECT_ROOT=tmp, GIT_HTTP_EXPORT_ALL="1", REMOTE_USER="duo",
                           PATH_INFO=path, REQUEST_METHOD=self.command, QUERY_STRING=query,
                           CONTENT_TYPE=self.headers.get("Content-Type",""),CONTENT_LENGTH=str(size))
                raw = subprocess.check_output(["git","http-backend"],cwd=folder,env=cgi,
                                               input=self.rfile.read(size),timeout=10)
                headers, body = raw.split(b"\r\n\r\n",1)
                if path == "/ui.git/git-receive-pack":
                    # Simulate another developer updating the tracked document.
                    git = ["git", "--git-dir="+str(folder/"ui.git")]
                    author = dict(env,GIT_AUTHOR_NAME="Duo",GIT_AUTHOR_EMAIL="test@localhost",
                                  GIT_COMMITTER_NAME="Duo",GIT_COMMITTER_EMAIL="test@localhost")
                    def run(*cmd,data=b""):
                        return subprocess.check_output(git+list(cmd),env=author,input=data).strip()
                    parent=run("rev-parse","refs/heads/main").decode()
                    blob=run("hash-object","-w","--stdin",data=b"const LIMIT: usize = 55;\n")
                    tree=run("mktree",data=b"100644 blob "+blob+b"\tsettings.rs\n").decode()
                    commit=run("commit-tree",tree,"-p",parent,"-m","Modifier le seuil").decode()
                    run("update-ref","refs/heads/main",commit,parent)
                self.send_response(200)
                for header in headers.decode().splitlines():
                    key, val = header.split(": ",1)
                    self.send_header(key,val)
                self.send_header("Content-Length",str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            do_POST = do_GET

        with http.server.ThreadingHTTPServer(("127.0.0.1",0), Git) as server:
            server.socket = ctx.wrap_socket(server.socket,server_side=True)
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:
                yield folder, f"https://127.0.0.1:{server.server_port}", cert
            finally:
                server.shutdown()


class SyncTests(unittest.TestCase):
    def setUp(self):
        for name in ("call","seed","git"):
            setattr(self,name,getattr(test_git_hunks.HunkTests,name).__get__(self))
        test_git_hunks.HunkTests.setUp(self)
        self.seed(b"base\n")
        self.git("branch","-M","main")
        self.folder, self.url, self.cert = self.enterContext(fixture())
        self.env["ZED_DUO_TEST_CERT"] = self.cert
        self.bare = self.folder/"local.git"
        self.other = self.folder/"other"
        self.add = dict(AddRemote=dict(name="origin",url=self.url+"/local.git"))

    def transfer(self, mode, fail=False, auth="duo:fixture", dirty=(), state=None):
        state = state or self.call({"Remotes":mode})
        remote = state["sync"]["remotes"][0]
        return self.call({"Transfer":dict(mode=mode,destination=remote,dirty=dirty,auth=auth)},
                         state["revision"],fail)

    def publish(self):
        before = self.call("Status")
        self.call(self.add,before["revision"])
        self.transfer("Push")
        self.assertEqual(self.git("--git-dir="+str(self.bare),"rev-parse","main"),self.git("rev-parse","HEAD"))
        self.git("clone","-q",str(self.bare),str(self.other))

    def advance(self):
        (self.other/self.file.name).write_text("été 🦀\n")
        self.git("-C",str(self.other),"add",".")
        self.git("-C",str(self.other),"-c","user.email=test@localhost","-c","user.name=Duo","commit","-qm","Other")
        self.git("-C",str(self.other),"push","-q","origin","main")

    def test_https_push_fetch_pull(self):
        self.publish()
        self.advance()
        state = self.transfer("Fetch")
        self.assertEqual(state["sync"]["remotes"][0]["behind"],1)
        self.assertEqual(self.file.read_bytes(),b"base\n")
        self.transfer("Pull",True,dirty=[self.file.name])
        self.assertEqual(self.file.read_bytes(),b"base\n")
        new = self.transfer("Pull")
        self.assertEqual(new["switched_paths"],[self.file.name])
        self.assertEqual(self.git("rev-parse","HEAD"), self.git("-C",str(self.other),"rev-parse","HEAD"))
        self.assertEqual(self.file.read_text(),"été 🦀\n")
        self.assertEqual(self.git("status","--porcelain"),b"")
        self.transfer("Pull")

    def test_https_divergence_and_stale_push(self):
        self.publish()
        self.advance()
        self.file.write_text("local")
        self.git("commit","-qam","local")
        before=self.git("rev-parse","HEAD")
        self.transfer("Push",True)
        self.transfer("Pull",True)
        self.transfer("Push",True)
        self.assertEqual(self.git("rev-parse","HEAD"),before)
        self.assertEqual(self.file.read_text(),"local")
        self.assertEqual(self.git("--git-dir="+str(self.bare),"rev-parse","main"), self.git("-C",str(self.other),"rev-parse","HEAD"))

    def test_https_disconnected_then_retry(self):
        before = self.call("Status")
        with fixture() as (_, url, _):
            closed = url + "/local.git"
        self.call(dict(AddRemote=dict(name="offline",url=closed)),before["revision"])
        state=self.call({"Remotes":"Fetch"})
        self.transfer("Fetch",True,state=state)
        self.assertEqual(self.git("status","--porcelain"),b"")
        self.git("remote","set-url","offline",self.url+"/local.git")
        self.transfer("Push")
        self.assertEqual(self.git("--git-dir="+str(self.bare),"rev-parse","main"),self.git("rev-parse","HEAD"))

    def test_https_destination_not_leaked_or_rewritten(self):
        self.git("remote","add","origin","https://user:example-secret@host.invalid/repo.git")
        state=self.call({"Remotes":"Push"})
        self.assertNotIn("example-secret",repr(state))
        self.assertIsNone(state["sync"]["remotes"][0]["url"])
        self.transfer("Push",True,state=state)
        self.git("remote","set-url","origin",self.url+"/local.git")
        self.git("config","url.file:///not-a-repository.insteadOf","duogit://")
        self.transfer("Push",True)
        self.assertFalse((self.bare/"refs/heads/main").exists())

    def test_https_rejections_and_recovery(self):
        before = self.call("Status")
        for url in ("file:///tmp/x","ssh://host/foo","http://127.0.0.1/repo","https://user:pass@host/foo","https://host/foo?token=hidden"):
            self.call(dict(AddRemote=dict(name="bad",url=url)),before["revision"],True)
        state=self.call(self.add,before["revision"])
        del self.env["ZED_DUO_TEST_CERT"]
        self.transfer("Push",True)
        self.env["ZED_DUO_TEST_CERT"]=self.cert
        reason=self.transfer("Push",True,auth="user:wrong")
        self.assertNotIn("wrong",reason)
        self.git("remote","set-url","origin",self.url+"/ssh.git")
        self.transfer("Push",True,state=state)
        self.assertFalse((self.bare/"refs/heads/main").exists())
        self.git("remote","set-url","origin",self.url+"/local.git")
        self.transfer("Push")


if __name__=="__main__":
    with fixture() as (_, url, cert):
        env = dict(os.environ, ZED_DUO_TEST_CERT=cert, SIMCTL_CHILD_ZED_DUO_TEST_CERT=cert,
                   SIMCTL_CHILD_ZED_DUO_TEST_GIT=url)
        if sys.argv[1:] == ["--clone"]:
            env["ZED_DUO_TEST_GIT"]=url
            sys.exit(subprocess.call(["cargo","test","--locked","-p","zed_ios","--bin","zed_ios",
                                     "--","--include-ignored","--test-threads=1"],env=env,cwd="zed"))
        with stream_fixture() as port:
            env["SIMCTL_CHILD_ZED_DUO_TEST_AGENT"]=str(port)
            sys.exit(subprocess.call(["./qa.sh"],env=env))
