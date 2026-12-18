import json
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

from prompt_toolkit import PromptSession
from prompt_toolkit.formatted_text import HTML
from rich.console import Console

from . import credentials, display
from .agent import State
from .config import Settings
from .discovery import add_key, availability, missing
from .gateway import Data, Failure, Provider, RateLimited, ServiceUnavailable
from .memory import Store
from .project import inspect_git
from .runtime import Runtime
from .terminal import Thinking, countdown, progress
from .workspace import Root


def approve(level: str, name: str, args: Data) -> bool:
    if not sys.stdin.isatty():
        return False
    display.approval(display.terminal(), level, name, args)
    try:
        return input("Type yes to approve > ") == "yes"
    except EOFError:
        return False


def report(event: Data) -> None:
    if "retry" in event:
        countdown(event)
    else:
        print(json.dumps(event, ensure_ascii=True), file=sys.stderr)


async def session(
    cmd: str,
    task: str | None,
    value: str | None,
    cfg: Settings,
    name: str,
    provider: Callable[[str], Provider],
    show: Callable[[str], None],
    verified: dict[str, dict[str, Data]] | None = None,
) -> None:
    root = Root(Path.cwd(), cfg)
    out = Console(markup=False, highlight=False)
    fancy = out.is_terminal and not out.is_dumb_terminal
    if cmd == "diff":
        if (
            cfg.security.command == "deny"
            or cfg.security.network == "deny"
            or not approve(
                "command", "git_inspect", {"action": "diff", "cwd": str(root.path)}
            )
        ):
            raise Failure("rejected")
        report(await inspect_git(root, "diff"))
        return
    store = Store(Path(cfg.session.database), root)
    try:
        if cmd == "doctor":
            print(
                "SQLite",
                store.db.execute("PRAGMA quick_check").fetchone(),
                "Git",
                shutil.which("git"),
            )
            return
        if cmd in {"sessions", "history"}:
            if task:
                report({"events": store.get(task).events})
            elif fancy:
                display.history_table(out, store.sessions())
            else:
                for row in store.sessions():
                    print(ascii(row))
            return
        interactive = cmd == "interactive"
        if interactive:
            statuses = await availability(cfg, provider, active=name, verified=verified)
            name = cfg.resolve(name)
            if name not in cfg.models:
                raise Failure(
                    "Model unavailable. Check rivet models list, or start with --key PROVIDER for a hosted profile."
                )
            prompt: PromptSession[str] | None = (
                PromptSession() if sys.stdin.isatty() else None
            )
            model = cfg.models[name]
            if fancy:
                display.welcome(out, model.model_id, model.provider, root.path)
            else:
                show(
                    f"\n  Rivet  ·  {model.model_id}  ·  {model.provider}\n  {root.path}\n  /models   /key PROVIDER   /model NAME   /plan   /todo   /new   /paste   /quit\n\n"
                )
            show(missing(cfg, name, statuses))
            runtime = Runtime(
                store, lambda n: Thinking(provider(n)), approve, progress, show
            )
        else:
            runtime = Runtime(
                store,
                lambda n: Thinking(provider(n)),
                approve,
                progress if fancy else report,
                show,
            )
        state = None
        if cmd == "resume":
            state = store.get(task or "")
            name = state.model
            if state.status == "running" and not value:
                raise Failure(
                    "interrupted session. Inspect changes and supply a continuation prompt"
                )
            if value:
                state.messages.append({"role": "user", "content": value})
            elif state.status in (
                "answered",
                "checks_passed",
                "unverified",
                "checks_failed",
            ):
                previous = str(state.messages[-1]["content"])
                if fancy:
                    display.answer(out, previous, state)
                else:
                    show(previous + "\n")
                return
        if not interactive and name not in cfg.models:
            await availability(cfg, provider, verified=verified)
            if name not in cfg.models:
                raise Failure(
                    "Unknown model. Check rivet models list and provider credentials."
                )
        while True:
            if cmd == "interactive":
                try:
                    task = (
                        await prompt.prompt_async(
                            HTML("<b><ansicyan>You › </ansicyan></b>")
                        )
                        if prompt
                        else input("You › ")
                    ).strip()
                    if task == "/paste":
                        show("Paste the prompt, then type /end on its own line.\n")
                        lines = []
                        while True:
                            line = (
                                await prompt.prompt_async("… ")
                                if prompt
                                else input("… ")
                            )
                            if line == "/end":
                                break
                            lines.append(line)
                        task = "\n".join(lines).strip()
                except EOFError:
                    return
                if task in {"/plan", "/todo"}:
                    if state and state.todos:
                        if task == "/plan":
                            progress({"approach": state.approach})
                        progress({"todos": state.todos})
                    else:
                        show("No implementation checklist in this session.\n")
                    continue
                if task == "/quit":
                    return
                if task.split(maxsplit=1)[:1] == ["/unlock"]:
                    show(
                        credentials.restore(cfg, task.partition(" ")[2].strip()) + "\n"
                    )
                    statuses = await availability(cfg, provider, active=name)
                    continue
                if task.split(maxsplit=1)[:1] == ["/forget"]:
                    show(credentials.forget(cfg, task.partition(" ")[2].strip()) + "\n")
                    statuses = await availability(cfg, provider, active=name)
                    continue
                if task.split(maxsplit=1)[:1] in (["/key"], ["/key-session"]):
                    parts = task.split()
                    if len(parts) != 2:
                        show(
                            "Use /key PROVIDER and enter the key only at the hidden prompt.\n"
                        )
                        show(
                            "Configured providers · "
                            + ", ".join(
                                n for n, p in cfg.providers.items() if p.api_key_env
                            )
                            + "\n"
                        )
                        continue
                    try:
                        rows = await add_key(cfg, parts[1], provider)
                    except Failure as exc:
                        show(f"Key unchanged · {exc}\n")
                        continue
                    show(
                        f"Authenticated · {parts[1]}. "
                        + (
                            credentials.persist(cfg, parts[1])
                            if parts[0] == "/key"
                            else "Using key for this session only."
                        )
                        + "\n"
                    )
                    statuses = await availability(
                        cfg, provider, active=name, verified={parts[1]: rows}
                    )
                    task = "/models"
                elif task == "/models":
                    statuses = await availability(cfg, provider, active=name)
                if task == "/models":
                    for note in cfg._discovery_notes.values():
                        show(note + "\n")
                    if not cfg.visible():
                        show(
                            "No free models detected. Check Ollama or connect with /key gemini.\n"
                        )
                        continue
                    if fancy:
                        display.models(out, cfg, name, statuses)
                        continue
                    for short, alias in cfg.visible().items():
                        profile = cfg.models[alias]
                        show(
                            f"  {'*' if name == alias else ' '} {short}  ·  {profile.model_id}  ·  {profile.provider}  ·  {statuses[alias]}\n"
                        )
                    continue
                if task.startswith("/model "):
                    alias = cfg.resolve(task.split(maxsplit=1)[1])
                    if alias not in cfg.models or statuses.get(alias) == "not listed":
                        statuses = await availability(cfg, provider, active=name)
                        alias = cfg.resolve(alias)
                    if alias not in cfg.models:
                        show("Unknown model. Type /models to list aliases.\n")
                        continue
                    if warning := missing(cfg, alias, statuses):
                        show(warning + f"Selection unchanged · {name}\n")
                        continue
                    name = alias
                    task = "/new"
                if task == "/new":
                    state = None
                    show(f"New session · {cfg.models[name].model_id}\n")
                    continue
                if not task.strip():
                    continue
                if statuses.get(name) == "not listed":
                    statuses = await availability(cfg, provider, active=name)
                    if warning := missing(cfg, name, statuses):
                        show(warning)
                        continue
                if state:
                    state.messages.append({"role": "user", "content": task})
            if not task:
                raise Failure("missing task")
            if not state:
                state = State(task, name)
            event_start = len(state.events)
            if interactive:
                try:
                    answer = await runtime.run(state)
                except Failure as exc:
                    if isinstance(exc, (RateLimited, ServiceUnavailable)):
                        show(
                            f"\n{cfg.models[name].provider} · {exc}. Automatic retry budget exhausted. Type “continue” here to resume when ready.\n\n"
                        )
                        continue
                    show(
                        f"\nRequest failed · {exc}\nTry /models to check the configured aliases or /new to start over.\n\n"
                    )
                    continue
                if fancy:
                    display.answer(out, answer, state, event_start)
                    continue
                show("\nRivet › " + answer + "\n")
                if state.changed:
                    show("  Changed · " + ", ".join(state.changed) + "\n")
                if state.checks or state.changed:
                    show("  Verification · " + state.status.replace("_", " ") + "\n")
                show("\n")
                continue
            answer = await runtime.run(state)
            if fancy:
                display.answer(out, answer, state, event_start)
            else:
                show(answer + "\n")
            if not fancy:
                report(
                    {
                        "session": state.id,
                        "status": state.status,
                        "changed": state.changed,
                        "checks": state.checks,
                        "summary": state.summary,
                    }
                )
            if cmd != "interactive":
                if state.status == "checks_failed":
                    raise Failure("verification failed")
                return
    finally:
        store.db.close()
