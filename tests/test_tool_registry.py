from app.agent.tool_registry import execute_tool

TODAY = "2026-07-03"


def test_unknown_tool_name_is_rejected(test_db):
    result = execute_tool("delete_database", {}, today=TODAY)

    assert result["success"] is False
    assert "not allowed" in result["error"]


def test_build_morning_briefing(test_db):
    result = execute_tool("build_morning_briefing", {}, today=TODAY)

    assert result["success"] is True
    assert "answer" in result["result"]


def test_get_risk_summary(test_db):
    result = execute_tool("get_risk_summary", {}, today=TODAY)

    assert result["success"] is True
    assert "high_risks" in result["result"]["data"]


def test_explain_delivery_risk_missing_argument(test_db):
    result = execute_tool("explain_delivery_risk", {}, today=TODAY)

    assert result["success"] is False
    assert "delivery_code" in result["error"]


def test_explain_delivery_risk_valid(test_db):
    result = execute_tool(
        "explain_delivery_risk", {"delivery_code": "D-102"}, today=TODAY
    )

    assert result["success"] is True
    assert result["result"]["data"]["risk_level"] == "HIGH"


def test_get_supplier_updates_without_code(test_db):
    result = execute_tool("get_supplier_updates", {}, today=TODAY)

    assert result["success"] is True
    assert len(result["result"]["updates"]) >= 1


def test_get_open_alerts(test_db):
    result = execute_tool("get_open_alerts", {}, today=TODAY)

    assert result["success"] is True
    assert len(result["result"]["alerts"]) == 2


def test_acknowledge_alert_missing_argument(test_db):
    result = execute_tool("acknowledge_alert", {}, today=TODAY)

    assert result["success"] is False
    assert "alert_code" in result["error"]


def test_acknowledge_alert_valid(test_db):
    result = execute_tool(
        "acknowledge_alert", {"alert_code": "A-1001"}, today=TODAY
    )

    assert result["success"] is True


def test_build_delivery_briefing_escalates_strategic_account(test_db):
    result = execute_tool(
        "build_delivery_briefing", {"delivery_code": "D-102"}, today=TODAY
    )

    assert result["success"] is True
    assert result["result"]["escalate"] is True
    assert "customers" in result["sources"]


def test_list_escalations(test_db):
    result = execute_tool("list_escalations", {}, today=TODAY)

    assert result["success"] is True
    codes = [item["delivery_code"] for item in result["result"]["data"]["escalations"]]
    assert codes == ["D-102", "D-520", "D-205"]


def test_build_delivery_briefing_missing_argument(test_db):
    result = execute_tool("build_delivery_briefing", {}, today=TODAY)

    assert result["success"] is False
    assert "delivery_code" in result["error"]


def test_get_delivery_details_valid(test_db):
    result = execute_tool(
        "get_delivery_details", {"delivery_code": "D-310"}, today=TODAY
    )

    assert result["success"] is True
    assert result["result"]["project_name"] == "Secure Communication Unit"


def test_get_delivery_details_not_found(test_db):
    result = execute_tool(
        "get_delivery_details", {"delivery_code": "D-DOES-NOT-EXIST"}, today=TODAY
    )

    assert result["success"] is False


def test_get_inventory_status_valid(test_db):
    result = execute_tool(
        "get_inventory_status", {"part_number": "SENSOR-X19"}, today=TODAY
    )

    assert result["success"] is True
    assert result["result"]["quantity"] == 0


def test_get_inventory_status_not_found(test_db):
    result = execute_tool(
        "get_inventory_status", {"part_number": "PART-DOES-NOT-EXIST"}, today=TODAY
    )

    assert result["success"] is False


def test_get_purchase_orders_for_part_valid(test_db):
    result = execute_tool(
        "get_purchase_orders_for_part", {"part_number": "SENSOR-X19"}, today=TODAY
    )

    assert result["success"] is True
    assert result["result"]["purchase_orders"][0]["po_number"] == "PO-9001"


def test_get_purchase_orders_for_part_missing_argument(test_db):
    result = execute_tool("get_purchase_orders_for_part", {}, today=TODAY)

    assert result["success"] is False
    assert "part_number" in result["error"]


def test_get_supplier_profile_valid(test_db):
    result = execute_tool(
        "get_supplier_profile", {"supplier_code": "SUP-A"}, today=TODAY
    )

    assert result["success"] is True
    assert result["result"]["name"] == "Supplier A"


def test_get_supplier_profile_not_found(test_db):
    result = execute_tool(
        "get_supplier_profile", {"supplier_code": "SUP-Z"}, today=TODAY
    )

    assert result["success"] is False
