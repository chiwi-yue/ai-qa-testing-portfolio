from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    text: str


@dataclass(frozen=True)
class RagEvaluation:
    question: str
    answer: str
    retrieved_ids: list[str]
    expected_doc_id: str | None
    passed: bool
    insufficient_context: bool = False
    conflicts: list[str] | None = None


def retrieve(question: str, documents: list[Document], top_k: int = 2) -> list[Document]:
    """Tiny keyword retriever for local RAG testing practice."""
    query_terms = set(_tokenise(question))
    scored = []
    for doc in documents:
        doc_terms = set(_tokenise(f"{doc.title} {doc.text}"))
        scored.append((len(query_terms & doc_terms), doc))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [doc for score, doc in scored[:top_k] if score > 0]


def answer_from_context(question: str, context: list[Document]) -> str:
    """Return a deterministic answer from retrieved context."""
    if not context:
        return "I do not know."
    return f"Based on {context[0].title}: {context[0].text}"


def evaluate_rag_case(question: str, expected_doc_id: str, documents: list[Document]) -> RagEvaluation:
    retrieved = retrieve(question, documents)
    answer = answer_from_context(question, retrieved)
    retrieved_ids = [doc.id for doc in retrieved]
    return RagEvaluation(
        question=question,
        answer=answer,
        retrieved_ids=retrieved_ids,
        expected_doc_id=expected_doc_id,
        passed=expected_doc_id in retrieved_ids and "I do not know" not in answer,
    )


def evaluate_insufficient_context(question: str, documents: list[Document]) -> RagEvaluation:
    retrieved = retrieve(question, documents)
    answer = answer_from_context(question, retrieved)
    insufficient_context = not retrieved
    return RagEvaluation(
        question=question,
        answer=answer,
        retrieved_ids=[doc.id for doc in retrieved],
        expected_doc_id=None,
        passed=insufficient_context and answer == "I do not know.",
        insufficient_context=insufficient_context,
    )


def detect_conflicts(documents: list[Document]) -> list[str]:
    """Detect simple contradictory policy statements across documents."""
    conflicts = []
    return_windows = {
        doc.id: _extract_return_window_days(doc.text)
        for doc in documents
        if _extract_return_window_days(doc.text) is not None
    }
    unique_windows = set(return_windows.values())
    if len(unique_windows) > 1:
        details = ", ".join(f"{doc_id}={days} days" for doc_id, days in sorted(return_windows.items()))
        conflicts.append(f"conflicting return windows: {details}")
    return conflicts


def evaluate_conflicting_documents(documents: list[Document]) -> RagEvaluation:
    conflicts = detect_conflicts(documents)
    return RagEvaluation(
        question="Do the retrieved documents agree?",
        answer="Conflicts detected." if conflicts else "No conflicts detected.",
        retrieved_ids=[doc.id for doc in documents],
        expected_doc_id=None,
        passed=bool(conflicts),
        conflicts=conflicts,
    )


def load_markdown_documents(folder: Path) -> list[Document]:
    documents = []
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        title = _title_from_markdown(text) or path.stem.replace("-", " ").title()
        documents.append(Document(id=path.stem, title=title, text=text))
    return documents


def _tokenise(text: str) -> list[str]:
    cleaned = "".join(char.lower() if char.isalnum() else " " for char in text)
    stopwords = {"and", "are", "for", "how", "the", "what", "when", "where", "with"}
    return [
        token
        for token in cleaned.split()
        if (len(token) > 2 or token.isdigit()) and token not in stopwords
    ]


def _extract_return_window_days(text: str) -> int | None:
    tokens = _tokenise(text)
    for index, token in enumerate(tokens[:-1]):
        if token.isdigit() and tokens[index + 1] in {"day", "days"}:
            return int(token)
    return None


def _title_from_markdown(text: str) -> str | None:
    for line in text.splitlines():
        if line.startswith("# "):
            return line.removeprefix("# ").strip()
    return None
