"""Keyless search of public pages. Never visit a result URL."""

import asyncio
import json
from html import unescape
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

import httpx
from pydantic import Field

from .config import Strict
from .workspace import Denied


class WebSearch(Strict):
    query: str = Field(max_length=300, pattern=r"^[^\x00-\x1f\x7f]+$")
    limit: int = Field(default=4, ge=1, le=8)


class Results(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.rows: list[dict[str, str]] = []
        self.field = ""
        self.tag = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if "result__a" in classes:
            url = a.get("href") or ""
            u = urlsplit(url)
            if u.hostname in (
                "duckduckgo.com",
                "www.duckduckgo.com",
            ) and u.path.startswith("/l/"):
                url = parse_qs(u.query).get("uddg", [""])[0]
            self.rows.append(dict(title="", url=url, snippet=""))
            self.field, self.tag = "title", tag
        elif "result__snippet" in classes and self.rows:
            self.field, self.tag = "snippet", tag

    def handle_data(self, data: str) -> None:
        if self.field:
            self.rows[-1][self.field] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == self.tag:
            self.field = ""


async def fetch(client: httpx.AsyncClient, url: str, params: dict[str, str]) -> str:
    async with asyncio.timeout(9), client.stream("GET", url, params=params) as r:
        if r.status_code != 200:
            return ""
        buf = bytearray()
        async for part in r.aiter_bytes(16384):
            buf.extend(part)
            if len(buf) > 800000:
                return ""
        return buf.decode("utf8", "replace")


async def web_search(
    query: str, limit: int, *, transport: httpx.AsyncBaseTransport | None = None
) -> str:
    query = query.strip()
    if not query:
        raise Denied("Empty query")
    async with httpx.AsyncClient(
        transport=transport, trust_env=False, timeout=7, follow_redirects=False
    ) as client:
        for source in ("DuckDuckGo", "Stack Overflow"):
            try:
                if source == "DuckDuckGo":
                    parser = Results()
                    parser.feed(
                        await fetch(
                            client, "https://html.duckduckgo.com/html/", {"q": query}
                        )
                    )
                    rows = parser.rows
                else:
                    body = await fetch(
                        client,
                        "https://api.stackexchange.com/2.3/search/advanced",
                        {
                            "q": query,
                            "site": "stackoverflow",
                            "sort": "relevance",
                            "pagesize": str(limit),
                        },
                    )
                    rows = [
                        dict(title=unescape(i["title"]), url=i["link"], snippet="")
                        for i in json.loads(body)["items"]
                    ]
                hits = {}
                for row in rows:
                    url = row["url"]
                    parsed = urlsplit(url)
                    if (
                        parsed.scheme not in ("http", "https")
                        or not parsed.hostname
                        or parsed.username
                        or len(url) > 700
                    ):
                        continue
                    title = " ".join(row["title"].split())[:150]
                    if title:
                        hits[url] = dict(
                            title=title,
                            url=url,
                            snippet=" ".join(row["snippet"].split())[:280],
                        )
                    if len(hits) >= limit:
                        break
                if hits:
                    return json.dumps(
                        dict(source=source, untrusted_results=list(hits.values())),
                        ensure_ascii=False,
                        separators=(",", ":"),
                    )
            except (httpx.HTTPError, TimeoutError, ValueError, KeyError, TypeError):
                continue
    raise Denied(
        "No usable web results. Search unavailable or no matches. Do not invent sources."
    )
