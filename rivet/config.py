import os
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
    history_result_bytes: int = Field(default=2048, ge=64)
    tools: bool = True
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


class Limits(Strict):
    seconds: PositiveInt = 60
    output: PositiveInt = 30000
    file_bytes: PositiveInt = 2000000
    results: PositiveInt = 100


class Policy(Strict):
    modify: Literal["ask", "deny", "allow"] = "ask"
    command: Literal["ask", "deny"] = "ask"
    destructive: Literal["ask", "deny"] = "ask"
    network: Literal["ask", "deny"] = "ask"


class Workspace(Strict):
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
    routing: dict[str, str] = {}

    @model_validator(mode="after")
    def check(self) -> Self:
        if any(m.provider not in self.providers for m in self.models.values()) or any(
            n not in self.models for n in [self.default, *self.routing.values()]
        ):
            raise ValueError("unknown profile")
        return self


HOME = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config") / "rivet"


def load(path: Path | None = None) -> Settings:
    path = path or HOME / "config.toml"
    if path == HOME / "config.toml" and not path.exists():
        path = Path(__file__).with_name("default.toml")
    return Settings.model_validate(tomllib.loads(path.read_text()))
