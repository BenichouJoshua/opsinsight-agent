from app.services.business_impact_service import build_delivery_briefing

TODAY = "2026-07-03"


def test_escalates_high_risk_delivery_for_strategic_account(test_db):
    briefing = build_delivery_briefing("D-102", today=TODAY)

    assert briefing["escalate"] is True
    assert briefing["customer"]["account_status"] == "STRATEGIC"
    assert "Business impact:" in briefing["answer"]
    assert "Ministry of Defense - Program Orion" in briefing["answer"]
    assert "customers" in briefing["sources"]


def test_escalates_high_risk_delivery_for_at_risk_account(test_db):
    briefing = build_delivery_briefing("D-205", today=TODAY)

    assert briefing["escalate"] is True
    assert briefing["customer"]["account_status"] == "AT_RISK"
    assert "Northern Border Defense Authority" in briefing["answer"]


def test_does_not_escalate_low_risk_delivery_for_standard_account(test_db):
    briefing = build_delivery_briefing("D-310", today=TODAY)

    assert briefing["escalate"] is False
    assert briefing["customer"]["account_status"] == "STANDARD"
    assert "Business impact:" not in briefing["answer"]
    assert briefing["answer"] == (
        "Delivery D-310 currently looks low risk. "
        "No blocking issue was detected from the available data."
    )


def test_delivery_not_found(test_db):
    briefing = build_delivery_briefing("D-DOES-NOT-EXIST", today=TODAY)

    assert briefing["data"]["found"] is False
    assert briefing["customer"] is None
    assert briefing["escalate"] is False
    assert briefing["answer"] == "I could not find delivery D-DOES-NOT-EXIST."
