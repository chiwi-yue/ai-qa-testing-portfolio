from pathlib import Path

from ai_qa_toolkit.crewai_workflow import (
    create_crewai_agent_specs,
    run_mr_qa_workflow,
    run_multi_agent_qa,
    write_mr_review_report,
)


ROOT = Path(__file__).resolve().parents[1]


def test_multi_agent_workflow_passes_supported_answer():
    result = run_multi_agent_qa(
        "Support is available Monday to Friday from 9 AM to 5 PM Brisbane time.",
        ["Support is available Monday to Friday from 9 AM to 5 PM Brisbane time"],
    )

    assert result.passed
    assert [finding.agent for finding in result.findings] == [
        "hallucination_reviewer",
        "format_reviewer",
    ]


def test_crewai_agent_specs_include_expected_qa_roles():
    specs = create_crewai_agent_specs()

    assert [spec["role"] for spec in specs] == [
        "Senior QA Analyst",
        "API Test Designer",
        "Risk Analyst",
        "Final Report Writer",
    ]


def test_mr_qa_workflow_produces_release_review_sections():
    result = run_mr_qa_workflow(
        ROOT / "sample_mr" / "mr_diff.txt",
        ROOT / "sample_mr" / "feature_description.md",
    )

    assert "Refund policy changes" in result.risk_areas[0]
    assert any("POST refund request returns 200" in item for item in result.suggested_api_tests)
    assert any("Refund UI" in item for item in result.suggested_ui_tests)
    assert any("30-day return behavior" in item for item in result.missing_regression_coverage)
    assert result.final_recommendation == (
        "Approve with QA conditions: add API, UI, and regression coverage before release."
    )


def test_mr_qa_workflow_writes_markdown_report(tmp_path):
    result = run_mr_qa_workflow(
        ROOT / "sample_mr" / "mr_diff.txt",
        ROOT / "sample_mr" / "feature_description.md",
    )

    report_path = write_mr_review_report(result, tmp_path / "mr_ai_review.md")

    content = report_path.read_text(encoding="utf-8")
    assert "# MR AI QA Review" in content
    assert "## Suggested API Tests" in content
    assert "## Final QA Recommendation" in content
