from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReportCase:
    name: str
    passed: bool
    details: str


def write_markdown_report(cases: list[ReportCase], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    passed = sum(1 for case in cases if case.passed)
    lines = [
        "# AI QA Test Report",
        "",
        f"Passed: {passed}/{len(cases)}",
        "",
        "| Test | Status | Details |",
        "| --- | --- | --- |",
    ]
    for case in cases:
        status = "PASS" if case.passed else "FAIL"
        details = case.details.replace("|", "\\|")
        lines.append(f"| {case.name} | {status} | {details} |")

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path
