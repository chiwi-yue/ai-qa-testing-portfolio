from ai_qa_toolkit.langchain_qa import document_qa


def test_document_qa_answers_from_retrieved_context(sample_documents):
    answer = document_qa("When is support available?", sample_documents)

    assert "Support Hours" in answer
    assert "Monday to Friday" in answer
