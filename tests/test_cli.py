import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from rivet.gateway import Data


def test_installed_flow(tmp_path: Path) -> None:
    received: list[Data] = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            received.append(req)
            msg: Data = {"role": "assistant", "content": "complete"}
            if len(received) == 1:
                msg = {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "type": "function",
                            "id": str(i),
                            "function": {"name": name, "arguments": json.dumps(args)},
                        }
                        for i, (name, args) in enumerate(
                            [
                                (
                                    "write_file",
                                    {"path": "hello.txt", "content": "example"},
                                ),
                                ("read_file", {"path": "hello.txt"}),
                                ("run_command", {"program": "false"}),
                            ]
                        )
                    ],
                }
            self.send_response(200)
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "choices": [
                            {
                                "message": msg,
                                "finish_reason": "tool_calls"
                                if msg.get("tool_calls")
                                else "stop",
                            }
                        ]
                    }
                ).encode()
            )

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    cfg = tmp_path / ".config.toml"
    cfg.write_text(f'''default="fixture"
[providers.local]
base_url="http://127.0.0.1:{server.server_port}/v1"
[models.fixture]
model_id="synthetic"
[security]
modify="allow"
[session]
database="{tmp_path}/.session.sqlite"
''')

    def cli(*args: str) -> str:
        result = subprocess.run(
            [sys.executable, "-m", "rivet", "--config", str(cfg), *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=12,
            env={"PYTHONPATH": str(Path(__file__).resolve().parents[1])},
        )
        assert result.returncode == 0, result.stderr
        return result.stdout.strip()

    try:
        assert cli("run", "create a file") == "complete"
        assert (tmp_path / "hello.txt").read_text() == "example"
        assert "rejected" in received[1]["messages"][-1]["content"]
        assert received[1]["messages"][-2]["tool_call_id"] == "1"
        assert cli("resume", cli("sessions").split("'")[1]) == "complete"
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
