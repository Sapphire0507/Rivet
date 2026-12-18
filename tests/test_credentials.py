import os

import pytest

from rivet import credentials
from rivet.config import load
from rivet.gateway import Gateway


class MemoryVault:
    def __init__(self) -> None:
        self.entries: dict[tuple[str, str], str] = {}

    def get_password(self, service: str, username: str) -> str | None:
        return self.entries.get((service, username))

    def set_password(self, service: str, username: str, password: str) -> None:
        self.entries[service, username] = password

    def delete_password(self, service: str, username: str) -> None:
        del self.entries[service, username]


async def test_restart(monkeypatch: pytest.MonkeyPatch) -> None:
    v = MemoryVault()
    monkeypatch.setattr(credentials, "vault", lambda: v)
    monkeypatch.setenv("GEMINI_API_KEY", "test-private-value")
    assert "saved" in credentials.persist(load(), "gemini")
    os.environ.pop("GEMINI_API_KEY")
    cfg = load()
    credentials.restore(cfg, "gemini")
    assert "test-private-value" not in cfg.model_dump_json()
    async with Gateway(cfg.providers["gemini"], cfg.models["smoke"]).client() as c:
        assert c.headers["Authorization"] == "Bearer test-private-value"
    other = load()
    other.providers["gemini"].base_url = "https://example.org"
    credentials.restore(other, "gemini")
    assert not other.providers["gemini"]._saved_key
    assert "removed" in credentials.forget(cfg, "gemini")
    assert not v.entries and not cfg.providers["gemini"]._saved_key


def test_no_plaintext_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    def locked() -> None:
        raise RuntimeError("locked")

    monkeypatch.setattr(credentials, "vault", locked)
    monkeypatch.setenv("GEMINI_API_KEY", "test-private-value")
    assert "process only" in credentials.persist(load(), "gemini")
