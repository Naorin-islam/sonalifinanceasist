"""Ollama HTTP client for local generation (/api/chat) and embeddings (/api/embed)."""
import asyncio
import json
import logging
import math
import re
from collections.abc import AsyncIterator

import httpx

from ..core.config import Settings, get_settings

log = logging.getLogger("llm")

THINK_RE = re.compile(r"<think>.*?</think>\s*", re.S)


class LLMUnavailable(Exception):
    pass


def strip_think(text: str) -> str:
    text = THINK_RE.sub("", text)
    if "<think>" in text:  # unterminated reasoning block
        text = text.split("<think>")[0]
    return text.strip()


class OllamaClient:
    def __init__(self, settings: Settings | None = None, client: httpx.AsyncClient | None = None):
        self.s = settings or get_settings()
        timeout = httpx.Timeout(self.s.llm_timeout_seconds, connect=5)
        key = self.s.ollama_api_key.get_secret_value()
        self._client = client or httpx.AsyncClient(base_url=self.s.ollama_base_url, timeout=timeout,
                                                   headers={"Authorization": f"Bearer {key}"} if key else None)
        # a separate client, so the key never reaches the embedding server
        self._embed_client = self._client if client or not self.s.embedding_base_url else httpx.AsyncClient(
            base_url=self.s.embedding_base_url, timeout=timeout)
        self._sem = asyncio.Semaphore(self.s.llm_max_concurrency)

    async def aclose(self):
        await self._client.aclose()
        if self._embed_client is not self._client:
            await self._embed_client.aclose()

    # ---------------- embeddings
    async def embed(self, texts: list[str]) -> list[list[float]]:
        try:
            r = await self._embed_client.post("/api/embed", json={"model": self.s.embedding_model, "input": texts,
                                                             "keep_alive": self.s.llm_keep_alive})
            r.raise_for_status()
        except httpx.HTTPError as e:
            raise LLMUnavailable(f"embedding failed: {type(e).__name__}") from e
        vecs = r.json()["embeddings"]
        out = []
        for v in vecs:
            n = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / n for x in v])
        return out

    # ---------------- generation
    def _payload(self, system: str, user: str, stream: bool) -> dict:
        return {"model": self.s.llm_model, "stream": stream, "think": False, "keep_alive": self.s.llm_keep_alive,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                "options": {"temperature": self.s.llm_temperature, "top_p": 0.9, "num_ctx": self.s.llm_num_ctx,
                            "num_predict": self.s.llm_max_tokens}}

    async def generate(self, system: str, user: str) -> str:
        async with self._sem:
            try:
                r = await self._client.post("/api/chat", json=self._payload(system, user, False))
                r.raise_for_status()
            except httpx.HTTPError as e:
                raise LLMUnavailable(f"generation failed: {type(e).__name__}") from e
        return strip_think(r.json()["message"]["content"])

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        async with self._sem:
            try:
                async with self._client.stream("POST", "/api/chat", json=self._payload(system, user, True)) as r:
                    r.raise_for_status()
                    in_think = False
                    async for line in r.aiter_lines():
                        if not line:
                            continue
                        msg = json.loads(line)
                        piece = msg.get("message", {}).get("content", "")
                        if "<think>" in piece:
                            in_think = True
                        if in_think:
                            if "</think>" in piece:
                                in_think, piece = False, piece.split("</think>", 1)[1]
                            else:
                                continue
                        if piece:
                            yield piece
                        if msg.get("done"):
                            break
            except httpx.HTTPError as e:
                raise LLMUnavailable(f"generation failed: {type(e).__name__}") from e

    async def health(self) -> bool:
        try:
            for client, want in ((self._client, self.s.llm_model), (self._embed_client, self.s.embedding_model)):
                r = await client.get("/api/tags", timeout=5)
                r.raise_for_status()
                if not any(m["name"] == want or m["name"].startswith(want + ":") for m in r.json()["models"]):
                    return False
            return True
        except Exception:
            return False

    async def warm_up(self) -> None:
        try:
            await self.embed(["warm up"])
            r = await self._client.post("/api/chat", json={**self._payload("Reply OK.", "ping", False),
                                                           "options": {"num_predict": 1}})
            r.raise_for_status()
        except Exception as e:  # warm-up is best effort; readiness reports the real state
            log.warning("model warm-up failed: %s", type(e).__name__)
