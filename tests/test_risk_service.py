from app.services.risk_service import explain_delivery_risk, get_risk_summary
from tests.test_risk_tools import _insert_non_critical_shortage_delivery

TODAY = "2026-07-03"


def test_explain_delivery_risk_low(test_db):
    explanation = explain_delivery_risk("D-310", today=TODAY)

    assert explanation["answer"] == (
        "Delivery D-310 currently looks low risk. "
        "No blocking issue was detected from the available data."
    )
    assert explanation["data"]["risk_level"] == "LOW"
    assert explanation["sources"] == explanation["data"]["sources"]


def test_explain_delivery_risk_high_lists_reasons_and_actions(test_db):
    explanation = explain_delivery_risk("D-102", today=TODAY)
    answer = explanation["answer"]

    assert answer.startswith("Delivery D-102 is currently HIGH risk.")
    assert "Main reasons:" in answer
    assert "Recommended actions:" in answer

    reason_count = len(explanation["data"]["risks"])
    action_count = len(explanation["data"]["recommended_actions"])
    assert answer.count("\n- ") == reason_count + action_count


def test_explain_delivery_risk_not_found(test_db):
    explanation = explain_delivery_risk("D-DOES-NOT-EXIST", today=TODAY)

    assert explanation["answer"] == "I could not find delivery D-DOES-NOT-EXIST."
    assert explanation["sources"] == ["deliveries"]


def test_get_risk_summary_default_window_counts_by_level(test_db):
    summary = get_risk_summary(today=TODAY)

    data = summary["data"]
    assert [risk["delivery_code"] for risk in data["high_risks"]] == [
        "D-102",
        "D-520",
        "D-205",
    ]
    assert [risk["delivery_code"] for risk in data["medium_risks"]] == ["D-415"]
    assert data["low_risks"] == []

    assert "3 high risk, 1 medium risk, and 0 low risk deliveries" in summary["answer"]
    assert "High risk deliveries: D-102, D-520, D-205." in summary["answer"]
    assert "Medium risk deliveries: D-415." in summary["answer"]


def test_get_risk_summary_widened_window_includes_medium_and_low(test_db):
    _insert_non_critical_shortage_delivery("D-MEDIUM-TEST", "2026-07-12")

    summary = get_risk_summary(today=TODAY, days=20)
    data = summary["data"]

    assert [risk["delivery_code"] for risk in data["high_risks"]] == [
        "D-102",
        "D-520",
        "D-205",
    ]
    assert [risk["delivery_code"] for risk in data["medium_risks"]] == [
        "D-415",
        "D-MEDIUM-TEST",
    ]
    assert [risk["delivery_code"] for risk in data["low_risks"]] == ["D-310"]

    assert "3 high risk, 2 medium risk, and 1 low risk deliveries" in summary["answer"]
    assert "Medium risk deliveries: D-415, D-MEDIUM-TEST." in summary["answer"]
