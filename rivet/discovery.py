"""Refresh provider catalogs without persisting profiles or credentials."""

import asyncio
import getpass
import hashlib
import os
import re
import warnings
from collections.abc import Callable
from urllib.parse import urlsplit

from .config import Profile, Settings
from .gateway import Data, Failure, Gateway, Provider


def client_for(
    cfg: Settings, source: str, provider: Callable[[str], Provider]
) -> Gateway | None:
    for alias, profile in cfg.models.items():
        if profile.provider == source:
            client = provider(alias)
            return client if isinstance(client, Gateway) else None
    return Gateway(
        cfg.providers[source], Profile(provider=source, model_id="discovery")
    )


async def catalog(client: Gateway) -> dict[str, Data]:
    try:
        async with asyncio.timeout(3 if client.endpoint.type == "ollama" else 8):
            rows = await client.models()
    except TimeoutError:
        raise Failure("discovery timeout") from None
    secret = (
        os.getenv(client.endpoint.api_key_env or "") or client.endpoint._saved_key or ""
    )
    listing = {
        r["id"]: r
        for r in rows
        if re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.:/+@-]{0,254}", r["id"])
        and r.get("active") is not False
        and not (secret and secret in r["id"])
    }

    if (
        client.endpoint.base_url.rstrip("/")
        == "https://generativelanguage.googleapis.com/v1beta/openai"
    ):
        # A successful list can be incomplete. Only query known free model metadata.
        listed = {mid.removeprefix("models/") for mid in listing}
        for mid in sorted(FREE_GEMMA - listed):
            try:
                async with asyncio.timeout(3):
                    row = await client.request("models/" + mid)
            except (TimeoutError, Failure) as exc:
                if isinstance(exc, Failure) and str(exc) == "HTTP 404":
                    continue
                break
            if (
                row.get("id") in (mid, "models/" + mid)
                and row.get("active") is not False
            ):
                listing[row["id"]] = row
    return listing


async def add_key(
    cfg: Settings, source: str, provider: Callable[[str], Provider]
) -> dict[str, Data]:
    endpoint = cfg.providers.get(source)
    if not endpoint or not endpoint.api_key_env:
        raise Failure("Choose a provider with api_key_env configured, e.g. /key groq")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            key = getpass.getpass(
                f"API key for {urlsplit(endpoint.base_url).netloc} (hidden): "
            ).strip()
    except (getpass.GetPassWarning, EOFError, OSError):
        raise Failure("Hidden input requires a terminal") from None
    return await validate_key(cfg, source, provider, key)


async def validate_key(
    cfg: Settings, source: str, provider: Callable[[str], Provider], key: str
) -> dict[str, Data]:
    endpoint = cfg.providers[source]
    env = endpoint.api_key_env
    client = client_for(cfg, source, provider)
    if not env or not client:
        raise Failure("Model discovery unavailable")
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        raise Failure("Missing or invalid key")
    previous = os.environ.get(env)
    os.environ[env] = key
    try:
        return await catalog(client)
    except BaseException:
        if previous is None:
            os.environ.pop(env, None)
        else:
            os.environ[env] = previous
        raise


