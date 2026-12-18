import subprocess
from pathlib import Path

from test_agent import Script, agent, calls

from rivet.gateway import Reply
from rivet.project import inspect_git, project


async def test_verify(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    a = agent(
        tmp_path,
        Script(
            calls(("run_command", '{"program":"false","verify":true}')),
            Reply("done"),
            calls(("run_command", '{"program":"true","verify":true}')),
            Reply("fixed"),
        ),
    )
    a.state.task = "Run tests and correct failures"
    root = a.tools.root
    root.write("pyproject.toml", "pytest")
    assert "pytest" in project(root)["frameworks"]
    assert "pyproject.toml" in (await inspect_git(root, "status"))["stdout"]
    assert await a.run() == "fixed"
    assert a.state.status == "checks_passed"
    assert [c["status"] for c in a.state.checks] == [1, 0]
