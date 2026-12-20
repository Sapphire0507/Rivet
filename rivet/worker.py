"""Single-worktree worker over an already authenticated SSH stdio channel."""

import os
import re
from pathlib import Path

from .config import load
from .gateway import Failure

ACTIONS = frozenset(
    {
        "home",
        "models",
        "ask",
        "run",
        "session",
        "files",
        "read",
        "stop",
        "approve",
        "revoke",
        "residency",
    }
)


def ssh_args(host: str) -> list[str]:
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.@-]{0,190}", host):
        raise Failure("Use a trusted SSH host alias")
    return [
        "/usr/bin/ssh",
        "-T",
        "-a",
        "-x",
        "-o",
        "BatchMode=yes",
        "-o",
        "StrictHostKeyChecking=yes",
        "-o",
        "ClearAllForwardings=yes",
        "-o",
        "ConnectTimeout=15",
        "-o",
        "ServerAliveInterval=20",
        "-o",
        "ServerAliveCountMax=3",
        "--",
        host,
        "rivet-worker",
    ]


async def serve(path: Path) -> None:
    from .desktop import Bridge
    from .workspace import Root

    if (
        not path.is_absolute()
        or path.is_symlink()
        or not os.access("/usr/bin/bwrap", os.X_OK)
    ):
        raise Failure("Worker requires a dedicated absolute directory and Bubblewrap")
    cfg = load(Path(__file__).with_name("default.toml"))
    root = Root(path, cfg)
    if root.path == Path.home() or root.path in Path.home().parents:
        raise Failure("Choose a dedicated worktree")
    cfg.providers = {"ollama": cfg.providers["ollama"]}
    cfg.models = {k: m for k, m in cfg.models.items() if m.provider == "ollama"}
    cfg.routing = {}
    cfg.security.isolation = "bubblewrap"
    cfg.security.modify = "ask"
    cfg.security.external = "deny"
    cfg.security.network = "deny"
    cfg.security.destructive = "deny"
    cfg.security.memory = "deny"
    cfg.tools.workspace_mib = 1024
    cfg.session.database = str(Path.home() / ".local/state/rivet/worker.sqlite")
    # Initialize without loading desktop preferences or credential providers.
    bridge = Bridge(worker_config=cfg, worker_root=root.path)
    await bridge.serve()
