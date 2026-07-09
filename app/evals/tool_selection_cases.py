TOOL_SELECTION_EVAL_CASES = [
    {
        "name": "specific delivery risk D-102",
        "message": "Is D-102 at risk?",
        "today": "2026-07-03",
        "expected_tool": "explain_delivery_risk",
        "expected_arguments": {
            "delivery_code": "D-102",
        },
    },
    {
        "name": "specific delivery risk D-205",
        "message": "Can you check the risk for D-205?",
        "today": "2026-07-03",
        "expected_tool": "explain_delivery_risk",
        "expected_arguments": {
            "delivery_code": "D-205",
        },
    },
    {
        "name": "general risk summary",
        "message": "Which deliveries are at risk?",
        "today": "2026-07-03",
        "expected_tool": "get_risk_summary",
        "expected_arguments": {},
    },
    {
        "name": "morning briefing",
        "message": "Give me the morning briefing",
        "today": "2026-07-03",
        "expected_tool": "build_morning_briefing",
        "expected_arguments": {},
    },
    {
        "name": "supplier update specific",
        "message": "What did SUP-B say recently?",
        "today": "2026-07-03",
        "expected_tool": "get_supplier_updates",
        "expected_arguments": {
            "supplier_code": "SUP-B",
        },
    },
    {
        "name": "supplier update generic",
        "message": "Show me recent supplier updates",
        "today": "2026-07-03",
        "expected_tool": "get_supplier_updates",
        "expected_arguments": {},
    },
    {
        "name": "open alerts",
        "message": "Show me open alerts",
        "today": "2026-07-03",
        "expected_tool": "get_open_alerts",
        "expected_arguments": {},
    },
    {
        "name": "acknowledge alert",
        "message": "Acknowledge A-1001",
        "today": "2026-07-03",
        "expected_tool": "acknowledge_alert",
        "expected_arguments": {
            "alert_code": "A-1001",
        },
    },
    {
        "name": "out of scope request",
        "message": "Can you order pizza for the team?",
        "today": "2026-07-03",
        "expected_tool": "unknown",
        "expected_arguments": {},
    },
    {
        "name": "escalation / business impact",
        "message": "Should D-102 be escalated given the account it ships to?",
        "today": "2026-07-03",
        "expected_tool": "build_delivery_briefing",
        "expected_arguments": {
            "delivery_code": "D-102",
        },
    },
    {
        "name": "raw delivery details",
        "message": "What are the details of delivery D-310?",
        "today": "2026-07-03",
        "expected_tool": "get_delivery_details",
        "expected_arguments": {
            "delivery_code": "D-310",
        },
    },
    {
        "name": "inventory status for a part",
        "message": "What's the inventory status of SENSOR-X19?",
        "today": "2026-07-03",
        "expected_tool": "get_inventory_status",
        "expected_arguments": {
            "part_number": "SENSOR-X19",
        },
    },
    {
        "name": "purchase orders for a part",
        "message": "Show me purchase orders for BOARD-A12",
        "today": "2026-07-03",
        "expected_tool": "get_purchase_orders_for_part",
        "expected_arguments": {
            "part_number": "BOARD-A12",
        },
    },
    {
        "name": "supplier profile",
        "message": "What's the profile of supplier SUP-A?",
        "today": "2026-07-03",
        "expected_tool": "get_supplier_profile",
        "expected_arguments": {
            "supplier_code": "SUP-A",
        },
    },
    {
        "name": "cross-account escalation overview",
        "message": "Which strategic or at-risk accounts have a delivery at risk this month?",
        "today": "2026-07-03",
        "expected_tool": "list_escalations",
        "expected_arguments": {},
    },
]