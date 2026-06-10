from pathlib import Path

from ai_qa_toolkit.document_qa import answer_question, format_result


ROOT = Path(__file__).resolve().parents[1]


def test_document_qa_cli_result_is_grounded_in_retrieved_source():
    result = answer_question("How are refunds processed?", ROOT / "sample_docs")

    assert "Refund Policy" in result.answer
    assert "original payment method" in result.answer
    assert result.sources[0] == "refund_policy.md"
    assert result.confidence == "high"


def test_document_qa_returns_low_confidence_for_missing_information():
    result = answer_question("What is the bicycle warranty?", ROOT / "sample_docs")

    assert result.answer == "I do not know."
    assert result.sources == []
    assert result.confidence == "low"


def test_document_qa_flags_conflicting_refund_policy():
    result = answer_question("What is the refund policy?", ROOT / "sample_docs")

    assert result.answer.startswith("Conflicting source documents found:")
    assert "conflicting return windows" in result.answer
    assert result.sources == ["conflicting_refund_policy.md", "refund_policy.md"]
    assert result.confidence == "low"


def test_document_qa_runs_without_langfuse_credentials(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)

    result = answer_question("How are refunds processed?", ROOT / "sample_docs")

    assert result.answer.startswith("Based on Refund Policy")
    assert result.sources


def test_document_qa_formats_cli_output():
    result = answer_question("How are refunds processed?", ROOT / "sample_docs")

    output = format_result(result)

    assert "answer:" in output
    assert "sources: refund_policy.md" in output
    assert "confidence: high" in output
