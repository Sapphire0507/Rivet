"""Paired real Runtime trials on installed Ollama models, no generated commands."""

import argparse
import asyncio
import json
import tempfile
import time
from pathlib import Path

from rivet import config
from rivet.agent import State
from rivet.discovery import detected
from rivet.gateway import Failure, Gateway
from rivet.memory import Store
from rivet.runtime import Runtime
from rivet.workspace import Root

TASKS = {
    "pair": (
        "Create a.txt containing only alpha then b.txt containing only beta.",
        {"a.txt": "alpha", "b.txt": "beta"},
    ),
    "python": (
        "Create double.py defining only def double(x): return x * 2. No imports or examples.",
        {"double.py": "def double(x): return x * 2"},
    ),
    "lookup": (
        "Read seed.txt and create answer.txt containing only the value of the color field.",
        {"answer.txt": "amber"},
    ),
}


def matches(task, source, expected):
    if task != "python":
        return source.strip() == expected
    import ast

    try:
        return ast.dump(ast.parse(source)) == ast.dump(ast.parse(expected))
    except (SyntaxError, ValueError, RecursionError):
        return False


async def run(model, protocol, idx, task="pair", timeout=150):
    cfg = config.load(Path(config.__file__).with_name("default.toml"))
    profile = detected("ollama", model, {}, True)
    profile.ollama_protocol = protocol
    cfg.models["trial"] = profile
    cfg.agent.calls = cfg.agent.iterations = 4
    cfg.agent.depth = 0
    cfg.security.command = cfg.security.network = cfg.security.destructive = "deny"
    prompt, target = TASKS[task]
    with tempfile.TemporaryDirectory() as tmp:
        root = Root(Path(tmp), cfg)
        if task == "lookup":
            (root.path / "seed.txt").write_text("color=amber\nsize=large\n")
        store = Store(root.path / ".trial", root)

        def approve(level, name, args):
            return (
                level == "modify"
                and name in {"write_file", "batch_write"}
                and all(f["path"] in target for f in args.get("files", [args]))
            )

        s = State(
            prompt,
            "trial",
        )
        runtime = Runtime(
            store,
            lambda _: Gateway(cfg.providers["ollama"], profile),
            approve,
            lambda _: None,
        )
        error = ""
        start = time.monotonic()
        try:
            async with asyncio.timeout(timeout):
                await runtime.run(s)
        except (Failure, TimeoutError) as exc:
            error = type(exc).__name__ + " " + str(exc)[:100]
        finally:
            store.db.close()
        passed = not error and all(
            (root.path / p).is_file() and matches(task, root.read(p), v)
            for p, v in target.items()
        )
        return dict(
            model=model,
            task=task,
            protocol=protocol,
            pair=idx,
            seconds=round(time.monotonic() - start, 2),
            passed=passed,
            error=error,
            tools=s.calls,
            model_calls=s.iterations,
            tokens=sum(e.get("usage", {}).get("total_tokens", 0) for e in s.events),
            fallback=any(
                e.get("failure") in {"missing native call", "native protocol"}
                for e in s.events
            ),
            recovery_steps=sum(bool(e.get("recovery")) for e in s.events),
        )


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="+")
    parser.add_argument("--pairs", type=int, default=2)
    parser.add_argument("--tasks", choices=TASKS, nargs="+", default=["pair"])
    parser.add_argument(
        "--modes", choices=["json", "native"], nargs="+", default=["json", "native"]
    )
    parser.add_argument("--timeout", type=int, default=150)
    args = parser.parse_args()
    if min(args.timeout, args.pairs) < 1:
        parser.error("timeout and pairs must be positive")
    for model in args.models:
        for idx in range(args.pairs):
            for task in args.tasks:
                for mode in args.modes[::-1] if idx % 2 else args.modes:
                    print(
                        json.dumps(await run(model, mode, idx, task, args.timeout)),
                        flush=True,
                    )


if __name__ == "__main__":
    asyncio.run(main())
