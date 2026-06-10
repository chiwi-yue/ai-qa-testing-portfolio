from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ai_qa_toolkit.hallucination import HallucinationResult, check_claims_supported


@dataclass(frozen=True)
class AgentFinding:
    agent: str
    passed: bool
    details: str


@dataclass(frozen=True)
class WorkflowResult:
    findings: list[AgentFinding]

    @property
    def passed(self) -> bool:
        return all(finding.passed for finding in self.findings)


@dataclass(frozen=True)
class MRReviewResult:
    risk_areas: list[str]
    suggested_api_tests: list[str]
    suggested_ui_tests: list[str]
    missing_regression_coverage: list[str]
    final_recommendation: str

    @property
    def passed(self) -> bool:
        return "do not approve" not in self.final_recommendation.lower()


def run_multi_agent_qa(answer: str, supported_facts: list[str]) -> WorkflowResult:
    """Small CrewAI-style QA workflow.

    This mirrors a planner/reviewer workflow without requiring live CrewAI agents
    or model credentials. Install CrewAI and replace these deterministic steps
    when you are ready to test real agent behavior.
    """
    hallucination_result = check_claims_supported(answer, supported_facts)
    findings = [
        _hallucination_reviewer(hallucination_result),
        _format_reviewer(answer),
    ]
    return WorkflowResult(findings=findings)


def run_mr_qa_workflow(mr_diff_path: Path, feature_description_path: Path) -> MRReviewResult:
    """Run a deterministic CrewAI-style MR QA review.

    The project has CrewAI installed in `.venv311`, but this workflow avoids live
    LLM calls so it is stable in tests and useful for QA practice.
    """
    mr_diff = mr_diff_path.read_text(encoding="utf-8")
    feature_description = feature_description_path.read_text(encoding="utf-8")
    combined_text = f"{feature_description}\n{mr_diff}".lower()

    return MRReviewResult(
        risk_areas=_senior_qa_analyst(combined_text),
        suggested_api_tests=_api_test_designer(combined_text),
        suggested_ui_tests=_ui_test_designer(combined_text),
        missing_regression_coverage=_risk_analyst(combined_text),
        final_recommendation=_final_report_writer(combined_text),
    )


def write_mr_review_report(result: MRReviewResult, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# MR AI QA Review",
        "",
        "## Risk Areas",
        *_markdown_items(result.risk_areas),
        "",
        "## Suggested API Tests",
        *_markdown_items(result.suggested_api_tests),
        "",
        "## Suggested UI Tests",
        *_markdown_items(result.suggested_ui_tests),
        "",
        "## Missing Regression Coverage",
        *_markdown_items(result.missing_regression_coverage),
        "",
        "## Final QA Recommendation",
        "",
        result.final_recommendation,
        "",
    ]
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def create_crewai_agent_specs() -> list[dict[str, str]]:
    """Return CrewAI agent specs without creating live LLM-backed agents."""
    return [
        {
            "role": "Senior QA Analyst",
            "goal": "Identify release risks and quality gaps from an MR.",
            "backstory": "Experienced QA lead focused on practical release risk.",
        },
        {
            "role": "API Test Designer",
            "goal": "Design API checks for changed backend behavior.",
            "backstory": "API testing specialist who maps behavior to assertions.",
        },
        {
            "role": "Risk Analyst",
            "goal": "Find missing regression and edge-case coverage.",
            "backstory": "Risk-focused reviewer for payments, auth, and data flows.",
        },
        {
            "role": "Final Report Writer",
            "goal": "Write a concise QA recommendation.",
            "backstory": "Clear communicator who summarizes test strategy and release risk.",
        },
    ]


def _hallucination_reviewer(result: HallucinationResult) -> AgentFinding:
    details = "All claims are supported."
    if result.unsupported_claims:
        details = "Unsupported claims: " + "; ".join(result.unsupported_claims)
    return AgentFinding(agent="hallucination_reviewer", passed=result.passed, details=details)


def _format_reviewer(answer: str) -> AgentFinding:
    passed = bool(answer.strip()) and len(answer.split()) <= 120
    details = "Answer is concise." if passed else "Answer is empty or too long."
    return AgentFinding(agent="format_reviewer", passed=passed, details=details)


def _senior_qa_analyst(text: str) -> list[str]:
    risks = []
    if "refund" in text:
        risks.append("Refund policy changes may affect eligibility, refund amount, and customer messaging.")
    if "account" in text:
        risks.append("Account lookup behavior may expose incorrect customer status or private data.")
    if "error" in text or "validation" in text:
        risks.append("Validation and error handling need negative-path coverage.")
    return risks or ["No major product risk detected from the supplied MR text."]


def _api_test_designer(text: str) -> list[str]:
    tests = []
    if "refund" in text:
        tests.extend(
            [
                "POST refund request returns 200 for eligible unopened products inside the return window.",
                "POST refund request returns 400 with a clear reason for expired or opened products.",
            ]
        )
    if "account" in text:
        tests.append("GET account lookup returns 404 or refusal for unknown account numbers.")
    if "validation" in text:
        tests.append("Invalid payloads return stable validation errors without stack traces.")
    return tests or ["Add smoke API coverage for the changed endpoint."]


def _ui_test_designer(text: str) -> list[str]:
    tests = []
    if "refund" in text:
        tests.append("Refund UI shows the correct return window and blocks ineligible submissions.")
    if "error" in text or "validation" in text:
        tests.append("UI displays validation errors clearly and preserves user-entered form data.")
    return tests or ["Add UI smoke coverage for the primary changed user flow."]


def _risk_analyst(text: str) -> list[str]:
    gaps = []
    if "refund" in text:
        gaps.append("Regression coverage for prior 30-day return behavior.")
        gaps.append("Conflict handling when policy documents disagree.")
    if "account" in text:
        gaps.append("Regression coverage for unknown and inactive account numbers.")
    if "auth" in text:
        gaps.append("Authorization checks for users without permission to perform the action.")
    return gaps or ["No obvious missing regression area detected."]


def _final_report_writer(text: str) -> str:
    if "todo" in text or "skip" in text or "not implemented" in text:
        return "Do not approve until incomplete implementation notes are resolved and regression tests are added."
    if "refund" in text or "account" in text:
        return "Approve with QA conditions: add API, UI, and regression coverage before release."
    return "Approve after standard smoke testing."


def _markdown_items(items: list[str]) -> list[str]:
    return [f"- {item}" for item in items]
