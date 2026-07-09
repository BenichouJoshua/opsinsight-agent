from app.services.risk_service import explain_delivery_risk
from app.tools.customer_tools import get_customer_for_project
from app.tools.delivery_tools import get_delivery_details

ESCALATION_ACCOUNT_STATUSES = {"STRATEGIC", "AT_RISK"}
ESCALATION_RISK_LEVELS = {"HIGH", "MEDIUM"}


def build_delivery_briefing(delivery_code: str, today: str) -> dict:
    """
    Combine supply-chain risk with CRM account context.

    A technical HIGH/MEDIUM risk carries different business weight
    depending on the account it is shipping to. This is the layer
    that gives a manager the full picture, not just the technical one.
    """
    explanation = explain_delivery_risk(delivery_code=delivery_code, today=today)
    risk = explanation["data"]

    if risk.get("found") is False:
        return {
            "answer": explanation["answer"],
            "data": risk,
            "customer": None,
            "escalate": False,
            "sources": explanation["sources"],
        }

    delivery = get_delivery_details(delivery_code)
    customer = get_customer_for_project(delivery["project_code"]) if delivery else None

    escalate = (
        customer is not None
        and risk["risk_level"] in ESCALATION_RISK_LEVELS
        and customer["account_status"] in ESCALATION_ACCOUNT_STATUSES
    )

    answer = explanation["answer"]

    if escalate:
        answer += (
            f"\n\nBusiness impact: this delivery is for {customer['customer_name']} "
            f"(account status: {customer['account_status']}, owner: {customer['account_owner']}). "
            f"A {risk['risk_level']} risk delivery to this account should be escalated."
        )

    sources = list(explanation["sources"])
    if customer is not None:
        sources.append("customers")

    return {
        "answer": answer,
        "data": risk,
        "customer": customer,
        "escalate": escalate,
        "sources": sources,
    }
