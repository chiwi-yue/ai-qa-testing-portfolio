from ai_qa_toolkit.observability import LangfuseObserver, TracePayload, estimate_token_usage


def test_langfuse_observer_has_noop_fallback():
    observer = LangfuseObserver()

    with observer.trace("sample-test") as trace:
        trace.event("assertion", {"passed": True})

    if observer.client is None:
        assert trace.events == [{"name": "assertion", "metadata": {"passed": True}}]


def test_document_qa_trace_payload_records_noop_events(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)
    observer = LangfuseObserver()

    trace = observer.record_document_qa(
        TracePayload(
            question="How are refunds processed?",
            answer="Refunds are processed to the original payment method.",
            sources=["refund_policy.md"],
            confidence="high",
            latency_ms=12,
            token_usage={"prompt_tokens": 4, "completion_tokens": 8, "total_tokens": 12},
        )
    )

    assert trace is not None
    assert trace.name == "document-qa"
    assert trace.events[0]["name"] == "retrieval"
    assert trace.events[0]["metadata"]["sources"] == ["refund_policy.md"]
    assert trace.events[1]["name"] == "response"
    assert trace.events[1]["metadata"]["latency_ms"] == 12


def test_estimate_token_usage_returns_prompt_completion_and_total():
    usage = estimate_token_usage("hello world", "short answer here")

    assert usage == {
        "prompt_tokens": 2,
        "completion_tokens": 3,
        "total_tokens": 5,
    }
