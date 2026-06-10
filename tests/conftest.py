from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_qa_toolkit.rag import Document


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sample_documents() -> list[Document]:
    raw_docs = json.loads((ROOT / "data" / "docs.json").read_text(encoding="utf-8"))
    return [Document(**doc) for doc in raw_docs]


@pytest.fixture
def sample_questions() -> list[dict]:
    return json.loads((ROOT / "data" / "questions.json").read_text(encoding="utf-8"))
