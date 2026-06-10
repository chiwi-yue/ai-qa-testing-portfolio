from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
import os
import time
from typing import Iterator


@dataclass
class NoOpTrace:
    name: str
    events: list[dict] = field(default_factory=list)

    def event(self, name: str, metadata: dict | None = None) -> None:
        self.events.append({"name": name, "metadata": metadata or {}})


@dataclass(frozen=True)
class TracePayload:
    question: str
    answer: str
    sources: list[str]
    confidence: str
    latency_ms: int
    token_usage: dict[str, int]


class LangfuseObserver:
    """Langfuse wrapper with a no-op fallback for local tests."""

    def __init__(self) -> None:
        self.client = self._create_client()

    @contextmanager
    def trace(self, name: str) -> Iterator[NoOpTrace]:
        if self.client is None:
            trace = NoOpTrace(name=name)
            yield trace
            return

        trace = self.client.trace(name=name)
        yield trace

    def record_document_qa(self, payload: TracePayload) -> NoOpTrace | None:
        with self.trace("document-qa") as trace:
            trace.event(
                "retrieval",
                {
                    "question": payload.question,
                    "sources": payload.sources,
                    "confidence": payload.confidence,
                },
            )
            trace.event(
                "response",
                {
                    "answer": payload.answer,
                    "latency_ms": payload.latency_ms,
                    "token_usage": payload.token_usage,
                },
            )
            return trace if isinstance(trace, NoOpTrace) else None

    def _create_client(self):
        if not os.getenv("LANGFUSE_PUBLIC_KEY") or not os.getenv("LANGFUSE_SECRET_KEY"):
            return None

        try:
            from langfuse import Langfuse
        except ImportError:
            return None

        try:
            return Langfuse()
        except Exception:
            return None


def estimate_token_usage(question: str, answer: str) -> dict[str, int]:
    prompt_tokens = _rough_token_count(question)
    completion_tokens = _rough_token_count(answer)
    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
    }


def now_ms() -> int:
    return int(time.perf_counter() * 1000)


def _rough_token_count(text: str) -> int:
    return len(text.split())
