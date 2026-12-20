"""Rivet desktop protocol. Only the native parent owns these pipes."""

import asyncio
import json
import os
import re
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from . import ablation, credentials, knowledge
from .agent import State
from .cli import select
from .config import HOME, Preferences, Settings, load
from .discovery import availability, catalog, client_for
from .gateway import Data, Failure, Gateway
from .memory import Store
from .project import inspect_git
from .retry import chat_with_retry
from .runtime import Runtime
from .workspace import Root

_output_lock = threading.Lock()


def send(kind: str, **fields: Any) -> None:
    line = json.dumps(dict(protocol=1, kind=kind, **fields), ensure_ascii=True)
    with _output_lock:
        print(line, flush=True)


class Bridge:
    def __init__(
        self, worker_config: Settings | None = None, worker_root: Path | None = None
    ) -> None:
        self.worker = worker_config is not None
        config = os.environ.get("RIVET_DESKTOP_CONFIG")
        self.cfg = worker_config or load(Path(config) if config else None)
        self.base_security = (
            "bubblewrap"
            if self.worker
            else load(
                Path(config)
                if config
                else (
                    HOME / "config.toml"
                    if (HOME / "config.toml").exists()
                    else Path(__file__).with_name("default.toml")
                )
            ).security.isolation
        )
        self.custom_config = bool(config)
        self.path = worker_root or Path(
            os.environ.get("RIVET_WORKSPACE", os.getcwd())
        ).resolve(strict=True)
        self.read_only = self.cfg.workspace.read_only
        self.preferred = os.environ.get("RIVET_DESKTOP_MODEL")
        self.closed = False
        self.pending: tuple[str, threading.Event] | None = None
        self.auto_edits = False
        self.pending_edit = False
        self.allowed = False
        self.running: asyncio.Task[None] | None = None
        self.loop = asyncio.get_running_loop()
        self.cancelled = False
        self.lock = threading.Lock()
        self.selected = HOME / "selected"

    def approve(self, level: str, name: str, args: Data) -> bool:
        token = uuid.uuid4().hex
        signal = threading.Event()
        with self.lock:
            if self.cancelled or self.closed:
                return False
            self.pending_edit = level == "modify" and name in {
                "write_file",
                "edit_file",
                "batch_edit",
                "batch_write",
            }
            if self.auto_edits and self.pending_edit:
                return True
            self.pending = (token, signal)
            self.allowed = False
            send("approval", token=token, level=level, name=name, args=args)
        signal.wait()
        self.pending = None
        return self.allowed and not self.cancelled

    def interrupt(self) -> None:
        with self.lock:
            self.cancelled = True
            if self.pending:
                self.pending[1].set()
        if self.running:
            self.loop.call_soon_threadsafe(self.running.cancel)

    def history(self, store: Store) -> list[Data]:
        rows = store.db.execute(
            """SELECT id, json_extract(data,'$.model'), json_extract(data,'$.status'),substr(json_extract(data,'$.task'),1,180),datetime(updated),json_extract(data,'$.events') FROM sessions WHERE root=? ORDER BY updated DESC""",
            (store.key,),
        )
        result = []
        for sid, model, status, title, stamp, events in rows:
            trace = json.loads(events or "[]")
            usage = [e["usage"] for e in trace if e.get("usage")]

            def total(key: str, entries: list[Data] = usage) -> int | None:
                numbers = [u[key] for u in entries if type(u.get(key)) is int]
                return sum(numbers) if numbers else None

            result.append(
                dict(
                    id=sid,
                    model=model,
                    status=status,
                    title=title,
                    date=stamp.replace(" ", "T") + "Z",
                    input=total("prompt_tokens"),
                    output=total("completion_tokens"),
                    tokens=total("total_tokens"),
                    model_steps=sum(
                        bool(e.get("model_call") or e.get("failed_generation"))
                        for e in trace
                    )
                    if any("model_call" in e for e in trace)
                    else None,
                    operations=sum("tool" in e for e in trace),
                    failed_tools=sum(
                        e.get("ok") is False and "tool" in e for e in trace
                    ),
                    recoveries=sum(bool(e.get("recovery")) for e in trace)
                    if any("recovery" in e for e in trace)
                    else None,
                )
            )
        return result

    def snapshot(self, s: State) -> Data:
        messages = [dict(role="user", content=s.task)]
        messages.extend(
            dict(role=m["role"], content=m["content"])
            for m in s.messages
            if m["role"] in ("user", "assistant") and m.get("content")
        )
        return dict(
            id=s.id,
            model=s.model,
            status=s.status,
            messages=messages,
            events=s.events,
            assessment=s.work.result,
            question=s.work.question,
            summary=s.summary,
            checks=s.checks,
            changed=s.changed,
            todos=s.todos or s.plan,
            approach=s.approach,
        )

    async def models(self, packet: Data) -> Data:
        cfg = self.cfg
        action = packet["action"]
        notice = ""
        verified = {}
        source = packet.get("provider", "")
        if action in {"key", "forget", "unlock"}:
            if source not in cfg.providers or not cfg.providers[source].api_key_env:
                raise Failure("Unknown provider")
            if action == "unlock":
                notice = await asyncio.to_thread(credentials.restore, cfg, source)
            elif action == "forget":
                notice = await asyncio.to_thread(credentials.forget, cfg, source)
            else:
                from .discovery import validate_key

                verified[source] = await validate_key(
                    cfg, source, lambda n: select(cfg, n), packet.pop("key").strip()
                )
                notice = (
                    (await asyncio.to_thread(credentials.persist, cfg, source))
                    if packet.get("save") is True
                    else "Key active for this session only."
                )
        status = await availability(cfg, lambda n: select(cfg, n), verified=verified)
        preferred = (
            self.selected.read_text().strip() if self.selected.exists() else cfg.default
        )
        return dict(
            preferred=cfg.resolve(self.preferred or preferred),
            notice=notice,
            notes=cfg._discovery_notes,
            providers=[
                dict(name=n, connected=bool(p._saved_key or os.getenv(p.api_key_env)))
                for n, p in cfg.providers.items()
                if p.api_key_env
            ],
            models=[
                dict(
                    alias=a,
                    id=n,
                    provider=cfg.models[n].provider,
                    model=cfg.models[n].model_id,
                    context=cfg.models[n].context,
                    output=cfg.models[n].output,
                    status=status[n],
                    streaming=cfg.models[n].streaming,
                    tools=cfg.models[n].tools,
                    structured=cfg.models[n].structured,
                    protocol=cfg.models[n].ollama_protocol
                    if cfg.providers[cfg.models[n].provider].type == "ollama"
                    else None,
                    reasoning=select(cfg, n).reasoning_control,
                )
                for a, n in cfg.visible().items()
            ],
        )

    async def execute(self, p: Data, store: Store) -> Any:
        cfg = self.cfg
        root = store.root
        action = p["action"]
        if self.worker:
            from .worker import ACTIONS

            if action not in ACTIONS:
                raise Failure("Unavailable in worker mode")
        if p.get("protocol", 1) != 1:
            raise Failure("Unsupported protocol version")
        if self.read_only and action in {
            "resolve_write",
            "inspect_server",
            "diff",
            "compare",
        }:
            raise Failure("This workspace is read only")
        if action == "trials":
            return store.trial_history()
        if action == "compare":
            alias = p["profile"]
            if (
                alias not in ("smoke", "lfm350")
                or cfg.security.network == "deny"
                or cfg.security.modify == "deny"
            ):
                raise Failure("Comparison disabled by profile or policy")
            for index in range(2):
                for enabled in (bool(index), not bool(index)):
                    row = await ablation.trial(alias, enabled, index)
                    store.record_trial(row)
            return store.trial_history()
        if action == "residency":
            rows = {}
            for key, ep in cfg.providers.items():
                if ep.type != "ollama":
                    continue
                if cfg.security.network == "deny":
                    raise Failure("Network disabled")
                client = client_for(cfg, key, lambda n: select(cfg, n))
                if client:
                    async with asyncio.timeout(5):
                        payload = await client.request("ps")
                    if not isinstance(payload.get("models"), list):
                        raise Failure("Residency unavailable")
                    for m in payload["models"]:
                        if isinstance(m, dict) and isinstance(m.get("name"), str):
                            rows[key + "/" + m["name"]] = (
                                m.get("size_vram")
                                if type(m.get("size_vram")) is int
                                else None
                            )
            return rows
        if action == "runtime_preferences":
            prefs = Preferences.model_validate(p["preferences"])
            for name, server in prefs.servers.items():
                if (
                    not re.fullmatch(r"[\w-]{1,48}", name)
                    or not Path(server.script).is_absolute()
                ):
                    raise Failure("Use a short server name and absolute script path")
            if not self.custom_config:
                prefs.save()
            cfg.security.isolation = self.base_security
            cfg.mcp = {}
            prefs.apply(cfg)
            return True
        if action == "inspect_server":
            inspector = Runtime(
                store, lambda n: select(cfg, n), self.approve, lambda _: None
            )
            session = State("", cfg.default)
            data = await inspector.registry(session, 0, session).dispatch(
                "mcp_request", json.dumps(dict(server=p["server"]))
            )
            if not data["ok"]:
                raise Failure(data["output"])
            return data["output"]
        if action == "note_history":
            return store.history(p["note"])
        if action == "revise_note":
            if type(p["valid"]) is not bool or type(p["confirmed"]) is not bool:
                raise Failure("Invalid note status")
            return store.revise(
                p["note"], p["revision"], p["body"], "user", p["valid"], p["confirmed"]
            )
        if action in {"skills", "toggle_skill", "import_skill"}:
            from .skills import Library

            library = Library(store)
            if action == "toggle_skill":
                library.change(p["name"], p["enabled"])
            elif action == "import_skill":
                library.change(p["name"], True, p["body"])
            return library.view()
        if action == "resources":
            runtime = Runtime(
                store, lambda n: select(cfg, n), self.approve, lambda _: None
            )
            state = State("", cfg.default)
            reg = runtime.registry(state, 0, state)
            return dict(
                hardware=knowledge.hardware(),
                skills=knowledge.skills(root),
                notes=store.notes(p.get("query", ""), all_states=True),
                preferences=Preferences(
                    servers=cfg.mcp,
                    isolate=cfg.security.isolation == "bubblewrap",
                    workers=cfg.agent.workers,
                ).model_dump(),
                locked=self.base_security == "bubblewrap",
                tools=[
                    dict(
                        name=name,
                        description=t[0],
                        permission=t[1],
                        schema=t[2].model_json_schema(),
                    )
                    for name, t in reg.entries.items()
                ],
            )
        if action == "map":
            return await asyncio.to_thread(
                knowledge.project_map, root, p.get("query", "")
            )
        if action == "forget_note":
            if type(p.get("note")) is not int:
                raise Failure("Select a note")
            return store.forget_note(p["note"])
        if action == "open":
            path = Path(p["path"]).expanduser().resolve(strict=True)
            if not path.is_dir():
                raise Failure("Choose a directory")
            Root(path, cfg)
            self.read_only = cfg.workspace.read_only or p.get("read_only") is True
            self.path = path
            return str(path)
        if action in {"home", "resolve_write"}:
            from .journal import Journal

            journal = Journal(store, "")
            if action == "resolve_write":
                if (
                    p.get("choice") not in {"undo", "keep"}
                    or p.get("workspace") != store.key
                ):
                    raise Failure("Invalid workspace or recovery choice")
                journal.resolve(p["operation"], p["choice"] == "undo")
                return True
            return dict(
                path=str(self.path),
                read_only=self.read_only,
                sessions=self.history(store),
                pending=journal.pending(),
                policy=cfg.security.model_dump(),
                limits=cfg.agent.model_dump(),
                providers={n: e.base_url for n, e in cfg.providers.items()},
            )
        if action in {"models", "key", "forget", "unlock"}:
            return await self.models(p)
        if action == "doctor":
            results = {
                "Database": store.db.execute("PRAGMA quick_check").fetchone()[0],
                "Python": sys.version.split()[0],
                "Workspace": str(self.path),
            }
            for name in cfg.providers:
                client = client_for(cfg, name, lambda n: select(cfg, n))
                if client:
                    try:
                        results[name] = f"{len(await catalog(client))} catalog entries"
                    except Failure as exc:
                        results[name] = str(exc)
            return results
        if action == "branch_session":
            old = store.get(p["id"])
            branch = State(old.task, old.model, status="branched")
            branch.messages = [
                m
                for m in old.messages
                if m["role"] in {"assistant", "user"}
                and m.get("content")
                and not m.get("tool_calls")
            ]
            branch.events = [dict(branched_from=old.id)]
            store.save(branch)
            return self.snapshot(branch)
        if action == "delete_session":
            store.delete_session(p["id"])
            return True
        if action == "session":
            return self.snapshot(store.get(p["id"]))
        if action in {"restore_preview", "restore_apply"}:
            from .project import restore_index

            if self.read_only or not self.approve(
                "command",
                "git_inspect",
                dict(action="read index", path=p["path"], cwd=store.key),
            ):
                raise Failure("Restore declined")
            return await restore_index(
                store,
                p["path"],
                str(p["digest"]) if action == "restore_apply" else None,
            )
        if action == "diff":
            view = p.get("view", "diff")
            if view not in {"diff", "staged", "unstaged", "status"}:
                raise Failure("Unknown Git view")
            if (
                cfg.security.command == "deny"
                or cfg.security.network == "deny"
                or not self.approve(
                    "command", "git_inspect", dict(action=view, cwd=str(self.path))
                )
            ):
                raise Failure("Diff declined")
            return await inspect_git(root, view)
        if action == "default":
            if p["model"] not in cfg.visible().values():
                raise Failure("Model unavailable")
            HOME.mkdir(parents=True, exist_ok=True)
            self.selected.write_text(p["model"])
            self.preferred = None
            return p["model"]
        if action not in {"run", "ask"}:
            raise Failure("Unsupported operation")
        prompt = p["prompt"].strip()
        if not prompt:
            raise Failure("Enter a task")
        alias = p["model"]

        def configured(name: str) -> Gateway:
            gateway = select(cfg, name)
            mode = p.get("ollama_protocol")
            if (
                name == alias
                and gateway.endpoint.type == "ollama"
                and mode in ("native", "json")
            ):
                gateway.model = gateway.model.model_copy(
                    update={"ollama_protocol": mode}
                )
            if isinstance(p.get("reasoning"), bool):
                gateway.set_reasoning(p["reasoning"])
            return gateway

        client = configured(alias)

        def report(e: Data) -> None:
            send("event", data=e)

        if action == "ask":
            reply = await chat_with_retry(
                client,
                client.endpoint,
                [{"role": "user", "content": prompt}],
                [],
                report,
                lambda text: send("chunk", text=text),
            )
            return dict(answer=reply.text, usage=reply.usage)
        s = store.get(p["id"]) if p.get("id") else State(prompt, alias)
        if s.model != alias:
            raise Failure("Start a new session to change models")
        if p.get("id"):
            s.messages.append({"role": "user", "content": prompt})
        runtime = Runtime(
            store,
            configured,
            self.approve,
            report,
            lambda text: send("output", text=text),
        )
        await runtime.run(s)
        return self.snapshot(s)

    async def handle(self, p: Data) -> None:
        key = p.get("request")
        store = None
        try:
            active = self.cfg
            if self.read_only:
                active = self.cfg.model_copy(deep=True)
                active.workspace.read_only = True
            store = Store(Path(self.cfg.session.database), Root(self.path, active))
            result = await self.execute(p, store)
            send("result", request=key, data=result)
        except asyncio.CancelledError:
            if not self.closed:
                send("error", request=key, message="Stopped")
        except Failure as exc:
            send("error", request=key, message=str(exc))
        except Exception as exc:
            send(
                "error",
                request=key,
                message=f"Cannot complete {p.get('action')} ({type(exc).__name__})",
            )
        finally:
            if store:
                store.db.close()

    def inspect(self, packet: Data, path: Path) -> None:
        request = packet["request"]
        try:
            root = Root(path, self.cfg)
            if packet["action"] == "files":
                send(
                    "result",
                    request=request,
                    data=[name for name, _ in root.walk(depth=12)],
                )
            else:
                send("result", request=request, data=root.read(packet["path"]))
        except (KeyError, ValueError, OSError, TypeError):
            send(
                "error",
                request=request,
                message="File unavailable or restricted by the workspace policy.",
            )

    async def serve(self) -> None:
        queue: asyncio.Queue[Data | None] = asyncio.Queue()

        reads = ThreadPoolExecutor(max_workers=2)

        def read() -> None:
            try:
                for line in sys.stdin:
                    p = json.loads(line)
                    if self.worker:
                        from .worker import ACTIONS

                        if (
                            p.get("protocol") != 1
                            or p.get("action") not in ACTIONS
                            or p.get("action") in {"run", "ask"}
                            and p.get("workspace") != str(self.path)
                        ):
                            send(
                                "error",
                                request=p.get("request"),
                                message="Worker requires protocol 1 and matching workspace",
                            )
                            continue
                        p.pop("edits", None)
                    if p["action"] in ("read", "files"):
                        reads.submit(self.inspect, p, self.path)
                    elif p["action"] == "revoke":
                        with self.lock:
                            self.auto_edits = False
                    elif p["action"] == "approve":
                        with self.lock:
                            if (
                                self.pending
                                and p.get("token") == self.pending[0]
                                and not self.pending[1].is_set()
                            ):
                                self.allowed = p.get("allow") is True
                                if (
                                    self.allowed
                                    and self.pending_edit
                                    and p.get("edits") is True
                                ):
                                    self.auto_edits = True
                                self.pending[1].set()
                    elif p["action"] == "stop":
                        self.interrupt()
                    else:
                        self.loop.call_soon_threadsafe(queue.put_nowait, p)
            finally:
                self.closed = True
                reads.shutdown(wait=False, cancel_futures=True)
                self.interrupt()
                self.loop.call_soon_threadsafe(queue.put_nowait, None)

        threading.Thread(target=read, daemon=True).start()
        while (packet := await queue.get()) is not None:
            if self.closed:
                return
            self.cancelled = False
            self.auto_edits = False
            self.running = asyncio.create_task(self.handle(packet))
            try:
                await self.running
            except asyncio.CancelledError:
                send("error", request=packet.get("request"), message="Stopped")
            self.running = None
            self.auto_edits = False


async def main() -> None:
    await Bridge().serve()


if __name__ == "__main__":
    asyncio.run(main())
