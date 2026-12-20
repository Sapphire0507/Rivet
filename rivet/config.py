import os
import tempfile
import tomllib
from pathlib import Path
from typing import Literal, Self
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, model_validator


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_min_length=1)


class Endpoint(Strict):
    _saved_key: str | None = None
    type: Literal["openai-compatible", "ollama"] = "openai-compatible"
    threads: int | None = Field(default=None, ge=1, le=256)
    keep_alive: str = Field(default="10m", pattern=r"^[0-9]+[smh]$")
    base_url: str
    api_key_env: str | None = None
    timeout: PositiveInt = 120
    rate_retries: int = Field(default=3, ge=0, le=10)
    rate_wait_seconds: int = Field(default=120, ge=0, le=3600)

    @model_validator(mode="after")
    def check(self) -> Self:
        u = urlsplit(self.base_url)
        if (
            not u.hostname
            or u.username is not None
            or u.query
            or u.fragment
            or "\\" in self.base_url
            or not (
                u.scheme == "https"
                or (
                    u.scheme == "http"
                    and u.hostname in {"localhost", "127.0.0.1", "::1"}
                )
            )
        ):
            raise ValueError("unsafe URL")
        return self


class Profile(Strict):
    provider: str = "local"
    model_id: str
    bytes_per_token: float = Field(default=3, ge=1, le=5)
    history_result_bytes: int = Field(default=2048, ge=64)
    tools: bool = True
    ollama_protocol: Literal["json", "native"] = "json"
    stream_artifacts: bool = False
    tool_exposure: Literal["adaptive", "full"] = "adaptive"
    streaming: bool = True
    parallel: bool = False
    structured: bool = False
    vision: bool = False
    context: PositiveInt = 16384
    output: PositiveInt = 2048
    reasoning: Literal["low", "medium", "high", "none", "default"] | None = None
    role: str = "coder"
    prompt: str = ""

    @model_validator(mode="after")
    def check(self) -> Self:
        if self.output >= self.context:
            raise ValueError("context exhausted")
        if self.reasoning in ("none", "default") and self.model_id.startswith(
            "openai/gpt-oss"
        ):
            raise ValueError("invalid reasoning")
        return self


class Agent(Strict):
    iterations: PositiveInt = 30
    depth: int = Field(default=2, ge=0, le=5)
    calls: PositiveInt = 60
    repair_attempts: int = Field(default=4, ge=1, le=10)
    repeat_limit: int = Field(default=4, ge=2, le=12)
    workers: int = Field(default=2, ge=1, le=4)
    auto_batch: bool = True


class Limits(Strict):
    cpu_seconds: PositiveInt = 120
    address_mib: PositiveInt = 2048
    file_mib: PositiveInt = 128
    processes: PositiveInt = 4096
    workspace_mib: PositiveInt | None = None
    seconds: PositiveInt = 60
    output: PositiveInt = 30000
    file_bytes: PositiveInt = 2000000
    results: PositiveInt = 100


class Server(Strict):
    sha256: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    version: str | None = None
    publisher: str | None = None
    script: str
    enabled: bool = False
    tools: list[str] = []
    resources: list[str] = []
    auth_env: str | None = Field(default=None, pattern=r"^RIVET_MCP_[A-Z0-9_]+$")


class Policy(Strict):
    isolation: Literal["host", "bubblewrap"] = "host"
    external: Literal["ask", "deny"] = "ask"
    memory: Literal["ask", "deny"] = "ask"
    modify: Literal["ask", "deny", "allow"] = "ask"
    command: Literal["ask", "deny"] = "ask"
    destructive: Literal["ask", "deny"] = "ask"
    network: Literal["ask", "deny"] = "ask"


class Workspace(Strict):
    read_only: bool = False
    exclude: list[str] = []


class Session(Strict):
    database: str = "~/.local/state/rivet/history.sqlite"


class Logging(Strict):
    enabled: bool = False


class Settings(Strict):
    _detected: set[str] = set()
    _discovery_notes: dict[str, str] = {}
    _short: dict[str, str] = {}

    def resolve(self, name: str) -> str:
        return self._short.get(name, name)

    def visible(self) -> dict[str, str]:
        return self._short.copy()

    providers: dict[str, Endpoint]
    models: dict[str, Profile]
    default: str
    agent: Agent = Agent()
    tools: Limits = Limits()
    security: Policy = Policy()
    workspace: Workspace = Workspace()
    session: Session = Session()
    logging: Logging = Logging()
    mcp: dict[str, Server] = {}
    routing: dict[str, str] = {}

    @model_validator(mode="after")
    def check(self) -> Self:
        if any(m.provider not in self.providers for m in self.models.values()) or any(
            n not in self.models for n in [self.default, *self.routing.values()]
        ):
            raise ValueError("unknown profile")
        return self


HOME = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config") / "rivet"


class Preferences(Strict):
    servers: dict[str, Server] = {}
    isolate: bool = False
    workers: int = Field(default=2, ge=1, le=4)

    def apply(self, cfg: Settings) -> None:
        cfg.mcp.update(self.servers)
        cfg.agent.workers = self.workers
        if self.isolate:
            cfg.security.isolation = "bubblewrap"

    def save(self) -> None:
        HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=HOME, delete=False) as f:
            f.write(self.model_dump_json().encode())
        os.replace(f.name, HOME / "runtime.json")


def load(path: Path | None = None) -> Settings:
    preferences = path is None
    path = path or HOME / "config.toml"
    if path == HOME / "config.toml" and not path.exists():
        path = Path(__file__).with_name("default.toml")
    cfg = Settings.model_validate(tomllib.loads(path.read_text()))
    if preferences and (HOME / "runtime.json").exists():
        Preferences.model_validate_json((HOME / "runtime.json").read_text()).apply(cfg)
    return cfg
