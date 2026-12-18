"""Live indicators only occupy the terminal during model requests and retry waits."""

import asyncio
from collections.abc import Callable

from rich.live import Live
from rich.spinner import Spinner
from rich.text import Text

from .display import clean, terminal
from .gateway import Data, Provider, Reply


class Thinking:
    def __init__(self, provider: Provider):
        self.provider = provider

    async def chat(
        self,
        messages: list[Data],
        tools: list[Data],
        emit: Callable[[str], None] | None = None,
    ) -> Reply:
        out = terminal()
        if not out.is_terminal or out.is_dumb_terminal or emit:
            return await self.provider.chat(messages, tools, emit)
        loop = asyncio.get_running_loop()
        start = loop.time()
        spinner = Spinner("dots", style="cyan")

        def render() -> Spinner:
            spinner.update(
                text=Text.assemble(
                    (" Thinking…", "bold cyan"),
                    (f"  {loop.time() - start:.0f}s  ·  Ctrl+C to cancel", "dim"),
                )
            )
            return spinner

        with Live(
            console=out,
            get_renderable=render,
            transient=True,
            refresh_per_second=10,
            redirect_stdout=False,
            redirect_stderr=False,
        ):
            return await self.provider.chat(messages, tools, emit)


def countdown(event: Data) -> None:
    out = terminal()
    seconds = event["remaining"]
    live = out.is_terminal and not out.is_dumb_terminal
    if not live and seconds != event["wait"]:
        return
    if live:
        out.file.write("\r\033[2K")
    if seconds:
        reason = (
            f"HTTP {event['http_status']} · provider unavailable"
            if "http_status" in event
            else "Rate limited"
        )
        line = Text.assemble(
            (f"◷ {reason}  ", "bold yellow"),
            (f"Retry {event['retry']}/{event['limit']} in {seconds}s", "bold"),
            ("  ·  Ctrl+C to cancel", "dim"),
        )
        out.print(
            line,
            end="\r" if live else "\n",
            no_wrap=live,
            overflow="ellipsis" if live else "fold",
        )
    out.file.flush()


def progress(event: Data) -> None:
    if "retry" in event:
        countdown(event)
        return
    out = terminal()
    if "request" in event:
        out.print(Text.assemble(("  →  ", "cyan"), (clean(event["request"]), "bold")))
    elif "tool" in event:
        ok = event["ok"]
        out.print(
            Text.assemble(
                ("  ✓  " if ok else "  ✗  ", "green" if ok else "red"),
                ("Done" if ok else "Failed", "green" if ok else "red"),
                (f"   {event['seconds']:.2f}s", "dim"),
            )
        )
    elif "approach" in event:
        out.print(Text("  Implementation plan", "bold cyan"))
        out.print(Text("  " + clean(event["approach"])))
    elif "todos" in event:
        items = event["todos"]
        done = sum(t["status"] == "done" for t in items)
        out.print(Text(f"  To-do  {done}/{len(items)}", "bold cyan"))
        for t in items:
            icon, color = {
                "pending": ("○", "dim"),
                "active": ("→", "cyan"),
                "done": ("✓", "green"),
                "blocked": ("!", "yellow"),
            }[t["status"]]
            out.print(
                Text.assemble(
                    (f"  {icon}  ", color),
                    (clean(t["path"]) + "  " if t["path"] else "", "bold"),
                    clean(t["action"]),
                )
            )
    elif "plan" in event:
        for i, step in enumerate(event["plan"], 1):
            out.print(
                Text.assemble(
                    (f"  {i}  {step['status']}  ", "cyan"), clean(step["action"])
                )
            )
    elif event.get("depth"):
        out.print(
            Text(
                f"  ↳ {clean(event['role'])} · {clean(event['model'])}", "bold magenta"
            )
        )
    elif event.get("missing_evidence"):
        out.print(
            Text("  Missing evidence · " + clean(event["missing_evidence"]), "yellow")
        )
    elif event.get("correction"):
        out.print(Text("  Verification failed. Reviewing results…", "yellow"))
