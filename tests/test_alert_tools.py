from app.tools.alert_tools import acknowledge_alert, get_open_alerts


def test_get_open_alerts_returns_seeded_alerts(test_db):
    alerts = get_open_alerts()

    # Ordered by created_at DESC, so the most recent alert (A-1002) comes first.
    assert len(alerts) == 2
    assert alerts[0]["alert_code"] == "A-1002"
    assert alerts[0]["delivery_code"] == "D-520"
    assert alerts[0]["part_number"] == "GPS-M7"
    assert alerts[0]["status"] == "OPEN"

    assert alerts[1]["alert_code"] == "A-1001"
    assert alerts[1]["delivery_code"] == "D-102"
    assert alerts[1]["part_number"] == "SENSOR-X19"
    assert alerts[1]["status"] == "OPEN"


def test_acknowledge_alert_success_closes_the_open_alert(test_db):
    result = acknowledge_alert("A-1001")

    assert result["success"] is True
    assert result["message"] == "Alert A-1001 acknowledged."
    assert result["acknowledged_at"]

    remaining_codes = [alert["alert_code"] for alert in get_open_alerts()]
    assert remaining_codes == ["A-1002"]


def test_acknowledge_alert_unknown_code(test_db):
    result = acknowledge_alert("A-9999")

    assert result["success"] is False
    assert result["message"] == "No open alert found with code A-9999."


def test_acknowledge_alert_twice_fails_the_second_time(test_db):
    first = acknowledge_alert("A-1001")
    second = acknowledge_alert("A-1001")

    assert first["success"] is True
    assert second["success"] is False
    assert second["message"] == "No open alert found with code A-1001."
