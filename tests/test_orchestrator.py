from app.agent.orchestrator import select_tool_deterministically

TODAY = "2026-07-03"


def test_morning_briefing():
    selection = select_tool_deterministically("Give me the morning briefing", today=TODAY)

    assert selection == {"tool_name": "build_morning_briefing", "arguments": {"today": TODAY}}


def test_acknowledge_alert_with_code():
    selection = select_tool_deterministically("Acknowledge A-1001", today=TODAY)

    assert selection == {
        "tool_name": "acknowledge_alert",
        "arguments": {"alert_code": "A-1001"},
    }


def test_acknowledge_alert_without_code_is_unknown():
    selection = select_tool_deterministically("Please acknowledge it", today=TODAY)

    assert selection == {"tool_name": "unknown", "arguments": {}}


def test_open_alerts():
    selection = select_tool_deterministically("Show me open alerts", today=TODAY)

    assert selection == {"tool_name": "get_open_alerts", "arguments": {}}


def test_supplier_updates_with_code():
    selection = select_tool_deterministically("What did SUP-B say recently?", today=TODAY)

    assert selection == {
        "tool_name": "get_supplier_updates",
        "arguments": {"supplier_code": "SUP-B"},
    }


def test_supplier_updates_without_code():
    selection = select_tool_deterministically("Show me recent supplier updates", today=TODAY)

    assert selection == {
        "tool_name": "get_supplier_updates",
        "arguments": {"supplier_code": None},
    }


def test_delivery_risk_with_code():
    selection = select_tool_deterministically("Is D-102 at risk?", today=TODAY)

    assert selection == {
        "tool_name": "explain_delivery_risk",
        "arguments": {"delivery_code": "D-102", "today": TODAY},
    }


def test_delivery_risk_without_code():
    selection = select_tool_deterministically("Which deliveries are at risk?", today=TODAY)

    assert selection == {"tool_name": "get_risk_summary", "arguments": {"today": TODAY}}


def test_out_of_scope_message_is_unknown():
    selection = select_tool_deterministically("Can you order pizza for the team?", today=TODAY)

    assert selection == {"tool_name": "unknown", "arguments": {}}
