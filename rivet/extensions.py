"""Local signed MCP packages. The signer trust file belongs to the user."""

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Literal

from pydantic import Field

from .config import HOME, Preferences, Server, Strict
from .gateway import Failure


class Package(Strict):
    id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,48}$")
    version: str = Field(pattern=r"^[a-zA-Z0-9_.-]{1,48}$")
    publisher: str = Field(pattern=r"^[a-zA-Z0-9_@.-]{1,96}$")
    protocol: Literal[1]
    runtime: Literal["linux-python3"]
    permission: Literal["external"]
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    tools: list[str]
    resources: list[str] = []
    network: Literal[False]


def verified(manifest: Path, home: Path) -> tuple[Package, bytes]:
    raw = manifest.read_bytes()
    meta = Package.model_validate_json(raw)
    if not sys.platform.startswith("linux"):
        raise Failure("Package requires Linux")
    signer = home / "allowed_signers"
    sig = Path(str(manifest) + ".sig")
    if not signer.is_file() or not sig.is_file():
        raise Failure("Missing allowed_signers or detached manifest signature")
    result = subprocess.run(
        [
            "/usr/bin/ssh-keygen",
            "-Y",
            "verify",
            "-f",
            str(signer),
            "-I",
            meta.publisher,
            "-n",
            "rivet-mcp",
            "-s",
            str(sig),
        ],
        input=raw,
        capture_output=True,
        timeout=10,
    )
    if result.returncode:
        raise Failure("Untrusted extension signature")
    script = manifest.with_name("server.py").read_bytes()
    if len(script) > 1048576 or hashlib.sha256(script).hexdigest() != meta.sha256:
        raise Failure("Package integrity mismatch")
    compile(script, "server.py", "exec", dont_inherit=True)
    return meta, script


def manage(action: str, value: str) -> None:
    prefs_file = HOME / "runtime.json"
    prefs = (
        Preferences.model_validate_json(prefs_file.read_text())
        if prefs_file.exists()
        else Preferences()
    )
    root = HOME / "extensions"
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    history = root / "history.jsonl"
    if action == "history":
        if history.exists():
            print(history.read_text())
        return
    if action == "install":
        manifest = Path(value).resolve(strict=True)
        meta, content = verified(manifest, HOME)
        name = meta.id
        dest = root / (meta.sha256 + ".py")
        if not dest.exists():
            with os.fdopen(
                os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb"
            ) as f:
                f.write(content)
        if dest.is_symlink() or dest.read_bytes() != content:
            raise Failure("Unexpected package file")
        server = Server(
            script=str(dest),
            sha256=meta.sha256,
            publisher=meta.publisher,
            version=meta.version,
            tools=meta.tools,
            resources=meta.resources,
            enabled=False,
        )
        previous = prefs.servers.get(name)
        if previous and previous.publisher != meta.publisher:
            raise Failure("Name owned by another server")
        prefs.servers[name] = server
    elif action in {"remove", "disable", "enable", "rollback"} and re.fullmatch(
        "[a-zA-Z0-9_-]{1,48}", value
    ):
        name = value
        previous = prefs.servers.get(name)
        if action == "rollback":
            records = [json.loads(x) for x in history.read_text().splitlines()]
            old = next(
                (
                    r["previous"]
                    for r in reversed(records)
                    if r["name"] == name
                    and r["action"] in {"install", "remove", "rollback"}
                    and r.get("previous")
                ),
                None,
            )
            if not old:
                raise Failure("No previous package")
            server = Server.model_validate(old)
            server.enabled = False
            prefs.servers[name] = server
        elif not previous:
            raise Failure("Unknown server")
        elif action == "remove":
            del prefs.servers[name]
        else:
            prefs.servers[name] = previous.model_copy(
                update={"enabled": action == "enable"}
            )
    else:
        raise Failure(
            "Use extension install, enable, disable, remove, rollback or history"
        )
    current = prefs.servers.get(name)
    with history.open("a") as out:
        print(
            json.dumps(
                dict(
                    action=action,
                    name=name,
                    source=value,
                    previous=previous.model_dump() if previous else None,
                    current=current.model_dump() if current else None,
                )
            ),
            file=out,
        )
    prefs.save()
    print(
        name,
        "enabled"
        if current and current.enabled
        else "disabled"
        if current
        else "removed",
    )
