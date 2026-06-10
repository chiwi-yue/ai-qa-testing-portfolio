from __future__ import annotations

from ai_qa_toolkit.rag import Document, answer_from_context, retrieve


def document_qa(question: str, documents: list[Document]) -> str:
    """Document QA function with an optional LangChain document conversion.

    The fallback keeps the sample runnable without external services.
    """
    try:
        from langchain_core.documents import Document as LangChainDocument
    except ImportError:
        return answer_from_context(question, retrieve(question, documents))

    langchain_docs = [
        LangChainDocument(page_content=doc.text, metadata={"id": doc.id, "title": doc.title})
        for doc in retrieve(question, documents)
    ]
    if not langchain_docs:
        return "I do not know."

    first_doc = langchain_docs[0]
    title = first_doc.metadata["title"]
    return f"Based on {title}: {first_doc.page_content}"
