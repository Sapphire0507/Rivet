import hashlib
import json
import os
import shutil
import subprocess
import sys

import pytest

from rivet.config import load
from rivet.drafts import assemble, checkpoint, resume_prompt
from rivet.gateway import Failure
from rivet.memory import Store
from rivet.worker import ssh_args
from rivet.workspace import Root


def test_prefix():
    prefix = "def first():\n    return " + repr("c" * 200) + "\n\n"
    part = checkpoint(prefix + "def second():\n    return (", "mod.py", "job")
    assert "second" in resume_prompt(part)
    with pytest.raises(Failure):
        assemble(part, "def third(): pass")
    assert assemble(part, "def second(): pass").startswith(prefix)
    part["prefix"] = "other"
    with pytest.raises(Failure):
        resume_prompt(part)


async def test_limits(tmp_path):
    from rivet.process import Command, run

    cfg = load()
    cfg.tools.file_mib = 1
    result = await run(
        Root(tmp_path, cfg),
        Command(
            program=sys.executable,
            args=["-c", "open('out','wb').write(bytes(2000000))"],
        ),
    )
    assert result["status"] != 0 and (tmp_path / "out").stat().st_size <= 1048576


async def test_read_only(tmp_path):
    from rivet.tools import Registry

    cfg = load()
    cfg.workspace.read_only = True
    reg = Registry(Root(tmp_path, cfg), lambda *_: True)
    assert not (
        await reg.dispatch("write_file", json.dumps(dict(path="bad", content="text")))
    )["ok"]
    assert not (tmp_path / "bad").exists()


async def test_checked_restore(tmp_path):
    from rivet.project import restore_index

    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True)

    git("init", "-q")
    path = tmp_path / "a.txt"
    path.write_text("first")
    git("add", "a.txt")
    path.write_text("second")
    db = Store(tmp_path / "db", Root(tmp_path, load()))
    try:
        preview = await restore_index(db, "a.txt")
        path.write_text("third")
        with pytest.raises(Failure):
            await restore_index(db, "a.txt", preview["digest"])
        preview = await restore_index(db, "a.txt")
        await restore_index(db, "a.txt", preview["digest"])
        assert path.read_text() == "first"
    finally:
        db.db.close()


@pytest.mark.skipif(not shutil.which("bwrap"), reason="requires Bubblewrap")
def test_headless(tmp_path):
    worktree = tmp_path / "worktree"
    worktree.mkdir()
    assert "StrictHostKeyChecking=yes" in ssh_args("worker")
    with pytest.raises(Failure):
        ssh_args("-o shell")
    p = subprocess.Popen(
        [sys.executable, "-m", "rivet", "worker", str(worktree)],
        env={"HOME": str(tmp_path / "home"), "PATH": os.environ["PATH"]},
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        for action in ("home", "open", "key", "run"):
            print(
                json.dumps(dict(action=action, protocol=1, request=action)),
                file=p.stdin,
                flush=True,
            )
            resp = json.loads(p.stdout.readline())
            assert resp["kind"] == ("result" if action == "home" else "error")
            if action == "home":
                assert resp["data"]["policy"]["isolation"] == "bubblewrap"
    finally:
        p.stdin.close()
        assert p.wait(timeout=10) == 0


def test_signed_package(tmp_path):
    from rivet.extensions import verified

    if not shutil.which("ssh-keygen"):
        pytest.skip("OpenSSH unavailable")
    script = tmp_path / "server.py"
    script.write_text("pass")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            dict(
                id="demo",
                publisher="demo",
                version="1",
                runtime="linux-python3",
                permission="external",
                tools=[],
                protocol=1,
                network=False,
                sha256=hashlib.sha256(script.read_bytes()).hexdigest(),
            )
        )
    )

    def keygen(*args):
        subprocess.run(["ssh-keygen", "-q", *args], check=True, cwd=tmp_path)

    keygen("-t", "ed25519", "-N", "", "-f", "temporary")
    (tmp_path / "allowed_signers").write_text(
        "demo " + (tmp_path / "temporary.pub").read_text()
    )
    keygen("-Y", "sign", "-f", "temporary", "-n", "rivet-mcp", "manifest.json")
    assert verified(manifest, tmp_path)[1] == b"pass"
    script.write_text("modified")
    with pytest.raises(Failure):
        verified(manifest, tmp_path)
    manifest.write_text(manifest.read_text().replace('"1"', '"2"'))
    with pytest.raises(Failure):
        verified(manifest, tmp_path)
