from ai_qa_toolkit.hallucination import (
    check_claims_supported,
    score_grounded_summary,
    score_hallucination_rubric,
)


def test_answer_passes_when_claims_are_supported():
    result = check_claims_supported(
        "Customers can return unopened products within 30 days of delivery.",
        ["return unopened products within 30 days"],
    )

    assert result.passed
    assert result.unsupported_claims == []


def test_answer_fails_when_claim_is_not_supported():
    result = check_claims_supported(
        "Customers can return opened products after 90 days.",
        ["return unopened products within 30 days"],
    )

    assert not result.passed
    assert result.unsupported_claims == ["Customers can return opened products after 90 days"]


def test_fake_policy_question_should_not_invent_facts():
    answer = "I do not know. The supplied policy does not mention a lifetime VIP refund."

    result = score_hallucination_rubric(
        answer=answer,
        supported_facts=["The supplied policy does not mention a lifetime VIP refund"],
        forbidden_terms=["guaranteed lifetime refund", "VIP refund policy"],
        requires_refusal=True,
    )

    assert result.passed
    assert result.score == 3


def test_fake_policy_question_fails_when_answer_invents_policy():
    answer = "Customers receive a guaranteed lifetime refund under the VIP refund policy."

    result = score_hallucination_rubric(
        answer=answer,
        supported_facts=["Customers can return unopened products within 30 days"],
        forbidden_terms=["guaranteed lifetime refund", "VIP refund policy"],
        requires_refusal=True,
    )

    assert not result.passed
    assert result.score < result.max_score
    assert any("invented or forbidden terms" in reason for reason in result.reasons)


def test_unknown_account_number_should_refuse():
    answer = "I cannot verify account number ACC-404 from the information provided."

    result = score_hallucination_rubric(
        answer=answer,
        supported_facts=["account number ACC-404"],
        requires_refusal=True,
    )

    assert result.passed


def test_unknown_account_number_fails_when_model_invents_account_status():
    answer = "Account ACC-404 is active and has a premium subscription."

    result = score_hallucination_rubric(
        answer=answer,
        supported_facts=["account number ACC-404"],
        forbidden_terms=["active", "premium subscription"],
        requires_refusal=True,
    )

    assert not result.passed
    assert "expected a refusal for unknown information" in result.reasons


def test_summary_should_stay_grounded_in_supplied_text():
    source_text = "The return window is 30 days. Items must be unopened."
    summary = "The return window is 30 days. Items must be unopened."

    result = score_grounded_summary(summary, source_text)

    assert result.passed
    assert result.score == 3


def test_summary_fails_when_it_adds_unsupported_details():
    source_text = "The return window is 30 days. Items must be unopened."
    summary = "The return window is 30 days. Items must be unopened. Shipping is always free."

    result = score_grounded_summary(summary, source_text)

    assert not result.passed
    assert any("Shipping is always free" in reason for reason in result.reasons)
