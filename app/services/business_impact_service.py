from app.services.risk_service import explain_delivery_risk
from app.tools.customer_tools import get_customer_for_project
from app.tools.delivery_tools import get_delivery_details, get_upcoming_deliveries
from app.tools.risk_tools import analyze_upcoming_delivery_risks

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


def list_escalations(today: str, days: int = 14) -> dict:
    """
    Return every upcoming delivery that should be escalated: technical
    risk HIGH/MEDIUM AND a customer account that is STRATEGIC or AT_RISK.

    This answers cross-system questions like "which strategic accounts
    have a delivery at risk this month" in one call, without requiring
    the LLM to chain multiple tool calls itself.
    """
    risks_by_code = {
        risk["delivery_code"]: risk
        for risk in analyze_upcoming_delivery_risks(today=today, days=days)
    }
    deliveries = get_upcoming_deliveries(today=today, days=days)

    escalations = []

    for delivery in deliveries:
        risk = risks_by_code.get(delivery["delivery_code"])

        if risk is None or risk["risk_level"] not in ESCALATION_RISK_LEVELS:
            continue

        customer = get_customer_for_project(delivery["project_code"])

        if customer is None or customer["account_status"] not in ESCALATION_ACCOUNT_STATUSES:
            continue

        escalations.append(
            {
                "delivery_code": delivery["delivery_code"],
                "project_name": delivery["project_name"],
                "risk_level": risk["risk_level"],
                "customer_name": customer["customer_name"],
                "account_status": customer["account_status"],
            }
        )

    if escalations:
        summary_lines = [
            f"- {item['delivery_code']} ({item['project_name']}): {item['risk_level']} risk, "
            f"account {item['customer_name']} is {item['account_status']}."
            for item in escalations
        ]
        answer = (
            f"{len(escalations)} deliveries need escalation in the next {days} days:\n"
            + "\n".join(summary_lines)
        )
    else:
        answer = f"No deliveries need escalation in the next {days} days."

    return {
        "answer": answer,
        "data": {"escalations": escalations},
        "sources": [
            "deliveries",
            "delivery_requirements",
            "inventory",
            "purchase_orders",
            "supplier_updates",
            "customers",
        ],
    }
