from app.services.briefing_service import build_morning_briefing
from app.services.business_impact_service import build_delivery_briefing, list_escalations
from app.services.risk_service import explain_delivery_risk, get_risk_summary
from app.tools.alert_tools import acknowledge_alert, get_open_alerts
from app.tools.delivery_tools import get_delivery_details
from app.tools.inventory_tools import get_inventory_status
from app.tools.purchase_order_tools import get_purchase_orders_for_part
from app.tools.supplier_tools import get_supplier_profile, get_supplier_updates


def _sources_from_result(result: dict | list | None) -> list[str]:
    """
    Extract sources from a tool result when possible.
    """
    if isinstance(result, dict):
        sources = result.get("sources")
        if isinstance(sources, list):
            return sources

    return []


def execute_tool(tool_name: str, arguments: dict, today: str) -> dict:
    """
    Execute an allowed tool by name.

    This is the backend-controlled tool execution layer.
    The LLM is not allowed to call arbitrary Python functions.
    """
    if tool_name == "build_morning_briefing":
        result = build_morning_briefing(
            today=arguments.get("today", today),
        )
        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": result.get("sources", []),
        }

    if tool_name == "get_risk_summary":
        result = get_risk_summary(
            today=arguments.get("today", today),
            days=arguments.get("days", 14),
        )
        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": result.get("sources", []),
        }

    if tool_name == "explain_delivery_risk":
        delivery_code = arguments.get("delivery_code")

        if not delivery_code:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": "Missing required argument: delivery_code",
                "sources": [],
            }

        result = explain_delivery_risk(
            delivery_code=delivery_code,
            today=arguments.get("today", today),
        )
        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": result.get("sources", []),
        }

    if tool_name == "build_delivery_briefing":
        delivery_code = arguments.get("delivery_code")

        if not delivery_code:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": "Missing required argument: delivery_code",
                "sources": [],
            }

        result = build_delivery_briefing(
            delivery_code=delivery_code,
            today=arguments.get("today", today),
        )
        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": result.get("sources", []),
        }

    if tool_name == "list_escalations":
        result = list_escalations(
            today=arguments.get("today", today),
            days=arguments.get("days", 14),
        )
        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": result.get("sources", []),
        }

    if tool_name == "get_delivery_details":
        delivery_code = arguments.get("delivery_code")

        if not delivery_code:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": "Missing required argument: delivery_code",
                "sources": [],
            }

        result = get_delivery_details(delivery_code)

        if result is None:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": f"Delivery {delivery_code} was not found.",
                "sources": ["deliveries"],
            }

        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": ["deliveries", "delivery_requirements"],
        }

    if tool_name == "get_inventory_status":
        part_number = arguments.get("part_number")

        if not part_number:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": "Missing required argument: part_number",
                "sources": [],
            }

        result = get_inventory_status(part_number)

        if result is None:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": f"Part {part_number} was not found.",
                "sources": ["inventory", "parts"],
            }

        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": ["inventory", "parts"],
        }

    if tool_name == "get_purchase_orders_for_part":
        part_number = arguments.get("part_number")

        if not part_number:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": "Missing required argument: part_number",
                "sources": [],
            }

        result = get_purchase_orders_for_part(part_number)
        return {
            "success": True,
            "tool_name": tool_name,
            "result": {
                "purchase_orders": result,
            },
            "sources": ["purchase_orders", "suppliers"],
        }

    if tool_name == "get_supplier_profile":
        supplier_code = arguments.get("supplier_code")

        if not supplier_code:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": "Missing required argument: supplier_code",
                "sources": [],
            }

        result = get_supplier_profile(supplier_code)

        if result is None:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": f"Supplier {supplier_code} was not found.",
                "sources": ["suppliers"],
            }

        return {
            "success": True,
            "tool_name": tool_name,
            "result": result,
            "sources": ["suppliers"],
        }

    if tool_name == "get_supplier_updates":
        result = get_supplier_updates(
            supplier_code=arguments.get("supplier_code"),
        )
        return {
            "success": True,
            "tool_name": tool_name,
            "result": {
                "updates": result,
            },
            "sources": ["supplier_updates", "suppliers"],
        }

    if tool_name == "get_open_alerts":
        result = get_open_alerts()
        return {
            "success": True,
            "tool_name": tool_name,
            "result": {
                "alerts": result,
            },
            "sources": ["alert_history"],
        }

    if tool_name == "acknowledge_alert":
        alert_code = arguments.get("alert_code")

        if not alert_code:
            return {
                "success": False,
                "tool_name": tool_name,
                "error": "Missing required argument: alert_code",
                "sources": [],
            }

        result = acknowledge_alert(alert_code)
        return {
            "success": result.get("success", False),
            "tool_name": tool_name,
            "result": result,
            "sources": ["alert_history"],
        }

    return {
        "success": False,
        "tool_name": tool_name,
        "error": f"Tool '{tool_name}' is not allowed or does not exist.",
        "sources": [],
    }