from ai_qa_toolkit.reports import ReportCase, write_markdown_report


def test_write_markdown_report(tmp_path):
    output_path = write_markdown_report(
        [
            ReportCase(name="hallucination", passed=True, details="No unsupported claims"),
            ReportCase(name="rag", passed=False, details="Missing expected document"),
        ],
        tmp_path / "qa_report.md",
    )

    content = output_path.read_text(encoding="utf-8")
    assert "# AI QA Test Report" in content
    assert "Passed: 1/2" in content
    assert "| rag | FAIL | Missing expected document |" in content
