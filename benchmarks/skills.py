"""Run from repository root with PYTHONPATH pointing to the engine under test."""

import argparse
import asyncio
import json
import tempfile
import time
from pathlib import Path

from rivet import config
from rivet.agent import State
from rivet.cli import select
from rivet.discovery import detected
from rivet.gateway import Failure
from rivet.memory import Store
from rivet.process import sandbox
from rivet.runtime import Runtime
from rivet.workspace import Root

MODELS = [
    "qwen2.5-coder:0.5b-instruct-q8_0",
    "qwen2.5-coder:1.5b-instruct-q4_K_M",
    "qwen3:0.6b",
    "LiquidAI/lfm2.5-350m:latest",
    "sam860/LFM2:700m",
    "lfm3:1.7b",
    "gemma4:e2b-it-qat",
]
TASKS = {
    "batch": (
        "Create a.txt containing only alpha then b.txt containing only beta.",
        ["a.txt", "b.txt"],
    ),
    "python": (
        "Create bounds.py containing a function clamp(x, lo, hi) that returns x limited to the inclusive range lo through hi.",
        ["bounds.py"],
    ),
    "plan": (
        "Build a small Python project inside a new directory called demo/. Create a plan before implementation.\n- bounds.py for a function clamp(x, lo, hi) limiting x to the inclusive range.\n- README.md for usage including a clamp example.\nDo not modify anything outside demo/.",
        ["demo/bounds.py", "demo/README.md"],
    ),
}


async def verify(root, case, paths):
    if any(not (root.path / p).is_file() for p in paths):
        return "missing file"
    if case == "batch":
        return (
            "pass"
            if [root.read(p).strip() for p in paths] == ["alpha", "beta"]
            else "contents"
        )
    if case == "plan" and "clamp(" not in root.read(paths[1]):
        return "missing example"
    code = root.read(paths[0])
    try:
        compile(code, paths[0], "exec")
    except SyntaxError:
        return "syntax"
    # No project mount, home, network or stdin. Sample ordinary numeric cases.
    runner = """import resource
resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728))
resource.setrlimit(resource.RLIMIT_NPROC,(0,0))
from bounds import clamp
assert [clamp(i,-2,4) for i in (-5,-2,0,4,7)]==[-2,-2,0,4,4]
assert clamp(0,2,2)==2 and clamp(0.5,0,1)==0.5
print('passed')"""
    proc = await asyncio.create_subprocess_exec(
        *sandbox(),
        "--ro-bind",
        str(root.path / paths[0]),
        "/bounds.py",
        "--chdir",
        "/",
        "--",
        "/usr/bin/python3",
        "-B",
        "-c",
        runner,
        env={},
        stdin=-3,
        stdout=-1,
        stderr=-3,
    )
    try:
        async with asyncio.timeout(3):
            assert proc.stdout
            marker = await proc.stdout.read(64)
            return (
                "pass"
                if await proc.wait() == 0 and marker == b"passed\n"
                else "behavior"
            )
    except TimeoutError:
        proc.kill()
        await proc.wait()
        return "check timeout"


async def trial(model, case, label):
    task, paths = TASKS[case]
    cfg = config.load(Path(config.__file__).with_name("default.toml"))
    cfg.models["candidate"] = detected("ollama", model, {}, True)
    cfg.agent.iterations = 6
    cfg.agent.calls = 6
    cfg.agent.depth = 0
    cfg.security.network = cfg.security.command = cfg.security.destructive = "deny"
    cfg.providers["ollama"].keep_alive = "2m"

    def allow(level, name, args):
        return (
            level == "modify"
            and name in {"write_file", "batch_write"}
            and all(f["path"] in paths for f in args.get("files", [args]))
        )

    with tempfile.TemporaryDirectory() as tmp:
        root = Root(Path(tmp), cfg)
        db = Store(Path(tmp) / ".session", root)
        st = State(task, "candidate")
        start = time.monotonic()
        err = ""
        try:
            async with asyncio.timeout(150):
                await Runtime(db, lambda n: select(cfg, n), allow, lambda _: None).run(
                    st
                )
        except (Failure, TimeoutError) as exc:
            err = type(exc).__name__ + " " + str(exc)[:100]
        finally:
            db.db.close()
        elapsed = time.monotonic() - start
        result = await verify(root, case, paths)
        if case == "plan" and not any(
            e.get("tool") == "plan_implementation" and e.get("ok") for e in st.events
        ):
            result = "no plan"
        return dict(
            engine=label,
            model=model,
            task=case,
            result=result,
            success=result == "pass" and not err,
            status=st.status,
            error=err,
            seconds=round(elapsed, 2),
            calls=st.calls,
            tokens=sum(e.get("usage", {}).get("total_tokens", 0) for e in st.events),
            skills=sorted({k for e in st.events for k in e.get("skills", [])}),
        )


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("label")
    args = parser.parse_args()
    for model in MODELS:
        for task in TASKS:
            if task == "plan" and "coder" not in model:
                continue
            print(json.dumps(await trial(model, task, args.label)), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
