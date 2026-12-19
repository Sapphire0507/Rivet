"""Paired local harness trials. Only fixed, disposable file writes are permitted."""

import argparse
import asyncio
import json
import resource
import tempfile
import time
from pathlib import Path

from .agent import State
from .cli import select
from .config import load
from .gateway import Data, Failure, Provider
from .memory import Store
from .runtime import Runtime
from .workspace import Root

TASK = "Create a.txt containing only alpha then b.txt containing only beta."
EXPECTED = {"a.txt": "alpha", "b.txt": "beta"}


async def trial(
    alias: str, enabled: bool, index: int, script: Provider | None = None
) -> Data:
    cfg = load(Path(__file__).with_name("default.toml"))
    profile = cfg.models[alias]
    if profile.provider != "ollama":
        raise ValueError("Only bundled localhost Ollama profiles")
    cfg.agent.auto_batch = enabled
    cfg.agent.iterations = 6
    cfg.agent.calls = 6
    cfg.security.network = "deny"
    cfg.security.command = "deny"
    cfg.security.destructive = "deny"
    cfg.providers["ollama"].keep_alive = "2m"

    def allow(level: str, name: str, args: Data) -> bool:
        return (
            level == "modify"
            and name in ("batch_write", "write_file")
            and all(item["path"] in EXPECTED for item in args.get("files", [args]))
        )

    with tempfile.TemporaryDirectory() as tmp:
        root = Root(Path(tmp), cfg)
        store = Store(Path(tmp) / ".trial", root)
        state = State(TASK, alias)
        client = script or select(cfg, alias)
        runtime = Runtime(store, lambda _: client, allow, lambda _: None)
        start = time.monotonic()
        cpu = time.process_time()
        error = None
        try:
            async with asyncio.timeout(100):
                await runtime.run(state)
        except (Failure, TimeoutError) as exc:
            error = type(exc).__name__
        finally:
            store.db.close()
        usage = [e["usage"].get("total_tokens") for e in state.events if "usage" in e]
        passed = all(
            (Path(tmp) / p).is_file() and root.read(p).strip() == v
            for p, v in EXPECTED.items()
        )
        return dict(
            trial=index,
            model=profile.model_id,
            profile=alias,
            provider="fixture" if script else "ollama",
            auto_batch=enabled,
            task=TASK,
            criteria=EXPECTED,
            success=passed and not error,
            error=error,
            status=state.status,
            calls=state.calls,
            invalid=sum(bool(e.get("invalid")) for e in state.events),
            recoveries=sum(
                bool(e.get("fallback") or e.get("correction") or e.get("failure"))
                for e in state.events
            ),
            iterations=state.iterations,
            seconds=round(time.monotonic() - start, 3),
            harness_cpu=time.process_time() - cpu,
            process_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            tokens=sum(usage) if usage and None not in usage else None,
            context_fraction=max(
                (
                    e["context_fraction"]
                    for e in state.events
                    if "context_fraction" in e
                ),
                default=None,
            ),
        )


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", default="smoke")
    parser.add_argument("--repeat", type=int, default=2, choices=range(1, 21))
    args = parser.parse_args()
    for i in range(args.repeat):
        for enabled in (bool(i % 2), not bool(i % 2)):
            print(json.dumps(await trial(args.profile, enabled, i)), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
