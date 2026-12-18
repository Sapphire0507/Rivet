"""Rich terminal renderers. Untrusted values are plain text, never Rich markup."""

import json
from pathlib import Path

from rich import box
from rich.console import Console, Group
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

from .agent import State
from .config import Settings
from .gateway import Data


def clean(value: object) -> str:
    return "".join(
        c if c.isprintable() or c in "\n\t" else " " if c.isspace() else "�"
        for c in str(value)
    )


def terminal() -> Console:
    return Console(stderr=True, highlight=False, markup=False)


def welcome(out: Console, model: str, provider: str, root: Path) -> None:
    title = Text.assemble((" ◆  RIVET ", "bold cyan"), (" /  coding agent ", "dim"))
    line = Text.assemble(
        ("●  ", "cyan"), (clean(model), "bold"), ("   ·   " + clean(provider), "cyan")
    )
    shortcuts = Text()
    for command, desc in [
        ("/models", "browse"),
        ("/key PROVIDER", "connect"),
        ("/model NAME", "switch"),
        ("/plan", "design"),
        ("/todo", "progress"),
        ("/new", "reset"),
        ("/paste", "multiline"),
        ("/quit", "exit"),
    ]:
        shortcuts.append(command, "bold cyan")
        shortcuts.append(" " + desc + "   ", "dim")
    out.print(
        Panel(
            Group(line, Text(clean(root), style="dim"), Text(), shortcuts),
            title=title,
            title_align="left",
            padding=(1, 2),
            border_style="cyan",
        )
    )


def models(out: Console, cfg: Settings, name: str, statuses: dict[str, str]) -> None:
    table = Table(
        "Profile",
        "Model",
        "Provider",
        "Availability",
        box=box.SIMPLE_HEAD,
        header_style="bold cyan",
        expand=True,
        padding=(0, 1),
    )
    for short, alias in cfg.visible().items():
        m = cfg.models[alias]
        status = statuses[alias]
        style = {"available": "green", "configured": "cyan"}.get(status, "yellow")
        table.add_row(
            Text(
                ("● " if alias == name else "  ") + clean(short),
                style="bold cyan" if alias == name else "",
            ),
            Text(clean(m.model_id)),
            Text(clean(m.provider)),
            Text(status, style=style),
        )
    out.print(table)


def history_table(out: Console, rows: list[tuple[str, str, str]]) -> None:
    table = Table(
        "Session",
        "Profile",
        "Last outcome",
        box=box.SIMPLE_HEAD,
        header_style="bold cyan",
    )
    for sid, alias, status in rows:
        table.add_row(
            Text(sid),
            Text(clean(alias)),
            Text(status.replace("_", " "), style=outcome_style(status)),
        )
    out.print(table if rows else Text("No sessions for this workspace.", "dim"))


def outcome_style(status: str) -> str:
    return {
        "checks_passed": "green",
        "failed": "red",
        "checks_failed": "red",
        "answered": "cyan",
    }.get(status, "yellow")


def answer(out: Console, text: str, state: State | None = None, start: int = 0) -> None:
    out.print()
    out.rule(Text(" ◆ Rivet ", "bold cyan"), align="left", style="cyan")
    out.print(Markdown(clean(text), code_theme="monokai", hyperlinks=False))
    if state:
        events = state.events[start:]
        calls = sum("tool" in e for e in events)
        tokens = sum(e.get("usage", {}).get("total_tokens", 0) for e in events)
        elapsed = sum(e.get("seconds", 0) for e in events if "iteration" in e)
        metrics = [f"{calls} tool calls", f"{elapsed:.1f}s inference + waits"]
        if tokens:
            metrics.append(f"{tokens:,} tokens")
        decode_ns = sum(e.get("eval_duration", 0) for e in events)
        generated = sum(
            e.get("usage", {}).get("completion_tokens", 0)
            for e in events
            if "eval_duration" in e
        )
        if decode_ns > 0 and generated:
            metrics.append(f"{generated * 1e9 / decode_ns:.1f} tok/s")
            load = sum(e.get("load_duration", 0) for e in events) / 1e9
            if load >= 0.1:
                metrics.append(f"{load:.1f}s load")
        if state.changed:
            out.print(Text("Changed  ", "bold") + Text(clean(", ".join(state.changed))))
        check = state.latest_check()
        if check:
            out.print(
                Text("Check    ", "bold")
                + Text(clean(check["program"]) + f"  ·  exit {check['status']}")
            )
        out.print(
            Text.assemble(
                (
                    state.status.replace("_", " ").upper(),
                    "bold " + outcome_style(state.status),
                ),
                ("   ·   " + "   ·   ".join(metrics), "dim"),
            )
        )
    out.print()


def approval(out: Console, level: str, name: str, args: Data) -> None:
    color = "yellow" if level != "destructive" else "red"
    body = Table.grid(expand=True)
    if level == "command":
        body.add_row(
            Text(
                "Host access · May read credentials, modify files outside the workspace or use the network.",
                style="bold yellow",
            )
        )
    for key, value in args.items():
        body.add_row(Text(key.upper(), style="bold " + color))
        if (
            key in {"content", "old", "new"}
            and isinstance(value, str)
            and clean(value) == value
        ):
            lexer = "python" if str(args.get("path", "")).endswith(".py") else "text"
            body.add_row(
                Syntax(
                    value,
                    lexer,
                    word_wrap=True,
                    line_numbers=True,
                    background_color="default",
                )
            )
        else:
            body.add_row(Text(json.dumps(value, ensure_ascii=True), overflow="fold"))
    out.print(
        Panel(
            body,
            title=Text(f" Approval required  ·  {level}  /  {name} "),
            title_align="left",
            border_style=color,
        )
    )
