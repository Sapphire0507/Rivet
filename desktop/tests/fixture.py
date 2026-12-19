"""Local protocol fixture. No hosted account, user vault or real workspace."""

import asyncio
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from rivet import desktop


class Ollama(BaseHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        pass

    def send(self, value: dict) -> None:
        self.wfile.write(json.dumps(value).encode() + b"\n")

    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.send({"models": [{"name": "qwen3:0.6b"}, {"name": "gemma4:e2b-it-qat"}]})

    def do_POST(self) -> None:
        data = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.send_response(200)
        self.end_headers()
        if data["stream"]:
            for part in ["Local ", "stream"]:
                self.send(
                    dict(message=dict(role="assistant", content=part), done=False)
                )
            self.send(dict(done=True, message=dict(role="assistant", content="")))
            return
        if "stall" in str(data):
            time.sleep(15)
        props = data.get("format", {}).get("properties", {})
        if "approach" in props:
            result = {
                "approach": "Implement the entry point and document its use.",
                "files": [
                    {"path": "sample/main.py", "action": "Implement command"},
                    {"path": "sample/README.md", "action": "Write usage examples"},
                ],
            }
        elif "files" in props and "sample/main.py" in str(data):
            result = {
                "files": [
                    {"path": "sample/main.py", "content": "print(42)"},
                    {"path": "sample/README.md", "content": "hello"},
                ]
            }
        elif "files" in props:
            result = {
                "files": [
                    {"path": "demo/a.py", "content": "answer=42"},
                    {"path": "demo/b.md", "content": "hello"},
                ]
            }
        elif "path" in props:
            name = props["path"]["enum"][0]
            result = dict(
                path=name,
                content="print('hello')"
                if name.endswith("py")
                else "Run python sample/main.py",
            )
        else:
            result = {"answer": "Created both files. No tests run."}
        self.send(
            dict(
                message=dict(role="assistant", content=json.dumps(result)),
                done=True,
                done_reason="stop",
                prompt_eval_count=128,
                eval_count=36,
            )
        )


async def main():
    desktop.credentials.vault = lambda: None
    server = ThreadingHTTPServer(("127.0.0.1", 0), Ollama)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    bridge = desktop.Bridge()
    cfg = bridge.cfg
    for p in ("local", "ollama"):
        cfg.providers[p].base_url = f"http://127.0.0.1:{server.server_port}" + (
            "/api" if p == "ollama" else "/v1"
        )
    cfg.session.database = str(Path.cwd().parent / "fixture.sqlite")
    Path("large.py").write_text("print('test')\n" * 50000)
    await bridge.serve()


asyncio.run(main())
