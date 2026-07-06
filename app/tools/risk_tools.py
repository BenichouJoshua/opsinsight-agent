from datetime import datetime

from app.tools.delivery_tools import get_delivery_details
from app.tools.inventory_tools import get_inventory_status
from app.tools.purchase_order_tools import get_purchase_orders_for_part
from app.tools.supplier_tools import get_supplier_updates


def _days_between(start_date: str, end_date: str) -> int:
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()
    return (end - start).days


def analyze_delivery_risk(delivery_code: str, today: str) -> dict:
    """
    Analyze risk for one delivery.

    This is deterministic business logic.
    No AI is used here.
    """
    delivery = get_delivery_details(delivery_code)

    if delivery is None:
        return {
            "delivery_code": delivery_code,
            "found": False,
            "risk_level": "UNKNOWN",
            "reasons": [f"Delivery {delivery_code} was not found."],
            "recommended_actions": ["Verify the delivery code."],
            "sources": ["deliveries"],
        }

    risks = []
    recommended_actions = []
    flagged_supplier_codes = set()

    days_until_delivery = _days_between(today, delivery["delivery_date"])

    for part in delivery["required_parts"]:
        part_number = part["part_number"]
        inventory = get_inventory_status(part_number)
        purchase_orders = get_purchase_orders_for_part(part_number)

        is_critical = part["is_critical"] == 1
        quantity = inventory["quantity"] if inventory and inventory["quantity"] is not None else 0
        required_quantity = part["required_quantity"]

        if quantity < required_quantity and is_critical:
            risks.append(
                {
                    "level": "HIGH" if days_until_delivery <= 7 else "MEDIUM",
                    "reason": (
                        f"Critical part {part_number} has insufficient stock. "
                        f"Required: {required_quantity}, available: {quantity}."
                    ),
                    "part_number": part_number,
                    "source": "inventory",
                }
            )

            if part["approved_alternative_part_number"]:
                recommended_actions.append(
                    f"Check approved alternative part {part['approved_alternative_part_number']} for {part_number}."
                )
            else:
                recommended_actions.append(
                    f"Escalate missing critical part {part_number}."
                )

        if not purchase_orders and quantity < required_quantity:
            risks.append(
                {
                    "level": "HIGH" if is_critical else "MEDIUM",
                    "reason": f"No purchase order found for missing part {part_number}.",
                    "part_number": part_number,
                    "source": "purchase_orders",
                }
            )
            recommended_actions.append(
                f"Create or verify purchase order for {part_number}."
            )

        for po in purchase_orders:
            eta_after_delivery = po["expected_arrival_date"] > delivery["delivery_date"]
            not_received = po["received"] == 0

            if not_received and eta_after_delivery:
                risks.append(
                    {
                        "level": "HIGH" if is_critical else "MEDIUM",
                        "reason": (
                            f"PO {po['po_number']} for part {part_number} is expected on "
                            f"{po['expected_arrival_date']}, after delivery date "
                            f"{delivery['delivery_date']}."
                        ),
                        "part_number": part_number,
                        "supplier_name": po["supplier_name"],
                        "source": "purchase_orders",
                    }
                )
                recommended_actions.append(
                    f"Contact {po['supplier_name']} to request updated ETA or expedited delivery."
                )

            if po["received"] == 0 and po["supplier_code"] not in flagged_supplier_codes:
                supplier_updates = get_supplier_updates(supplier_code=po["supplier_code"])

                if supplier_updates and supplier_updates[0]["severity"] in ("HIGH", "MEDIUM"):
                    latest_update = supplier_updates[0]
                    flagged_supplier_codes.add(po["supplier_code"])

                    risks.append(
                        {
                            "level": latest_update["severity"],
                            "reason": (
                                f"{po['supplier_name']} reported a {latest_update['severity'].lower()} "
                                f"severity update on {latest_update['update_date']}: "
                                f"\"{latest_update['message']}\""
                            ),
                            "part_number": part_number,
                            "supplier_name": po["supplier_name"],
                            "source": "supplier_updates",
                        }
                    )
                    recommended_actions.append(
                        f"Review latest update from {po['supplier_name']} regarding part {part_number}."
                    )

    if not risks:
        return {
            "delivery_code": delivery_code,
            "found": True,
            "project_name": delivery["project_name"],
            "delivery_date": delivery["delivery_date"],
            "days_until_delivery": days_until_delivery,
            "risk_level": "LOW",
            "reasons": ["No blocking issue detected from current data."],
            "recommended_actions": ["Continue monitoring."],
            "sources": [
                "deliveries",
                "delivery_requirements",
                "inventory",
                "purchase_orders",
                "supplier_updates",
            ],
        }

    risk_order = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
    highest_risk = max(risks, key=lambda item: risk_order[item["level"]])["level"]

    return {
        "delivery_code": delivery_code,
        "found": True,
        "project_name": delivery["project_name"],
        "project_owner": delivery["project_owner"],
        "project_priority": delivery["project_priority"],
        "delivery_date": delivery["delivery_date"],
        "days_until_delivery": days_until_delivery,
        "risk_level": highest_risk,
        "risks": risks,
        "recommended_actions": list(dict.fromkeys(recommended_actions)),
        "sources": [
            "deliveries",
            "delivery_requirements",
            "inventory",
            "purchase_orders",
            "supplier_updates",
        ],
    }


def analyze_upcoming_delivery_risks(today: str, days: int = 14) -> list[dict]:
    """
    Analyze risks for all upcoming deliveries.
    """
    from app.tools.delivery_tools import get_upcoming_deliveries

    deliveries = get_upcoming_deliveries(today=today, days=days)

    return [
        analyze_delivery_risk(delivery["delivery_code"], today=today)
        for delivery in deliveries
    ]