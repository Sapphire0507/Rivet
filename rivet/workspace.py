import fnmatch
import os
import secrets
import stat
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import regex

from .config import Settings


class Denied(ValueError):
    pass


BLOCK = {
    "credentials",
    "credentials.json",
    "secrets",
    "secrets.json",
    "id_rsa",
    "id_ed25519",
    "id_dsa",
    "id_ecdsa",
    "passwd",
    "shadow",
    "authorized_keys",
    "venv",
    "env",
    "proc",
    "dev",
    "sys",
}
FLAGS = os.O_DIRECTORY | os.O_NOFOLLOW


class Root:
    def __init__(self, path: Path, cfg: Settings):
        self.path = path.resolve(strict=True)
        self.cfg = cfg
        self.identity = self.path.stat()
        if self.path == Path("/") or not self.path.is_dir():
            raise Denied("invalid workspace")

    def parts(self, path: str) -> list[str]:
        parts = path.split("/")
        for p in parts:
            name = p.lower()
            if (
                not p
                or p.startswith(".")
                or not p.isprintable()
                or name in BLOCK
                or p in self.cfg.workspace.exclude
                or name.endswith(
                    (
                        ".key",
                        ".pem",
                        ".p12",
                        ".pfx",
                        ".env",
                        ".sqlite",
                        ".db",
                        ".kdbx",
                        ".jks",
                    )
                )
                or name.startswith(
                    ("id_rsa", "id_ed25519", "secret", "credentials", "service-account")
                )
            ):
                raise Denied("restricted path")
        return parts

    @contextmanager
    def directory(self, path: str = ".", create: bool = False) -> Iterator[int]:
        fd = os.open(self.path, FLAGS)
        try:
            if not os.path.samestat(os.fstat(fd), self.identity):
                raise Denied("workspace changed")
            for p in [] if path == "." else self.parts(path):
                if create:
                    try:
                        os.mkdir(p, 0o700, dir_fd=fd)
                    except FileExistsError:
                        pass
                child = os.open(p, FLAGS, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd
        finally:
            os.close(fd)

    def split(self, path: str) -> tuple[str, str]:
        *dirs, name = self.parts(path)
        return "/".join(dirs) or ".", name

    def check(self, fd: int, name: str) -> os.stat_result:
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise Denied("unsafe file")
        if info.st_size > self.cfg.tools.file_bytes:
            raise Denied("file too large")
        return info

    def read(self, path: str) -> str:
        parent, name = self.split(path)
        with self.directory(parent) as fd:
            info = self.check(fd, name)
            with os.fdopen(
                os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd),
                "rb",
            ) as f:
                if not os.path.samestat(info, os.fstat(f.fileno())):
                    raise Denied("file changed")
                data = f.read(self.cfg.tools.file_bytes + 1)
            if (
                len(data) > self.cfg.tools.file_bytes
                or b"\0" in data
                or b"PRIVATE KEY-----" in data
            ):
                raise Denied("restricted content")
            return data.decode()

    def write(self, path: str, content: str, expected: str | None = None) -> str:
        data = content.encode()
        if len(data) > self.cfg.tools.file_bytes:
            raise Denied("file too large")
        parent, name = self.split(path)
        with self.directory(parent, True) as fd:
            try:
                before = self.check(fd, name)
            except FileNotFoundError:
                before = None
            if before and (expected is None or self.read(path) != expected):
                raise Denied("read current file before overwriting")
            if not before and expected is not None:
                raise Denied("missing original")
            tmp = ".rivet-" + secrets.token_hex(12)
            with os.fdopen(
                os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd),
                "wb",
            ) as out:
                try:
                    out.write(data)
                    out.flush()
                    if before:
                        os.fchmod(out.fileno(), before.st_mode & 0o777)
                        if (
                            self.check(fd, name) != before
                            or self.read(path) != expected
                        ):
                            raise Denied("concurrent edit")
                        os.replace(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
                    else:
                        os.link(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
                finally:
                    try:
                        os.unlink(tmp, dir_fd=fd)
                    except FileNotFoundError:
                        pass
        return f"{path}: {len(data)} bytes"

    def rollback_creation(self, path: str, expected: str) -> None:
        parent, name = self.split(path)
        with self.directory(parent) as fd:
            before = self.check(fd, name)
            if self.read(path) != expected or self.check(fd, name) != before:
                raise Denied("Concurrent edit during rollback")
            os.unlink(name, dir_fd=fd)

    def change(self, path: str, destination: str | None) -> str:
        parent, name = self.split(path)
        with self.directory(parent) as fd:
            self.check(fd, name)
            if destination:
                target, new = self.split(destination)
                with self.directory(target) as other:
                    os.link(
                        name,
                        new,
                        src_dir_fd=fd,
                        dst_dir_fd=other,
                        follow_symlinks=False,
                    )
            os.unlink(name, dir_fd=fd)
        return "moved" if destination else "deleted"

    def walk(
        self, path: str = ".", depth: int = 6
    ) -> Iterator[tuple[str, os.stat_result]]:
        deadline = time.monotonic() + 5
        remaining = 5000

        def visit(folder: str, level: int) -> Iterator[tuple[str, os.stat_result]]:
            nonlocal remaining
            with self.directory(folder) as fd, os.scandir(fd) as entries:
                for item in entries:
                    remaining -= 1
                    if remaining < 0 or time.monotonic() > deadline:
                        raise Denied("narrow directory search")
                    try:
                        self.parts(item.name)
                    except Denied:
                        continue
                    full = item.name if folder == "." else folder + "/" + item.name
                    info = item.stat(follow_symlinks=False)
                    if stat.S_ISDIR(info.st_mode):
                        yield full + "/", info
                        if level > 1:
                            yield from visit(full, level - 1)
                    elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                        yield full, info

        yield from visit(path, depth)

    def search(
        self, query: str, path: str = ".", pattern: str = "*", is_regex: bool = False
    ) -> list[str]:
        match = regex.compile(query if is_regex else regex.escape(query))
        found = []
        for file, _ in self.walk(path, 16):
            if file.endswith("/") or not fnmatch.fnmatch(file, pattern):
                continue
            try:
                text = self.read(file)
            except (UnicodeError, Denied):
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if match.search(line, timeout=0.05):
                    found.append(f"{file}:{i}: {line[:500]}")
                    if len(found) >= self.cfg.tools.results:
                        return found
        return found
