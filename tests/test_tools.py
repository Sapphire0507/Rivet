import asyncio
import json
from pathlib import Path

import pytest

from rivet.config import load
from rivet.gateway import Data
from rivet.process import Command, run
from rivet.tools import Registry
from rivet.workspace import Root


@pytest.fixture
def reg(tmp_path: Path) -> Registry:
    return Registry(Root(tmp_path, load()), lambda *_: True)


async def test_files(reg: Registry) -> None:
    async def call(name: str, **args: object) -> Data:
        return await reg.dispatch(name, json.dumps(args))

    assert (await call("write_file", path="src/test", content="xx"))["ok"]
    assert not (await call("edit_file", path="src/test", old="x", new=""))["ok"]
    assert (await call("edit_file", path="src/test", old="xx", new="yes"))["ok"]
    assert (
        "src/test:1"
        in (await call("search_files", query="y.s", is_regex=True))["output"]
    )
    assert "src/test" in (await call("list_files", depth=2))["output"]
    assert (await call("move_file", path="src/test", destination="m"))["ok"]
    assert (await call("read_file", path="m"))["output"] == "yes"
    (reg.root.path / "m").write_text("user")
    assert not (await call("write_file", path="m", content="lost"))["ok"]
    assert reg.root.read("m") == "user"
    assert (await call("delete_file", path="m"))["ok"]


@pytest.mark.parametrize(
    "path",
    [
        "../out",
        "/etc/passwd",
        "x/../../y",
        ".git/config",
        ".env",
        "id_rsa",
        "a.key",
        "link",
        "link/n",
        "credentials.json",
    ],
)
async def test_escape(reg: Registry, path: str) -> None:
    (reg.root.path / "link").symlink_to(reg.root.path.parent)
    for tool in ("read_file", "write_file", "delete_file"):
        args = {"path": path}
        if tool == "write_file":
            args["content"] = "oops"
        assert not (await reg.dispatch(tool, json.dumps(args)))["ok"]


async def test_limits(reg: Registry) -> None:
    reg.root.cfg.tools.file_bytes = 2
    assert not (await reg.dispatch("write_file", '{"path":"a","content":"long"}'))["ok"]
    assert not (await reg.dispatch("read_file", "{}"))["ok"]
    reg.approve = lambda *_: False
    assert not (await reg.dispatch("run_command", '{"program":"true"}'))["ok"]
    reg.root.cfg.tools.output = 3
    result = await run(reg.root, Command(program="printf", args=["abcdef"]))
    assert result["truncated"] and result["stdout"] == "abc"
    assert (await run(reg.root, Command(program="sleep", args=["10"], timeout=1)))[
        "timeout"
    ]
    event = asyncio.Event()
    task = asyncio.create_task(
        run(reg.root, Command(program="yes"), lambda _: event.set())
    )
    await asyncio.wait_for(event.wait(), 3)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task


@pytest.mark.parametrize("marker", [" . ", " .", " .  "])
async def test_padded_root(reg: Registry, marker: str) -> None:
    reg.root.write("sample", "content")
    result = await reg.dispatch("list_files", json.dumps({"depth": 2, "path": marker}))
    assert result["ok"] and "sample" in result["output"]
    assert not (await reg.dispatch("list_files", '{"path":" ../ " }'))["ok"]


async def test_active_venv(reg: Registry, monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    directory = reg.root.path / ".venv"
    bin_dir = directory / "bin"
    bin_dir.mkdir(parents=True)
    (directory / "pyvenv.cfg").touch()
    (bin_dir / "python").symlink_to(sys.executable)
    tool = bin_dir / "pytest"
    tool.write_text("#!/bin/sh\nprintf '%s' \"$VIRTUAL_ENV|${GROQ_API_KEY-unset}\"\n")
    tool.chmod(0o700)
    monkeypatch.setenv("VIRTUAL_ENV", str(directory))
    monkeypatch.setenv("GROQ_API_KEY", "fixture")
    approved = []

    def approve(level: str, name: str, args: Data) -> bool:
        approved.append(args["program"])
        return True

    reg.approve = approve
    result = await reg.dispatch("run_command", '{"program":"pytest","args":["-q"]}')
    assert approved == [str(tool)]
    assert (
        result["ok"] and json.loads(result["output"])["stdout"] == f"{directory}|unset"
    )
