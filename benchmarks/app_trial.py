"""Run generated unittest code only in Rivet's network-isolated sandbox."""

import asyncio
import json
import sys
import tempfile
import time
from pathlib import Path

from benchmarks.protocols import Gateway, Root, Runtime, State, Store, config, detected
from rivet.process import Command, run

PROMPT = """Build a Python CLI app using only the standard library. Create these files:
calc.py defining add(a,b) and subtract(a,b).
cli.py importing calc. python3 cli.py add 7 2 prints 9 and python3 cli.py subtract 7 2 prints 5. Support negative integers.
test_calc.py with at least four unittest tests including negatives and subtraction.
Run the tests using python3 -m unittest discover. Fix failures and rerun until passing."""


async def trial(model):
    cfg = config.load(Path(config.__file__).with_name("default.toml"))
    profile = detected("ollama", model, {}, True)
    cfg.models["trial"] = profile
    cfg.agent.calls = cfg.agent.iterations = 12
    cfg.agent.depth = 0
    cfg.security.command = cfg.security.modify = "ask"
    cfg.security.network = cfg.security.destructive = cfg.security.external = "deny"
    cfg.security.isolation = "bubblewrap"
    with tempfile.TemporaryDirectory() as tmp:
        root = Root(Path(tmp), cfg)
        store = Store(root.path / ".trial", root)

        def approve(level, name, args):
            if level == "command":
                return (
                    args.get("isolation") == "bubblewrap"
                    and args["program"] in ["python", "python3", "/usr/bin/python3"]
                    and args["args"][:2] == ["-m", "unittest"]
                )
            return (
                level == "modify"
                and name in {"write_file", "batch_write", "edit_file", "batch_edit"}
                and all(
                    f.get("path") in {"calc.py", "cli.py", "test_calc.py"}
                    for f in args.get("files", [args])
                )
            )

        state = State(PROMPT, "trial")
        rt = Runtime(
            store,
            lambda _: Gateway(cfg.providers["ollama"], profile),
            approve,
            lambda _: None,
        )
        start = time.monotonic()
        error = ""
        try:
            async with asyncio.timeout(420):
                await rt.run(state)
        except Exception as e:
            error = repr(e)[:180]
        finally:
            store.db.close()
        results = []
        for args in [
            ["-m", "unittest", "discover"],
            ["cli.py", "add", "-8", "3"],
            ["cli.py", "subtract", "2", "9"],
        ]:
            res = await run(
                root,
                Command(program="python3", args=args),
                lambda *a: None,
                isolated=True,
            )
            results.append([res["status"], res["stdout"][:60], res["stderr"][-180:]])
        print(
            json.dumps(
                dict(
                    model=model,
                    seconds=round(time.monotonic() - start, 1),
                    error=error,
                    checks=state.checks,
                    todos=state.todos,
                    tools=[
                        [e.get("tool"), e.get("ok"), str(e.get("output", ""))[:120]]
                        for e in state.events
                        if e.get("tool")
                    ],
                    tokens=sum(
                        e.get("usage", {}).get("total_tokens", 0) for e in state.events
                    ),
                    results=results,
                )
            ),
            flush=True,
        )


if __name__ == "__main__":
    for model in sys.argv[1:]:
        asyncio.run(trial(model))
