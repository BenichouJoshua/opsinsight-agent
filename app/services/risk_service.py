from app.tools.risk_tools import analyze_delivery_risk, analyze_upcoming_delivery_risks


def explain_delivery_risk(delivery_code: str, today: str) -> dict:
    """
    Build a manager-friendly explanation for one delivery risk.
    """
    risk = analyze_delivery_risk(delivery_code=delivery_code, today=today)

    if risk.get("found") is False:
        return {
            "answer": f"I could not find delivery {delivery_code}.",
            "data": risk,
            "sources": risk.get("sources", []),
        }

    if risk["risk_level"] == "LOW":
        answer = (
            f"Delivery {delivery_code} currently looks low risk. "
            f"No blocking issue was detected from the available data."
        )
    else:
        reasons = risk.get("risks", [])
        actions = risk.get("recommended_actions", [])

        reason_lines = [
            f"- {item['reason']}"
            for item in reasons
        ]

        action_lines = [
            f"- {action}"
            for action in actions
        ]

        answer = (
            f"Delivery {delivery_code} is currently {risk['risk_level']} risk.\n\n"
            f"Main reasons:\n"
            f"{chr(10).join(reason_lines)}\n\n"
            f"Recommended actions:\n"
            f"{chr(10).join(action_lines)}"
        )

    return {
        "answer": answer,
        "data": risk,
        "sources": risk.get("sources", []),
    }


def get_risk_summary(today: str, days: int = 14) -> dict:
    """
    Build a risk summary for upcoming deliveries.
    """
    risks = analyze_upcoming_delivery_risks(today=today, days=days)

    high = [risk for risk in risks if risk["risk_level"] == "HIGH"]
    medium = [risk for risk in risks if risk["risk_level"] == "MEDIUM"]
    low = [risk for risk in risks if risk["risk_level"] == "LOW"]

    answer = (
        f"Risk summary for the next {days} days: "
        f"{len(high)} high risk, {len(medium)} medium risk, "
        f"and {len(low)} low risk deliveries."
    )

    if high:
        high_codes = ", ".join(risk["delivery_code"] for risk in high)
        answer += f" High risk deliveries: {high_codes}."

    if medium:
        medium_codes = ", ".join(risk["delivery_code"] for risk in medium)
        answer += f" Medium risk deliveries: {medium_codes}."

    return {
        "answer": answer,
        "data": {
            "high_risks": high,
            "medium_risks": medium,
            "low_risks": low,
        },
        "sources": ["deliveries", "delivery_requirements", "inventory", "purchase_orders"],
    }