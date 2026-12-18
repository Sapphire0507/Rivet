"""Linux desktop Secret Service. Never fall back to a plaintext file."""

import os
from typing import Protocol

from .config import Settings


class Vault(Protocol):
    def get_password(self, service: str, username: str) -> str | None: ...
    def set_password(self, service: str, username: str, password: str) -> None: ...
    def delete_password(self, service: str, username: str) -> None: ...


def vault() -> Vault:
    from keyring.backends.SecretService import Keyring

    return Keyring()


def identity(cfg: Settings, source: str) -> tuple[str, str]:
    p = cfg.providers[source]
    return "Rivet / " + source, p.base_url.rstrip("/") + "#" + str(p.api_key_env)


def restore(cfg: Settings, source: str) -> str:
    """Open only the explicitly requested credential, never during startup."""
    p = cfg.providers.get(source)
    if not p or not p.api_key_env:
        return "Choose a configured API provider."
    if os.getenv(p.api_key_env):
        return "Already using the environment key."
    try:
        key = vault().get_password(*identity(cfg, source))
    except Exception:
        return "Could not unlock the desktop keyring."
    if not key:
        return "No saved key found."
    p._saved_key = key
    return "Saved key loaded."


def persist(cfg: Settings, source: str) -> str:
    p = cfg.providers[source]
    try:
        assert p.api_key_env
        vault().set_password(*identity(cfg, source), os.environ[p.api_key_env])
    except Exception:
        return "Keyring unavailable. Key active for this process only."
    return "Key saved in the desktop keyring."


def forget(cfg: Settings, source: str) -> str:
    p = cfg.providers.get(source)
    if not p or not p.api_key_env:
        return "Choose a configured API provider."
    try:
        store = vault()
        entry = identity(cfg, source)
        if store.get_password(*entry) is not None:
            store.delete_password(*entry)
    except Exception:
        return "Keyring unavailable. Could not confirm removal."
    p._saved_key = None
    os.environ.pop(p.api_key_env, None)
    return (
        "Saved key removed. An exported shell variable can still supply it on restart."
    )
