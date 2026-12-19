import asyncio
import os
import shlex
import shutil
import signal
from collections.abc import Callable
from pathlib import Path

from pydantic import PositiveInt

from .config import Strict
from .workspace import Denied, Root


class Command(Strict):
    program: str
    args: list[str] = []
    cwd: str = "."
    timeout: PositiveInt | None = None
    env: list[str] = []
    verify: bool = False


def normalize_args(program: str, args: list[str]) -> list[str]:
    """Repair a duplicated mkdir invocation before displaying the approval."""
    if Path(program).name != "mkdir" or len(args) != 1:
        return args
    raw = args[0]
    words = raw.split(maxsplit=1)
    if len(words) != 2 or words[0] not in {program, "mkdir"}:
        return args
    if not words[1].startswith("-"):
        return args
    if any(c in raw for c in ";&|<>$`\r\n"):
        raise ValueError("Use separate mkdir arguments without shell operators")
    parts = shlex.split(raw)
    if len(parts) < 3 or parts[1] not in {"-p", "--parents"}:
        raise ValueError("Supply mkdir flags and paths as separate arguments")
    return parts[1:]


def command_environment() -> dict[str, str]:
    """Honor an explicitly activated Python environment without inheriting shell secrets."""
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin"}
    active = os.environ.get("VIRTUAL_ENV")
    if active and os.pathsep not in active:
        directory = Path(active)
        if (
            directory.is_absolute()
            and (directory / "pyvenv.cfg").is_file()
            and (directory / "bin/python").is_file()
        ):
            env["VIRTUAL_ENV"] = active
            env["PATH"] = str(directory / "bin") + os.pathsep + env["PATH"]
    return env


def resolve_program(program: str) -> str:
    if "/" in program:
        return program
    path = command_environment()["PATH"]
    return (
        shutil.which(program, path=path)
        or (shutil.which("python3", path=path) if program == "python" else None)
        or program
    )


def sandbox() -> list[str]:
    if not os.access("/usr/bin/bwrap", os.X_OK):
        raise Denied("Bubblewrap unavailable. Refusing host fallback.")
    return [
        "/usr/bin/bwrap",
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
        "--cap-drop",
        "ALL",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/bin",
        "/bin",
        "--symlink",
        "usr/lib",
        "/lib",
        "--symlink",
        "usr/lib64",
        "/lib64",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
        "--clearenv",
        "--setenv",
        "PATH",
        "/usr/bin:/bin",
        "--setenv",
        "HOME",
        "/tmp",
        "--setenv",
        "PYTHONDONTWRITEBYTECODE",
        "1",
    ]


async def run(
    root: Root,
    c: Command,
    stream: Callable[[str], None] | None = None,
    *,
    isolated: bool = False,
) -> dict[str, object]:
    isolated = isolated or root.cfg.security.isolation == "bubblewrap"
    limits = root.cfg.tools
    if set(c.env) - {"LANG", "TERM", "TZ"}:
        raise ValueError("restricted environment")
    env = command_environment()
    env.update({k: os.environ[k] for k in c.env if k in os.environ})
    with root.directory(c.cwd) as fd:
        prefix = (
            sandbox() + ["--bind", ".", "/work", "--chdir", "/work", "--"]
            if isolated
            else []
        )
        proc = await asyncio.create_subprocess_exec(
            *prefix,
            c.program,
            *c.args,
            cwd=f"/proc/self/fd/{fd}",
            close_fds=True,
            env=env,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,
        )
    buffers = [bytearray(), bytearray()]
    truncated = False

    async def drain(pipe: asyncio.StreamReader | None, buf: bytearray) -> None:
        nonlocal truncated
        if pipe is None:
            raise RuntimeError("missing pipe")
        while data := await pipe.read(8192):
            keep = data[: limits.output - len(buf)]
            buf.extend(keep)
            if stream and keep:
                stream(keep.decode(errors="replace"))
            truncated |= len(keep) < len(data)

    tasks = [
        asyncio.create_task(drain(proc.stdout, buffers[0])),
        asyncio.create_task(drain(proc.stderr, buffers[1])),
        asyncio.create_task(proc.wait()),
    ]
    timed = False
    try:
        _, pending = await asyncio.wait(
            tasks, timeout=min(c.timeout or limits.seconds, limits.seconds)
        )
        timed = bool(pending)
    finally:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        _, remaining = await asyncio.wait(tasks, timeout=2)
        for task in remaining:
            task.cancel()
        if remaining:
            await asyncio.gather(*tasks, return_exceptions=True)
            raise TimeoutError("subprocess pipes did not close")
        await asyncio.gather(*tasks)
    return dict(
        pid=proc.pid,
        status=proc.returncode,
        timeout=timed,
        truncated=truncated,
        stdout=buffers[0].decode(errors="replace"),
        stderr=buffers[1].decode(errors="replace"),
    )
