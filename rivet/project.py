from typing import Literal

from .config import Strict
from .gateway import Data
from .process import Command, run
from .tools import Empty, Registry
from .workspace import Root


class Git(Strict):
    action: Literal["status", "diff", "history"] = "status"


async def inspect_git(root: Root, action: str) -> Data:
    args = {
        "status": ["status", "--short"],
        "diff": ["diff", "--no-ext-diff", "--no-textconv", "HEAD", "--", "."],
        "history": ["log", "-8", "--oneline"],
    }[action]
    return await run(
        root,
        Command(
            program="/usr/bin/git",
            args=[
                "--no-pager",
                "-c",
                "core.fsmonitor=false",
                "-c",
                "core.hooksPath=/dev/null",
                *args,
            ],
        ),
    )


def project(root: Root) -> Data:
    manifests = {
        "pyproject.toml": ("Python", "python -m pytest"),
        "Cargo.toml": ("Rust", "cargo test"),
        "package.json": ("JavaScript", "npm test"),
        "go.mod": ("Go", "go test ./..."),
    }
    result: Data = {"manifests": {}, "tests": [], "frameworks": []}
    for path, _ in root.walk(depth=4):
        if path in manifests:
            result["manifests"][path] = manifests[path]
            text = root.read(path).lower()
            result["frameworks"].extend(
                x
                for x in ["django", "pytest", "fastapi", "react", "vue", "tokio"]
                if x in text
            )
        if "test" in path.lower() and not path.endswith("/"):
            result["tests"].append(path)
    return result


def install(reg: Registry) -> None:
    async def git(action: str) -> Data:
        return await inspect_git(reg.root, action)

    reg.add(
        "git_inspect",
        "Inspect Git status, diff or history, may include sensitive data",
        "command",
        Git,
        git,
    )
    reg.add(
        "project_info",
        "Detect manifests, frameworks, tests and suggested commands",
        "read",
        Empty,
        lambda: project(reg.root),
    )
