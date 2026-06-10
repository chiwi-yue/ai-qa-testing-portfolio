from __future__ import annotations

import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS = ROOT / "screenshots"
PYTHON = ROOT / ".venv311" / "bin" / "python"
ENV = {
    "HOME": str(ROOT / ".crewai_home"),
    "CREWAI_DISABLE_TELEMETRY": "true",
}


def main() -> None:
    SCREENSHOTS.mkdir(exist_ok=True)

    pytest_output = _run([str(PYTHON), "-B", "-m", "pytest"])
    doc_qa_output = _run(
        [str(PYTHON), "-B", "-m", "ai_qa_toolkit.document_qa", "What is the refund policy?"]
    )

    _render_terminal(
        "pytest-passing.png",
        "$ .venv311/bin/python -B -m pytest\n" + _tail(pytest_output, 14),
    )
    _render_terminal(
        "document-qa-cli.png",
        '$ .venv311/bin/python -B -m ai_qa_toolkit.document_qa "What is the refund policy?"\n'
        + doc_qa_output,
    )
    _render_markdown("rag-report.png", ROOT / "reports" / "rag_test_report.md")
    _render_markdown("mr-ai-review.png", ROOT / "reports" / "mr_ai_review.md")
    _render_terminal(
        "langfuse-trace-example.png",
        textwrap.dedent(
            """\
            Langfuse no-op trace example

            trace: document-qa
            event: retrieval
              question: How are refunds processed?
              sources: refund_policy.md
              confidence: high
            event: response
              latency_ms: captured
              token_usage: prompt + completion + total
            """
        ),
    )


def _run(command: list[str]) -> str:
    completed = subprocess.run(
        command,
        cwd=ROOT,
        env={**ENV},
        text=True,
        capture_output=True,
        check=True,
    )
    return completed.stdout.strip()


def _render_markdown(filename: str, markdown_path: Path) -> None:
    _render_terminal(filename, markdown_path.read_text(encoding="utf-8"))


def _render_terminal(filename: str, text: str) -> None:
    font = _font(size=22)
    title_font = _font(size=24)
    lines = _wrap_lines(text, width=92)
    width = 1500
    line_height = 34
    padding = 36
    header_height = 60
    height = min(1200, padding * 2 + header_height + line_height * len(lines))

    image = Image.new("RGB", (width, height), "#0f172a")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((18, 18, width - 18, height - 18), radius=18, fill="#111827", outline="#334155")
    draw.ellipse((42, 42, 58, 58), fill="#ef4444")
    draw.ellipse((68, 42, 84, 58), fill="#f59e0b")
    draw.ellipse((94, 42, 110, 58), fill="#22c55e")
    draw.text((132, 35), "AI QA Portfolio", fill="#cbd5e1", font=title_font)

    y = padding + header_height
    for line in lines:
        if y > height - padding - line_height:
            draw.text((padding, y), "...", fill="#cbd5e1", font=font)
            break
        fill = "#86efac" if "passed" in line.lower() or "PASS" in line else "#e5e7eb"
        draw.text((padding, y), line, fill=fill, font=font)
        y += line_height

    image.save(SCREENSHOTS / filename)


def _wrap_lines(text: str, width: int) -> list[str]:
    lines: list[str] = []
    for raw_line in text.splitlines():
        if not raw_line:
            lines.append("")
            continue
        wrapped = textwrap.wrap(raw_line, width=width, replace_whitespace=False)
        lines.extend(wrapped or [""])
    return lines


def _tail(text: str, line_count: int) -> str:
    return "\n".join(text.splitlines()[-line_count:])


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


if __name__ == "__main__":
    main()
