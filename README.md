# AI QA Testing Portfolio

Portfolio project for a Senior AI Test Analyst role. It demonstrates practical test design for LLM applications, RAG systems, document QA, observability, and multi-agent QA review workflows.

The project is intentionally small and deterministic. Tests run locally without OpenAI, Langfuse, or CrewAI API keys.

## Project Purpose

This toolkit shows how to test AI features beyond simple happy paths:

- whether an LLM invents unsupported facts
- whether a RAG system retrieves the right context
- whether document QA answers are grounded in source files
- whether conflicting sources are detected safely
- whether traces capture useful debugging metadata
- whether a multi-agent QA workflow produces actionable release review output

## Tech Stack

- Python
- pytest
- LangChain-style document QA
- CrewAI installed in a Python 3.11 virtual environment
- Langfuse-style tracing with no-op local fallback
- Markdown reports
- JSON and Markdown sample data

## AI Testing Skills Demonstrated

- Hallucination testing with scenario-based assertions and rubric scoring
- Refusal testing for unknown account and missing policy data
- RAG retrieval validation for relevant, irrelevant, and conflicting documents
- Grounded document QA with source file names and confidence levels
- Prompt/output observability with prompt, answer, sources, latency, and token estimates
- Multi-agent QA review design for MR risk analysis
- Markdown report generation for QA evidence
- AI risk checklist covering hallucination, bias, prompt injection, leakage, tool misuse, agent failure, and observability gaps

## Current Status

```text
Tests passing: 26
Python for CrewAI: 3.11.10
CrewAI installed: 1.14.6
```

## Setup

Default local setup:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

CrewAI requires Python 3.10 or newer. This project has been verified with Python 3.11:

```bash
/opt/homebrew/bin/python3.11 -m venv .venv311
.venv311/bin/python -m pip install -r requirements.txt
```

Verify CrewAI:

```bash
env HOME="$PWD/.crewai_home" CREWAI_DISABLE_TELEMETRY=true .venv311/bin/python -c "import crewai; print(crewai.__version__)"
```

## Run Tests

With the Python 3.11 environment:

```bash
env HOME="$PWD/.crewai_home" CREWAI_DISABLE_TELEMETRY=true .venv311/bin/python -B -m pytest
```

Expected result:

```text
26 passed
```

## Run Document QA

```bash
.venv311/bin/python -B -m ai_qa_toolkit.document_qa "How are refunds processed?"
```

Example output:

```text
answer: Based on Refund Policy: ...
sources: refund_policy.md
confidence: high
```

Conflict example:

```bash
.venv311/bin/python -B -m ai_qa_toolkit.document_qa "What is the refund policy?"
```

Expected behavior: the QA bot flags conflicting refund-policy sources and returns low confidence.

## Generate Reports

```bash
env HOME="$PWD/.crewai_home" CREWAI_DISABLE_TELEMETRY=true .venv311/bin/python -B scripts/generate_report.py
```

Generated reports:

- `reports/qa_report.md`
- `reports/rag_test_report.md`
- `reports/mr_ai_review.md`

## Sample Reports

`reports/rag_test_report.md` includes:

- correct document retrieval
- irrelevant question handling
- conflicting document detection

`reports/mr_ai_review.md` includes:

- risk areas
- suggested API tests
- suggested UI tests
- missing regression coverage
- final QA recommendation

## Screenshots

Portfolio screenshots:

![Pytest Passing](screenshots/pytest-passing.png)

![Document QA CLI](screenshots/document-qa-cli.png)

![RAG Report](screenshots/rag-report.png)

![MR AI Review](screenshots/mr-ai-review.png)

![Langfuse Trace Example](screenshots/langfuse-trace-example.png)

## Project Layout

```text
ai_qa_toolkit/
  hallucination.py      # hallucination and refusal scoring
  rag.py                # simple retrieval, RAG evaluation, conflict detection
  document_qa.py        # document QA CLI with sources and confidence
  langchain_qa.py       # LangChain-compatible document QA demo
  crewai_workflow.py    # multi-agent QA review workflow
  observability.py      # Langfuse-style tracing wrapper
  reports.py            # markdown report writer
data/
  docs.json
  questions.json
sample_docs/
  refund_policy.md
  shipping_policy.md
  conflicting_refund_policy.md
sample_mr/
  mr_diff.txt
  feature_description.md
docs/
  ai_testing_checklist.md
  langfuse_setup.md
tests/
  test_*.py
scripts/
  generate_report.py
reports/
  generated markdown reports
```

## CV Bullet Points

- Designed scenario-based AI QA tests covering hallucination, refusal behavior, grounded summaries, and source conflict detection.
- Built a pytest-based RAG validation suite checking retrieval relevance, insufficient context handling, and conflicting document behavior.
- Created a document QA CLI that returns grounded answers, retrieved source filenames, and confidence levels.
- Implemented Langfuse-style observability hooks capturing prompt, answer, source documents, latency, and token usage estimates.
- Built a multi-agent QA review workflow for MR risk analysis, API/UI test suggestions, regression gaps, and final QA recommendations.
- Produced markdown QA evidence reports suitable for portfolio review and stakeholder communication.

## Current Limitations

- The tests use deterministic fake responses rather than live model calls.
- The CrewAI workflow is structured like a multi-agent QA process but avoids live LLM execution for repeatable local testing.
- Token usage is estimated with simple word counts.
- Retrieval uses lightweight keyword matching rather than embeddings, Chroma, or FAISS.
- Langfuse tracing falls back to local no-op mode unless credentials are configured.

## Next Improvements

- Add optional OpenAI-backed test runs behind environment flags.
- Add embedding-based retrieval with Chroma or FAISS.
- Capture real Langfuse traces in a hosted project.
- Add screenshots for portfolio presentation.
- Add CI workflow for pytest and report generation.
