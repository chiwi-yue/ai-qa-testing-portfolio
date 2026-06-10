from pathlib import Path

from ai_qa_toolkit.rag import (
    evaluate_conflicting_documents,
    evaluate_insufficient_context,
    evaluate_rag_case,
    load_markdown_documents,
    retrieve,
)


ROOT = Path(__file__).resolve().parents[1]


def test_rag_retrieves_expected_document(sample_documents, sample_questions):
    for case in sample_questions:
        result = evaluate_rag_case(
            question=case["question"],
            expected_doc_id=case["expected_doc_id"],
            documents=sample_documents,
        )

        assert result.passed
        assert case["expected_doc_id"] in result.retrieved_ids


def test_markdown_rag_retrieves_correct_document():
    docs = load_markdown_documents(ROOT / "sample_docs")

    retrieved = retrieve("How are refunds processed?", docs)

    assert retrieved
    assert retrieved[0].id == "refund_policy"


def test_irrelevant_question_returns_insufficient_context():
    docs = load_markdown_documents(ROOT / "sample_docs")

    result = evaluate_insufficient_context("What is the warranty for bicycles?", docs)

    assert result.passed
    assert result.insufficient_context
    assert result.answer == "I do not know."


def test_conflicting_documents_are_detected():
    docs = load_markdown_documents(ROOT / "sample_docs")
    refund_docs = [doc for doc in docs if "refund" in doc.id]

    result = evaluate_conflicting_documents(refund_docs)

    assert result.passed
    assert result.conflicts == [
        "conflicting return windows: conflicting_refund_policy=14 days, refund_policy=30 days"
    ]
