from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from ai_qa_toolkit.observability import LangfuseObserver, TracePayload, estimate_token_usage, now_ms
from ai_qa_toolkit.rag import Document, answer_from_context, detect_conflicts, load_markdown_documents, retrieve


ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class DocumentQAResult:
    answer: str
    sources: list[str]
    confidence: str


def answer_question(question: str, docs_folder: Path | None = None) -> DocumentQAResult:
    start_ms = now_ms()
    docs_folder = docs_folder or ROOT / "sample_docs"
    documents = load_markdown_documents(docs_folder)
    retrieved = retrieve(question, documents)

    if not retrieved:
        result = DocumentQAResult(
            answer="I do not know.",
            sources=[],
            confidence="low",
        )
        _trace_document_qa(question, result, start_ms)
        return result

    conflicts = detect_conflicts(retrieved)
    if conflicts:
        result = DocumentQAResult(
            answer="Conflicting source documents found: " + "; ".join(conflicts),
            sources=[_source_filename(doc) for doc in retrieved],
            confidence="low",
        )
        _trace_document_qa(question, result, start_ms)
        return result

    answer = answer_from_context(question, retrieved)
    result = DocumentQAResult(
        answer=answer,
        sources=[_source_filename(doc) for doc in retrieved],
        confidence=_confidence(question, retrieved),
    )
    _trace_document_qa(question, result, start_ms)
    return result


def format_result(result: DocumentQAResult) -> str:
    sources = ", ".join(result.sources) if result.sources else "none"
    return "\n".join(
        [
            f"answer: {result.answer}",
            f"sources: {sources}",
            f"confidence: {result.confidence}",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask a question against sample markdown docs.")
    parser.add_argument("question", help="Question to answer")
    args = parser.parse_args()

    print(format_result(answer_question(args.question)))


def _confidence(question: str, retrieved: list[Document]) -> str:
    if not retrieved:
        return "low"
    top_score = _overlap_score(question, retrieved[0])
    if top_score >= 2:
        return "high"
    return "medium"


def _overlap_score(question: str, document: Document) -> int:
    question_terms = set(_tokenise_for_confidence(question))
    doc_terms = set(_tokenise_for_confidence(f"{document.title} {document.text}"))
    return len(question_terms & doc_terms)


def _tokenise_for_confidence(text: str) -> list[str]:
    cleaned = "".join(char.lower() if char.isalnum() else " " for char in text)
    stopwords = {"and", "are", "for", "how", "the", "what", "when", "where", "with"}
    return [token for token in cleaned.split() if len(token) > 2 and token not in stopwords]


def _source_filename(document: Document) -> str:
    return f"{document.id}.md"


def _trace_document_qa(question: str, result: DocumentQAResult, start_ms: int) -> None:
    observer = LangfuseObserver()
    observer.record_document_qa(
        TracePayload(
            question=question,
            answer=result.answer,
            sources=result.sources,
            confidence=result.confidence,
            latency_ms=max(now_ms() - start_ms, 0),
            token_usage=estimate_token_usage(question, result.answer),
        )
    )


if __name__ == "__main__":
    main()
