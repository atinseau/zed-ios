import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import asyncssh
from mac_login import start
from import_hosts import profiles

class Tests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)/"project"
        self.root.mkdir()
        self.client=asyncssh.generate_private_key("ssh-ed25519")
        self.host=asyncssh.generate_private_key("ssh-ed25519")
        self.server=await start(self.root,self.client.convert_to_public(),self.host)
        self.addAsyncCleanup(self.server.wait_closed)
        self.addCleanup(self.server.close)
        self.conn=await self.connect(self.client)
        self.addAsyncCleanup(self.conn.wait_closed)
        self.addCleanup(self.conn.close)

    def connect(self,key):
        return asyncssh.connect("127.0.0.1", self.server.get_port(), username="duo",
            known_hosts=([self.host.convert_to_public()],[],[]), client_keys=[key],
            config=None,agent_path=None)

    async def test_unrelated_key(self):
        with self.assertRaises(asyncssh.PermissionDenied):
            await self.connect(asyncssh.generate_private_key("ssh-ed25519"))

    async def test_no_exec(self):
        with self.assertRaises(asyncssh.ChannelOpenError):
            await self.conn.run("true",timeout=3)

    async def test_isolation(self):
        outside=self.root.parent/"outside"
        outside.write_text("external")
        (self.root/"symbolic").symlink_to(outside)
        os.link(outside,self.root/"hardlink")
        async with self.conn.start_sftp_client() as sftp:
            for name in ("../outside","symbolic","hardlink"):
                with self.assertRaises(asyncssh.SFTPError):
                    await sftp.open(name,"r")
            with self.assertRaises(asyncssh.SFTPError):
                await sftp.symlink("file","new-link")
            async with sftp.open("main.rs","w") as f:
                await f.write("é 🦀")
            self.assertEqual((self.root/"main.rs").read_text(),"é 🦀")
            self.assertEqual(outside.read_text(),"external")

class ImportTests(unittest.TestCase):
    def test_metadata(self):
        with TemporaryDirectory() as home:
            folder=Path(home)
            (folder/".ssh").mkdir()
            (folder/".ssh/config").write_text(
                "Host dev dev2\n HostName example.test\n User bob\n Port 2222\n IdentityFile never-export\n"
                "Host *\n ProxyCommand never-execute\n")
            zed=folder/".config/zed"
            zed.mkdir(parents=True)
            (zed/"settings.json").write_text(
                '{// comment\n ssh_connections:[{host:"dev",projects:[{paths:["/code"]}]}]}')
            data=profiles(folder)
            self.assertEqual(len(data),3)
            self.assertEqual(data[-1],dict(label="dev",host="example.test",user="bob",port=2222,root="/code"))
            self.assertNotIn("never",str(data))

if __name__=="__main__":
    unittest.main()
