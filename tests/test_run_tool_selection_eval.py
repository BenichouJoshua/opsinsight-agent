import app.evals.run_tool_selection_eval as eval_module

CASE = {
    "name": "specific delivery risk D-102",
    "message": "Is D-102 at risk?",
    "today": "2026-07-03",
    "expected_tool": "explain_delivery_risk",
    "expected_arguments": {"delivery_code": "D-102"},
}


def test_llm_call_failure_is_classified_as_error_not_fail(monkeypatch):
    monkeypatch.setattr(
        eval_module,
        "select_tool_with_llm",
        lambda user_message, today: {
            "tool_name": "unknown",
            "arguments": {},
            "llm_used": False,
            "llm_error": "429 RESOURCE_EXHAUSTED: rate limit exceeded",
        },
    )

    result = eval_module._run_single_case(CASE)

    assert result["status"] == "ERROR"
    assert "429 RESOURCE_EXHAUSTED" in result["errors"][0]


def test_successful_selection_is_classified_as_pass(monkeypatch):
    monkeypatch.setattr(
        eval_module,
        "select_tool_with_llm",
        lambda user_message, today: {
            "tool_name": "explain_delivery_risk",
            "arguments": {"delivery_code": "D-102"},
            "llm_used": True,
            "llm_error": None,
        },
    )

    result = eval_module._run_single_case(CASE)

    assert result["status"] == "PASS"


def test_wrong_tool_selection_is_classified_as_fail(monkeypatch):
    monkeypatch.setattr(
        eval_module,
        "select_tool_with_llm",
        lambda user_message, today: {
            "tool_name": "get_risk_summary",
            "arguments": {},
            "llm_used": True,
            "llm_error": None,
        },
    )

    result = eval_module._run_single_case(CASE)

    assert result["status"] == "FAIL"
