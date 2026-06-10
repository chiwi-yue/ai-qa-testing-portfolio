# Langfuse Setup

This project traces document QA calls through `LangfuseObserver`.

By default, tracing uses a no-op local fallback so tests run without credentials.

## Environment Variables

Set these variables to send traces to Langfuse:

```bash
export LANGFUSE_PUBLIC_KEY="your-public-key"
export LANGFUSE_SECRET_KEY="your-secret-key"
export LANGFUSE_HOST="https://cloud.langfuse.com"
```

For local practice, leave them unset. The test suite will still pass.

## What Is Traced

`python3 -m ai_qa_toolkit.document_qa "question here"` records:

- question/prompt
- retrieved source file names
- confidence
- final answer
- latency in milliseconds
- rough token usage estimate

## View Traces

When credentials are configured, open your Langfuse project and look for traces named:

```text
document-qa
```

The local deterministic implementation does not call a real LLM, so token usage is estimated from whitespace-separated words.
