"""One approved local stdio MCP exchange per isolated process."""

import asyncio
import json
import os
from pathlib import Path
from typing import Literal

from pydantic import Field

from .config import Strict
from .gateway import Data
from .privacy import redact
from .process import sandbox
from .tools import Registry
from .workspace import Denied


class Request(Strict):
    server: str
    action: Literal["inspect", "call", "read"] = "inspect"
    name: str | None = None
    arguments: Data = Field(default_factory=dict)


async def exchange(
    proc: asyncio.subprocess.Process,
    req: Request,
    tools: list[str],
    resources: list[str],
) -> Data:
    assert proc.stdin and proc.stdout
    seq = 0

    async def rpc(method: str, params: Data, notify: bool = False) -> Data:
        nonlocal seq
        seq += 1
        packet: Data = dict(jsonrpc="2.0", method=method, params=params)
        if not notify:
            packet["id"] = seq
        assert proc.stdin and proc.stdout
        proc.stdin.write(json.dumps(packet, allow_nan=False).encode() + b"\n")
        await proc.stdin.drain()
        if notify:
            return {}
        for _ in range(32):
            result = json.loads(await proc.stdout.readline())
            if not isinstance(result, dict) or result.get("jsonrpc") != "2.0":
                raise Denied("Invalid MCP response")
            if "id" not in result and "method" in result:
                continue
            if (
                result.get("id") != seq
                or "method" in result
                or not isinstance(result.get("result"), dict)
            ):
                raise Denied("MCP request failed or mismatched response")
            return dict(result["result"])
        raise Denied("Too many MCP notifications")

    hello = await rpc(
        "initialize",
        dict(
            protocolVersion="2025-06-18",
            capabilities={},
            clientInfo=dict(name="Rivet", version="1"),
        ),
    )
    caps = hello.get("capabilities")
    if hello.get("protocolVersion") not in {
        "2025-06-18",
        "2024-11-05",
        "2025-03-26",
        "2025-11-25",
    } or not isinstance(caps, dict):
        raise Denied("Unsupported MCP handshake")
    await rpc("notifications/initialized", {}, True)
    if req.action == "inspect":
        info: Data = dict(
            health="connected",
            version=hello["protocolVersion"],
            capabilities=list(caps),
        )
        for key, field, allowed in (
            ("tools", "name", tools),
            ("resources", "uri", resources),
        ):
            if key not in caps:
                continue
            listing = await rpc(key + "/list", {})
            info[key] = [
                dict(item, allowed=item.get(field) in allowed)
                for item in listing.get(key, [])[:50]
                if isinstance(item, dict)
            ]
            if listing.get("nextCursor"):
                info["partial"] = True
        return info
    if req.action == "call" and "tools" in caps and req.name in tools:
        data = await rpc("tools/call", dict(name=req.name, arguments=req.arguments))
        if data.get("isError") or not isinstance(data.get("content"), list):
            raise Denied("MCP tool failed")
        return data
    if req.action == "read" and "resources" in caps and req.name in resources:
        data = await rpc("resources/read", dict(uri=req.name))
        if not isinstance(data.get("contents"), list):
            raise Denied("Invalid MCP resource")
        return data
    raise Denied("MCP capability unavailable or outside allowlist")


def install(reg: Registry) -> None:
    cfg = reg.root.cfg
    if not cfg.mcp:
        return

    async def request(**kw: object) -> Data:
        req = Request.model_validate(kw)
        srv = cfg.mcp.get(req.server)
        if not srv or not srv.enabled:
            raise Denied("Unknown or disabled MCP server")
        if (
            req.action == "call"
            and req.name not in srv.tools
            or req.action == "read"
            and req.name not in srv.resources
        ):
            raise Denied("Not in MCP allowlist")
        raw = req.model_dump_json()
        if len(raw) > 16384 or raw != redact(raw, cfg):
            raise Denied("Unsafe or oversized MCP input")
        script = Path(srv.script)
        if not script.is_absolute() or not script.is_file() or script.is_symlink():
            raise Denied("Expected trusted absolute MCP script path")
        import hashlib
        from tempfile import TemporaryDirectory

        from .process import quotas

        token = os.getenv(srv.auth_env, "") if srv.auth_env else ""
        if srv.auth_env and not token:
            raise Denied("Missing MCP credential")
        # Use an explicit minimal environment so credentials never enter argv.
        env = {"PATH": "/usr/bin:/bin"}
        args = sandbox()
        if token:
            args.remove("--clearenv")
            env["RIVET_MCP_TOKEN"] = token
        with TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / "server.py"
            with script.open("rb") as source:
                content = source.read(1048577)
            if len(content) > 1048576 or (
                srv.sha256 and hashlib.sha256(content).hexdigest() != srv.sha256
            ):
                raise Denied("MCP script integrity check failed")
            snapshot.write_bytes(content)
            proc = await asyncio.create_subprocess_exec(
                *args,
                "--ro-bind",
                str(snapshot),
                "/server.py",
                "--chdir",
                "/tmp",
                "--",
                *quotas(cfg.tools),
                "/usr/bin/python3",
                "-IBu",
                "/server.py",
                env=env,
                cwd="/",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
                limit=131072,
            )
            try:
                async with asyncio.timeout(min(15, cfg.tools.seconds)):
                    data = await exchange(proc, req, srv.tools, srv.resources)
                    return dict(untrusted_mcp=data)
            except Denied:
                raise
            except (
                ValueError,
                TypeError,
                RecursionError,
                TimeoutError,
                OSError,
            ) as exc:
                raise Denied("MCP exchange failed: " + type(exc).__name__) from None
            finally:
                if proc.returncode is None:
                    try:
                        proc.kill()
                    except ProcessLookupError:
                        pass
                if proc.stdin:
                    proc.stdin.close()
                if proc.stdout:
                    while await proc.stdout.read(16384):
                        pass
                await proc.wait()

    reg.add(
        "mcp_request",
        "Inspect approved local MCP capabilities, call allowed tools or read allowed URIs. Servers: "
        + ", ".join(k for k, v in cfg.mcp.items() if v.enabled),
        "external",
        Request,
        request,
    )
