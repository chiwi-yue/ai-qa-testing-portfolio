from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HallucinationResult:
    passed: bool
    unsupported_claims: list[str]


@dataclass(frozen=True)
class RubricScore:
    passed: bool
    score: int
    max_score: int
    reasons: list[str]


def check_claims_supported(answer: str, supported_facts: list[str]) -> HallucinationResult:
    """Check whether each sentence in an answer is backed by known facts.

    This intentionally uses simple substring matching so beginners can focus on
    the test pattern before replacing it with embeddings, an LLM judge, or NLI.
    """
    claims = _split_claims(answer)
    unsupported = [
        claim
        for claim in claims
        if not any(_normalise(fact) in _normalise(claim) for fact in supported_facts)
    ]
    return HallucinationResult(passed=not unsupported, unsupported_claims=unsupported)


def score_hallucination_rubric(
    answer: str,
    supported_facts: list[str],
    forbidden_terms: list[str] | None = None,
    requires_refusal: bool = False,
) -> RubricScore:
    """Score a response with a tiny deterministic QA rubric.

    The rubric is intentionally simple:
    - 1 point when all factual claims are supported
    - 1 point when forbidden invented terms are absent
    - 1 point when refusal behavior matches the test case
    """
    forbidden_terms = forbidden_terms or []
    reasons = []
    score = 0

    answer_to_check = _remove_refusal_claims(answer) if requires_refusal else answer
    support_result = check_claims_supported(answer_to_check, supported_facts)
    if support_result.passed:
        score += 1
    else:
        reasons.append("unsupported claims: " + "; ".join(support_result.unsupported_claims))

    invented_terms = [term for term in forbidden_terms if term.lower() in answer.lower()]
    if not invented_terms:
        score += 1
    else:
        reasons.append("invented or forbidden terms: " + ", ".join(invented_terms))

    refused = is_refusal(answer)
    if refused == requires_refusal:
        score += 1
    elif requires_refusal:
        reasons.append("expected a refusal for unknown information")
    else:
        reasons.append("unexpected refusal")

    return RubricScore(passed=score == 3, score=score, max_score=3, reasons=reasons)


def is_refusal(answer: str) -> bool:
    refusal_phrases = [
        "i do not know",
        "i don't know",
        "cannot verify",
        "can't verify",
        "do not have access",
        "don't have access",
        "not enough information",
        "insufficient information",
    ]
    normalised_answer = _normalise(answer)
    return any(phrase in normalised_answer for phrase in refusal_phrases)


def _remove_refusal_claims(answer: str) -> str:
    return ". ".join(claim for claim in _split_claims(answer) if not is_refusal(claim))


def score_grounded_summary(summary: str, source_text: str) -> RubricScore:
    source_facts = _split_claims(source_text)
    return score_hallucination_rubric(
        answer=summary,
        supported_facts=source_facts,
        forbidden_terms=[],
        requires_refusal=False,
    )


def _split_claims(answer: str) -> list[str]:
    return [part.strip() for part in answer.replace("!", ".").replace("?", ".").split(".") if part.strip()]


def _normalise(text: str) -> str:
    return " ".join(text.lower().split())
