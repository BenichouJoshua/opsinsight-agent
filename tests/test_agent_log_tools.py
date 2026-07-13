from app.tools.agent_log_tools import (
    get_agent_tool_call,
    get_recent_agent_tool_calls,
    log_agent_tool_call,
)


def test_log_and_retrieve_tool_call(test_db):
    entry = log_agent_tool_call(
        user_message="Is D-102 at risk?",
        selected_tool="explain_delivery_risk",
        tool_arguments={"delivery_code": "D-102"},
        success=True,
        sources=["deliveries", "inventory"],
        raw_tool_selection={"tool_name": "explain_delivery_risk", "arguments": {}},
    )

    fetched = get_agent_tool_call(entry["id"])

    assert fetched["user_message"] == "Is D-102 at risk?"
    assert fetched["selected_tool"] == "explain_delivery_risk"
    assert fetched["tool_arguments"] == {"delivery_code": "D-102"}
    assert fetched["success"] is True
    assert fetched["sources"] == ["deliveries", "inventory"]
    assert fetched["llm_used"] is True
    assert fetched["llm_error"] is None


def test_log_with_llm_fallback_persists_llm_used_false(test_db):
    entry = log_agent_tool_call(
        user_message="Is D-102 at risk?",
        selected_tool="explain_delivery_risk",
        tool_arguments={"delivery_code": "D-102"},
        success=True,
        sources=["deliveries"],
        raw_tool_selection={"tool_name": "explain_delivery_risk", "arguments": {}},
        llm_used=False,
        llm_error="429 RESOURCE_EXHAUSTED",
    )

    fetched = get_agent_tool_call(entry["id"])

    assert fetched["llm_used"] is False
    assert fetched["llm_error"] == "429 RESOURCE_EXHAUSTED"


def test_get_agent_tool_call_not_found(test_db):
    assert get_agent_tool_call(999) is None


def test_get_recent_agent_tool_calls_orders_most_recent_first(test_db):
    first = log_agent_tool_call(
        user_message="first",
        selected_tool="get_open_alerts",
        tool_arguments={},
        success=True,
        sources=[],
        raw_tool_selection={},
    )
    second = log_agent_tool_call(
        user_message="second",
        selected_tool="get_risk_summary",
        tool_arguments={},
        success=True,
        sources=[],
        raw_tool_selection={},
    )

    recent = get_recent_agent_tool_calls(limit=10)

    assert [entry["id"] for entry in recent[:2]] == [second["id"], first["id"]]
