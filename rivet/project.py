from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .memory import Store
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
        "status": ["status", "--short", "--untracked-files=normal", "--", "."],
        "staged": ["diff", "--cached", "--no-ext-diff", "--no-textconv", "--", "."],
        "unstaged": ["diff", "--no-ext-diff", "--no-textconv", "--", "."],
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


async def restore_index(
    store: "Store", path: str, confirmed: str | None = None
) -> Data:
    import difflib
    import fcntl
    import hashlib

    from .gateway import Failure
    from .journal import Journal
    from .privacy import redact

    root = store.root
    root.parts(path)
    if root.cfg.workspace.read_only or "deny" in {
        root.cfg.security.modify,
        root.cfg.security.destructive,
        root.cfg.security.command,
        root.cfg.security.network,
    }:
        raise Failure("Restore blocked by workspace policy")
    with root.directory() as fd:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Failure("Workspace busy") from None
        current = root.read(path)
        result = await run(
            root,
            Command(
                program="/usr/bin/git",
                args=[
                    "--no-pager",
                    "-c",
                    "core.fsmonitor=false",
                    "cat-file",
                    "blob",
                    ":./" + path,
                ],
            ),
        )
        original = str(result["stdout"])
        if (
            result["status"]
            or result["truncated"]
            or result["timeout"]
            or "\ufffd" in original
            or "\x00" in original
            or "PRIVATE KEY-----" in original
        ):
            raise Failure("A complete tracked text file is required")
        if current == original:
            raise Failure("No unstaged content changes")
        if any(redact(x, root.cfg) != x for x in [current, original]):
            raise Failure("Cannot restore masked files")
        if len(current) + len(original) > 60000:
            raise Failure("Too large for safe review")
        digest = hashlib.sha256(
            "\0".join((store.key, path, current, original)).encode()
        ).hexdigest()
        if confirmed is not None:
            if confirmed != digest:
                raise Failure("File or index changed. Review again.")
            journal = Journal(store, "manual-restore")
            key = journal.begin({path: current}, {path: original})
            root.write(path, original, current)
            journal.finish(key, "committed")
            return {"restored": path}
        diff = "".join(
            difflib.unified_diff(
                current.splitlines(True),
                original.splitlines(True),
                fromfile="working/" + path,
                tofile="index/" + path,
            )
        )
        return dict(path=path, digest=digest, diff=diff)
