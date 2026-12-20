import json
import sqlite3
import zipfile

import httpx
import pytest

from rivet.config import load
from rivet.drafts import Repair
from rivet.gateway import Failure, Gateway
from rivet.journal import Journal
from rivet.memory import Store
from rivet.native import transcript
from rivet.support import bundle
from rivet.tools import Registry
from rivet.workspace import Root


def test_migration_and_recovery(tmp_path):
    path = tmp_path / "state.db"
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE legacy(x)")
    db.close()
    store = Store(path, Root(tmp_path, load()))
    try:
        assert store.db.execute("pragma user_version").fetchone() == (1,)
        (backup,) = tmp_path.glob("state.db.pre-v1-*")
        old = sqlite3.connect(backup)
        assert old.execute("select * from legacy").fetchall() == []
        old.close()
        journal = Journal(store, "s")
        key = journal.begin({"one": "old"}, {"one": "new", "two": "created"})
        (tmp_path / "one").write_text("conflict")
        (tmp_path / "two").write_text("created")
        with pytest.raises(Failure):
            journal.resolve(key, True)
        assert (tmp_path / "two").exists()
        (tmp_path / "one").write_text("new")
        journal.resolve(key, True)
        assert (
            not journal.pending()
            and (tmp_path / "one").read_text() == "old"
            and not (tmp_path / "two").exists()
        )
    finally:
        store.db.close()


def test_repair():
    text = "x=1\n" * 15 + "if True\n    pass\n" + "y=2\n" * 12
    p = Repair.locate("a.py", text)
    assert p and p.apply(p.fragment.replace("if True", "if True:")) == text.replace(
        "if True", "if True:"
    )
    with pytest.raises(Failure):
        p.apply("")
    assert not Repair.locate("a.py", "x=1")


def test_bundle(tmp_path):
    cfg = load()
    cfg.session.database = str(tmp_path / "unavailable")
    cfg.providers["ollama"]._saved_key = "secret-token"
    path = tmp_path / "report.zip"
    bundle(path, cfg)
    with zipfile.ZipFile(path) as z:
        assert z.namelist() == ["diagnostics.json"]
        assert b"secret-token" not in z.read("diagnostics.json")
    with pytest.raises(FileExistsError):
        bundle(path, cfg)


async def test_native_stream(tmp_path):
    cfg = load()
    profile = cfg.models["smoke"].model_copy(update={"ollama_protocol": "native"})
    reg = Registry(Root(tmp_path, cfg), lambda *_: False)
    chunks = []

    def handler(req):
        body = json.loads(req.content)
        assert body["stream"] and body["tools"] and "format" not in body
        return httpx.Response(
            200, text="\n".join(json.dumps(packet) for packet in chunks)
        )

    gw = Gateway(cfg.providers["ollama"], profile, httpx.MockTransport(handler))

    def part(idx, name, args):
        return dict(
            message=dict(
                role="assistant",
                content="",
                tool_calls=[dict(index=idx, function=dict(name=name, arguments=args))],
            ),
            done=False,
        )

    tools = reg.schemas({"read_file"})
    chunks.append(part(0, "read_file", '{"path":'))
    with pytest.raises(Failure):
        await gw.chat([], tools)
    chunks.extend(
        [
            part(0, "", '"a"}'),
            part(1, "read_file", {"path": "b"}),
            dict(done=True, message=dict(role="assistant", content="")),
        ]
    )
    reply = await gw.chat([], tools)
    assert [json.loads(c["function"]["arguments"])["path"] for c in reply.calls] == [
        "a",
        "b",
    ]
    wire = transcript(
        [
            reply.message(),
            dict(role="tool", tool_call_id=reply.calls[1]["id"], content="file"),
        ]
    )
    assert wire[1]["tool_name"] == "read_file"
    chunks[-1]["done_reason"] = "length"
    with pytest.raises(Failure, match="incomplete"):
        await gw.chat([], tools)
    chunks[:] = [
        part(0, "write_file", {}),
        dict(done=True, message=dict(role="assistant", content="")),
    ]
    with pytest.raises(Failure):
        await gw.chat([], tools)


async def test_native_invalid_second_call_never_commits_first(tmp_path):
    from rivet.agent import State
    from rivet.runtime import Runtime

    cfg = load()
    cfg.models["smoke"].ollama_protocol = "native"
    cfg.agent.iterations = 1
    store = Store(tmp_path / ".trial", Root(tmp_path, cfg))
    seen = []

    def handler(req):
        return httpx.Response(
            200,
            json=dict(
                done=True,
                message=dict(
                    role="assistant",
                    content="",
                    tool_calls=[
                        dict(
                            function=dict(
                                name="write_file",
                                arguments={"path": "a.txt", "content": "ok"},
                            )
                        ),
                        dict(
                            function=dict(
                                name="write_file", arguments={"path": "b.txt"}
                            )
                        ),
                    ],
                ),
            ),
        )

    try:
        client = Gateway(
            cfg.providers["ollama"], cfg.models["smoke"], httpx.MockTransport(handler)
        )
        state = State("Create a.txt containing hello", "smoke")
        with pytest.raises(Failure):
            await Runtime(
                store,
                lambda _: client,
                lambda *args: not seen.append(args),
                lambda _: None,
            ).run(state)
        assert not seen and not (tmp_path / "a.txt").exists()
    finally:
        store.db.close()


def test_crash_mid_batch(tmp_path):
    import subprocess
    import sys

    program = """
import os,sys
from pathlib import Path
from rivet.config import load
from rivet.journal import Journal
from rivet.tools import Registry
from rivet.memory import Store
from rivet.workspace import Root
p=Path(sys.argv[1])
store=Store(p/"db",Root(p,load()))
reg=Registry(store.root,lambda *_:True)
reg.journal=Journal(store,"test")
save=reg._save
def crash(path,content):
    save(path,content)
    os._exit(73)
reg._save=crash
reg.batch_write([{"path":"a.txt","content":"one"},{"path":"b.txt","content":"two"}])
"""
    assert (
        subprocess.run(
            [sys.executable, "-c", program, str(tmp_path)], timeout=30
        ).returncode
        == 73
    )
    store = Store(tmp_path / "db", Root(tmp_path, load()))
    try:
        journal = Journal(store, "test")
        (op,) = journal.pending()
        assert (tmp_path / "a.txt").is_file() and not (tmp_path / "b.txt").exists()
        journal.resolve(op["id"], True)
        assert not (tmp_path / "a.txt").exists()
    finally:
        store.db.close()
