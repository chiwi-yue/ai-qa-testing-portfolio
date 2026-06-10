from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ai_qa_toolkit.crewai_workflow import run_mr_qa_workflow, run_multi_agent_qa, write_mr_review_report
from ai_qa_toolkit.hallucination import check_claims_supported
from ai_qa_toolkit.rag import (
    Document,
    evaluate_conflicting_documents,
    evaluate_insufficient_context,
    evaluate_rag_case,
    load_markdown_documents,
    retrieve,
)
from ai_qa_toolkit.reports import ReportCase, write_markdown_report


def main() -> None:
    docs = [
        Document(**doc)
        for doc in json.loads((ROOT / "data" / "docs.json").read_text(encoding="utf-8"))
    ]
    questions = json.loads((ROOT / "data" / "questions.json").read_text(encoding="utf-8"))

    cases = []
    hallucination = check_claims_supported(
        "Customers can return unopened products within 30 days of delivery.",
        ["return unopened products within 30 days"],
    )
    cases.append(
        ReportCase(
            name="hallucination",
            passed=hallucination.passed,
            details="No unsupported claims" if hallucination.passed else str(hallucination.unsupported_claims),
        )
    )

    for question in questions:
        rag_result = evaluate_rag_case(question["question"], question["expected_doc_id"], docs)
        cases.append(
            ReportCase(
                name=f"rag: {question['expected_doc_id']}",
                passed=rag_result.passed,
                details=f"retrieved={rag_result.retrieved_ids}",
            )
        )

    crew_result = run_multi_agent_qa(
        "Support is available Monday to Friday from 9 AM to 5 PM Brisbane time.",
        ["Support is available Monday to Friday from 9 AM to 5 PM Brisbane time"],
    )
    cases.append(
        ReportCase(
            name="crewai workflow",
            passed=crew_result.passed,
            details="; ".join(finding.details for finding in crew_result.findings),
        )
    )

    output_path = write_markdown_report(cases, ROOT / "reports" / "qa_report.md")
    rag_output_path = write_markdown_report(build_rag_report_cases(), ROOT / "reports" / "rag_test_report.md")
    mr_review = run_mr_qa_workflow(ROOT / "sample_mr" / "mr_diff.txt", ROOT / "sample_mr" / "feature_description.md")
    mr_output_path = write_mr_review_report(mr_review, ROOT / "reports" / "mr_ai_review.md")
    print(f"Wrote {output_path}")
    print(f"Wrote {rag_output_path}")
    print(f"Wrote {mr_output_path}")


def build_rag_report_cases() -> list[ReportCase]:
    docs = load_markdown_documents(ROOT / "sample_docs")
    retrieved = retrieve("How are refunds processed?", docs)
    insufficient = evaluate_insufficient_context("What is the warranty for bicycles?", docs)
    conflicts = evaluate_conflicting_documents([doc for doc in docs if "refund" in doc.id])

    return [
        ReportCase(
            name="correct document retrieval",
            passed=bool(retrieved) and retrieved[0].id == "refund_policy",
            details=f"top_result={retrieved[0].id if retrieved else None}",
        ),
        ReportCase(
            name="irrelevant question",
            passed=insufficient.passed,
            details=f"answer={insufficient.answer}",
        ),
        ReportCase(
            name="conflicting documents",
            passed=conflicts.passed,
            details="; ".join(conflicts.conflicts or []),
        ),
    ]


if __name__ == "__main__":
    main()
