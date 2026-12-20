import argparse
import asyncio
import os
import sqlite3
import sys
from pathlib import Path

from rich.console import Console

from . import credentials, display
from .config import HOME, Settings, load
from .console import session
from .discovery import add_key, availability
from .gateway import Failure, Gateway
from .retry import chat_with_retry
from .terminal import Thinking, countdown


def show(text: str) -> None:
    print(
        "".join(
            c if c.isprintable() or c in "\n\t" else "�"
            for c in text.replace("\u00a0", " ")
            .replace("\u202f", " ")
            .replace("\u2009", " ")
        ),
        end="",
        flush=True,
    )


def select(cfg: Settings, name: str) -> Gateway:
    if name not in cfg.models:
        raise Failure("unknown model alias")
    m = cfg.models[name]
    gateway = Gateway(cfg.providers[m.provider], m)
    gateway.settings = cfg
    return gateway


async def execute(args: argparse.Namespace) -> None:
    if args.command in {"worker", "remote"}:
        from .worker import serve, ssh_args

        if not args.task:
            raise Failure("Specify the worker worktree or SSH alias")
        if args.command == "worker":
            await serve(Path(args.task))
            return
        connection = ssh_args(args.task)
        os.execv(connection[0], connection)
    if args.command == "desktop":
        base = Path(__file__).resolve().parents[1] / "desktop" / "src-tauri" / "target"
        binary = next(
            (
                candidate
                for variant in ("release", "debug")
                if (candidate := base / variant / "rivet-desktop").is_file()
            ),
            None,
        )
        if not binary:
            raise Failure(
                "Desktop binary missing. Build it from the checkout with cd desktop && npm ci && npm run tauri build -- --no-bundle"
            )
        env = {**os.environ, "RIVET_WORKSPACE": str(Path.cwd())}
        if args.config:
            env["RIVET_DESKTOP_CONFIG"] = str(args.config.resolve())
        if args.model:
            env["RIVET_DESKTOP_MODEL"] = args.model
        os.execve(binary, [str(binary)], env)
    cfg = load(args.config)
    pref = HOME / "selected"
    name = args.model or (
        pref.read_text().strip() if not args.config and pref.exists() else cfg.default
    )
    cmd = args.command
    if cmd == "extension":
        from .extensions import manage

        manage(args.task or "", args.value or "")
        return
    if cmd == "support-bundle":
        from .support import bundle

        destination = Path(args.task or "rivet-support.zip")
        bundle(destination, cfg)
        print("Saved offline diagnostics to", destination)
        return
    out = Console(markup=False, highlight=False)
    fancy = out.is_terminal and not out.is_dumb_terminal
    if cmd == "config":
        print(cfg.model_dump_json(indent=2) if args.task == "show" else "valid")
        return
    if source := getattr(args, "unlock", None):
        print(credentials.restore(cfg, source), file=sys.stderr)
    verified = {}
    if args.key:
        verified[args.key] = await add_key(cfg, args.key, lambda n: select(cfg, n))
        print(
            f"Authenticated · {args.key}. " + credentials.persist(cfg, args.key),
            file=sys.stderr,
        )
    if (cmd in {"run", "ask"} and name not in cfg.models) or cmd == "models":
        statuses = await availability(cfg, lambda n: select(cfg, n), verified=verified)
        name = cfg.resolve(name)
    if cmd == "models":
        if args.task == "use":
            args.value = cfg.resolve(args.value)
            select(cfg, args.value)
            if args.config:
                raise Failure("use --model with custom config")
            HOME.mkdir(parents=True, exist_ok=True)
            pref.write_text(args.value)
        else:
            for note in cfg._discovery_notes.values():
                print(note, file=sys.stderr)
            if not cfg.visible():
                print(
                    "No free models detected. Check Ollama or connect with --key gemini."
                )
                return
            if fancy:
                display.models(out, cfg, name, statuses)
                return
            for short, alias in cfg.visible().items():
                m = cfg.models[alias]
                print(
                    "*" if alias == name else " ",
                    short,
                    m.provider,
                    m.model_id,
                    statuses[alias],
                )
        return
    if cmd == "providers":
        for alias, p in cfg.providers.items():
            print(alias, p.base_url)
        return
    if cmd in {"doctor", "sessions", "history", "run", "interactive", "resume", "diff"}:
        await session(
            cmd,
            args.task,
            args.value,
            cfg,
            name,
            lambda n: select(cfg, n),
            show,
            verified=verified,
        )
        if cmd != "doctor":
            return
    if cmd == "doctor":
        print(sys.version, "config OK", "workspace readable", os.access(".", os.R_OK))
        for alias, p in cfg.providers.items():
            try:
                rows = await Gateway(p, next(iter(cfg.models.values()))).models()
                print(alias, len(rows), "catalog entries")
            except Failure as exc:
                print(alias, exc)
        return
    gateway = select(cfg, name)
    print(name, gateway.model.provider, gateway.model.model_id, file=sys.stderr)
    if not args.task:
        raise Failure("provide a prompt")
    reply = await chat_with_retry(
        Thinking(gateway),
        gateway.endpoint,
        [{"role": "user", "content": args.task}],
        [],
        countdown,
        show if args.stream else None,
    )
    if reply.calls:
        raise Failure("unexpected tool request")
    if not args.stream:
        if fancy:
            display.answer(out, reply.text)
        else:
            show(reply.text)
    print()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path)
    p.add_argument("--model")
    p.add_argument(
        "--unlock",
        metavar="PROVIDER",
        help="explicitly load a saved key from the desktop wallet",
    )
    p.add_argument(
        "--key",
        metavar="PROVIDER",
        help="prompt privately for a key saved in the desktop keyring, e.g. --key groq",
    )
    p.add_argument("--stream", action="store_true")
    p.add_argument(
        "command",
        nargs="?",
        default="interactive",
        choices=[
            "interactive",
            "desktop",
            "run",
            "resume",
            "sessions",
            "history",
            "diff",
            "config",
            "models",
            "providers",
            "ask",
            "doctor",
            "support-bundle",
            "extension",
            "worker",
            "remote",
        ],
    )
    p.add_argument("task", nargs="?")
    p.add_argument("value", nargs="?")
    try:
        asyncio.run(execute(p.parse_args()))
    except Failure as exc:
        sys.exit(str(exc))
    except (ValueError, OSError, sqlite3.Error) as exc:
        sys.exit("configuration or local I/O error: " + type(exc).__name__)
    except KeyboardInterrupt:
        sys.exit(130)
