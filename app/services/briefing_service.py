from app.tools.alert_tools import get_open_alerts
from app.tools.risk_tools import analyze_upcoming_delivery_risks
from app.tools.supplier_tools import get_supplier_updates


def build_morning_briefing(today: str, days: int = 14) -> dict:
    """
    Build a manager morning briefing.

    This combines multiple sources:
    - delivery risks
    - open alerts
    - supplier updates
    """
    risks = analyze_upcoming_delivery_risks(today=today, days=days)
    open_alerts = get_open_alerts()
    supplier_updates = get_supplier_updates()

    high_risks = [risk for risk in risks if risk["risk_level"] == "HIGH"]
    medium_risks = [risk for risk in risks if risk["risk_level"] == "MEDIUM"]

    answer_parts = []

    answer_parts.append(
        f"Morning briefing for {today}: "
        f"{len(high_risks)} high risk deliveries, "
        f"{len(medium_risks)} medium risk deliveries, "
        f"and {len(open_alerts)} open alerts."
    )

    if high_risks:
        answer_parts.append("High priority items:")
        for risk in high_risks:
            answer_parts.append(
                f"- {risk['delivery_code']} / {risk['project_name']}: "
                f"{risk['risk_level']} risk. "
                f"Recommended action: {risk['recommended_actions'][0]}"
            )

    if medium_risks:
        answer_parts.append("Medium priority items:")
        for risk in medium_risks:
            answer_parts.append(
                f"- {risk['delivery_code']} / {risk['project_name']}: "
                f"{risk['risk_level']} risk."
            )

    if supplier_updates:
        answer_parts.append("Recent supplier updates:")
        for update in supplier_updates[:3]:
            answer_parts.append(
                f"- {update['supplier_name']} ({update['severity']}): {update['message']}"
            )

    answer = "\n".join(answer_parts)

    return {
        "answer": answer,
        "data": {
            "risks": risks,
            "open_alerts": open_alerts,
            "supplier_updates": supplier_updates,
        },
        "sources": [
            "deliveries",
            "delivery_requirements",
            "inventory",
            "purchase_orders",
            "supplier_updates",
            "alert_history",
        ],
    }