def detected(source: str, mid: str, row: Data, native: bool) -> Profile:
    if native:
        coder = "coder" in mid.lower().split("/")[-1].split(":")[0]
        coder3 = mid.lower().split("/")[-1].split("-instruct")[0] == "qwen2.5-coder:3b"
        return Profile(
            provider=source,
            model_id=mid,
            stream_artifacts=coder3,
            context=12288 if coder3 else 6144 if coder else 4096,
            output=4096 if coder3 else 1536 if coder else 768,
            history_result_bytes=768,
            structured=True,
            reasoning="none"
            if mid.lower().split("/")[-1].startswith("qwen3:")
            else None,
        )
    window = row.get("context_window", row.get("context_length"))
    context = min(window, 131072) if type(window) is int and window >= 2048 else 16384
    return Profile(
        provider=source, model_id=mid, context=context, output=min(2048, context // 4)
    )


# Discovery does not report billing eligibility. Keep the hosted list explicit.
FREE_GEMMA = {"gemma-4-26b-a4b-it", "gemma-4-31b-it"}


def free_profile(cfg: Settings, m: Profile, row: Data) -> bool:
    endpoint = cfg.providers[m.provider]
    url = urlsplit(endpoint.base_url)
    if endpoint.base_url.rstrip("/") == "https://www.freeai.com/api/v1":
        return row.get("free", m.model_id.endswith(":free")) is True
    if url.hostname == "generativelanguage.googleapis.com":
        return m.model_id.removeprefix("models/") in FREE_GEMMA
    if url.hostname not in {"localhost", "127.0.0.1", "::1"}:
        return False
    if endpoint.type != "ollama" and m.provider != "local":
        return False
    return not (
        row.get("remote_model")
        or row.get("remote_host")
        or re.search(r"(?:^|[-:])cloud(?:[-:]|$)", m.model_id, re.I)
    )


def short_name(mid: str) -> str:
    if mid in {"auto/coding:free", "auto/chat:free", "auto/reasoning:free"}:
        return "fa-" + mid.split("/")[1].split(":")[0]
    leaf = mid.rsplit("/", 1)[-1].lower().removesuffix(":latest")
    if match := re.fullmatch(r"gemma-4-(\d+)b(?:-a\d+b)?-it", leaf):
        return "g4-" + match[1] + "b"
    stem = re.sub(r"[^a-z0-9]+", "-", leaf).strip("-")
    return stem[:16].rstrip("-") or "model"


def build_picker(cfg: Settings, listings: dict[str, dict[str, Data]]) -> None:
    cfg._short.clear()
    for alias in sorted(cfg.models):
        m = cfg.models[alias]
        ids = listings.get(m.provider, {})
        row = ids.get(m.model_id, ids.get(m.model_id + ":latest"))
        if row is None or not free_profile(cfg, m, row):
            continue
        short = alias
        if alias in cfg._detected or len(alias) > 16:
            base = short_name(m.model_id)
            short = base
            suffix = hashlib.sha256(alias.encode()).hexdigest()[:5]
            n = 0
            while short in cfg.models or short in cfg._short:
                n += 1
                short = f"{base[:10]}-{suffix}" + (str(n) if n > 1 else "")
        cfg._short[short] = alias


async def availability(
    cfg: Settings,
    provider: Callable[[str], Provider],
    *,
    active: str = "",
    verified: dict[str, dict[str, Data]] | None = None,
) -> dict[str, str]:
    listings = dict(verified or {})
    errors: dict[str, str] = {}

    # Reuse the native catalog for the same unauthenticated Ollama /v1 mirror.
    mirrors = {
        source: native
        for source, p in cfg.providers.items()
        for native, other in cfg.providers.items()
        if p.type != "ollama"
        and other.type == "ollama"
        and not p.api_key_env
        and not other.api_key_env
        and p.base_url.rstrip("/").endswith("/v1")
        and p.base_url.rstrip("/")[:-3] + "/api" == other.base_url.rstrip("/")
    }

    async def refresh(source: str) -> None:
        p = cfg.providers[source]
        if source in listings:
            return
        if p.api_key_env:
            if not os.getenv(p.api_key_env) and not p._saved_key:
                errors[source] = "key required"
                return
        elif urlsplit(p.base_url).hostname not in {"localhost", "127.0.0.1", "::1"}:
            return
        client = client_for(cfg, source, provider)
        if client:
            try:
                listings[source] = await catalog(client)
            except Failure as exc:
                errors[source] = f"discovery unavailable ({exc})"

    await asyncio.gather(*(refresh(n) for n in cfg.providers if n not in mirrors))
    for source, native in mirrors.items():
        if native in listings:
            listings[source] = listings[native]
        else:
            await refresh(source)
    for alias in list(cfg._detected):
        m = cfg.models[alias]
        if (
            alias != active
            and m.provider in listings
            and m.model_id not in listings[m.provider]
        ):
            cfg._detected.remove(alias)
            del cfg.models[alias]
    configured = {(m.provider, m.model_id) for m in cfg.models.values()}
    for source, p in cfg.providers.items():
        if source in mirrors and mirrors[source] in listings:
            continue
        for mid, row in sorted(listings.get(source, {}).items()):
            if (source, mid) in configured or (
                mid.endswith(":latest") and (source, mid[:-7]) in configured
            ):
                continue
            alias = f"{source}:{mid}"
            if alias not in cfg.models:
                cfg.models[alias] = detected(source, mid, row, p.type == "ollama")
                cfg._detected.add(alias)
    statuses = {}
    for alias, m in cfg.models.items():
        ids = listings.get(m.provider)
        if ids is None:
            statuses[alias] = errors.get(m.provider, "configured")
        elif m.model_id in ids or m.model_id + ":latest" in ids:
            statuses[alias] = "available"
        else:
            statuses[alias] = "not listed"
    build_picker(cfg, listings)
    cfg._discovery_notes.clear()
    for source, p in cfg.providers.items():
        if p.base_url.rstrip("/") == "https://www.freeai.com/api/v1":
            if source in listings:
                count = sum(
                    cfg.models[n].provider == source for n in cfg.visible().values()
                )
                cfg._discovery_notes[source] = (
                    f"FreeAI · {count} free profiles. FreeAI can route requests to another model."
                )
            elif source in errors and errors[source] != "key required":
                cfg._discovery_notes[source] = "FreeAI · " + errors[source]
            continue
        if urlsplit(p.base_url).hostname != "generativelanguage.googleapis.com":
            continue
        if source in errors:
            cfg._discovery_notes[source] = (
                "Gemini · " + errors[source] + ". Connect with /key " + source + "."
            )
        elif source in listings:
            matches = [
                short
                for short, alias in cfg.visible().items()
                if cfg.models[alias].provider == source
            ]
            if matches:
                cfg._discovery_notes[source] = (
                    "Gemini · Free profiles available · " + ", ".join(matches)
                )
            else:
                cfg._discovery_notes[source] = (
                    f"Gemini · Authenticated. No matching free Gemma models confirmed among {len(listings[source])} catalog entries. Check AI Studio project access or retry /models."
                )

    return statuses


def missing(cfg: Settings, name: str, statuses: dict[str, str]) -> str:
    if statuses.get(name) != "not listed":
        return ""
    m = cfg.models[name]
    server = (
        "local server"
        if urlsplit(cfg.providers[m.provider].base_url).hostname
        in {"localhost", "127.0.0.1", "::1"}
        else m.provider
    )
    return f"{m.model_id} is not listed by the {server}. Try /models.\n"
