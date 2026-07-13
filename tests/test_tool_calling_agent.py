from app.agent import tool_calling_agent
from app.tools.agent_log_tools import get_agent_tool_call

TODAY = "2026-07-03"


def test_llm_disabled_falls_back_to_deterministic_selection(test_db, monkeypatch):
    monkeypatch.setattr(
        tool_calling_agent,
        "select_tool_with_llm",
        lambda user_message, today: {
            "tool_name": "unknown",
            "arguments": {},
            "llm_used": False,
            "llm_error": None,
        },
    )

    result = tool_calling_agent.handle_agent_chat_message("Is D-102 at risk?", today=TODAY)

    assert result["llm_used"] is False
    assert result["llm_error"] is None
    assert result["selected_tool"] == "explain_delivery_risk"
    assert "[Note:" not in result["answer"]


def test_llm_failure_falls_back_and_informs_the_user(test_db, monkeypatch):
    monkeypatch.setattr(
        tool_calling_agent,
        "select_tool_with_llm",
        lambda user_message, today: {
            "tool_name": "unknown",
            "arguments": {},
            "llm_used": False,
            "llm_error": "401 Unauthorized: invalid API key",
        },
    )

    result = tool_calling_agent.handle_agent_chat_message("Is D-102 at risk?", today=TODAY)

    assert result["llm_used"] is False
    assert result["llm_error"] == "401 Unauthorized: invalid API key"
    assert result["selected_tool"] == "explain_delivery_risk"
    # The error is exposed via the structured llm_error field, not embedded
    # in the answer text -- the UI decides how to display it.
    assert "[Note:" not in result["answer"]
    assert "401 Unauthorized" not in result["answer"]

    logged = get_agent_tool_call(result["tool_call_log_id"])
    assert logged["llm_used"] is False
    assert logged["llm_error"] == "401 Unauthorized: invalid API key"


def test_answer_generation_failure_is_reported_without_leaking_into_text(test_db, monkeypatch):
    monkeypatch.setattr(
        tool_calling_agent,
        "generate_manager_answer",
        lambda **kwargs: (kwargs["fallback_answer"], "500 Internal error: quota exceeded"),
    )

    result = tool_calling_agent.handle_agent_chat_message("Is D-102 at risk?", today=TODAY)

    assert result["answer_error"] == "500 Internal error: quota exceeded"
    assert "500 Internal error" not in result["answer"]
    assert "[Note:" not in result["answer"]


def test_llm_success_does_not_use_deterministic_fallback(test_db, monkeypatch):
    monkeypatch.setattr(
        tool_calling_agent,
        "select_tool_with_llm",
        lambda user_message, today: {
            "tool_name": "get_open_alerts",
            "arguments": {},
            "llm_used": True,
            "llm_error": None,
        },
    )

    # This message would deterministically resolve to explain_delivery_risk,
    # so picking get_open_alerts proves the LLM's choice was honored as-is.
    result = tool_calling_agent.handle_agent_chat_message("Is D-102 at risk?", today=TODAY)

    assert result["llm_used"] is True
    assert result["llm_error"] is None
    assert result["selected_tool"] == "get_open_alerts"
    assert "[Note:" not in result["answer"]
