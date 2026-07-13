import re

from app.agent.llm_client import generate_manager_answer
from app.services.briefing_service import build_morning_briefing
from app.services.risk_service import explain_delivery_risk, get_risk_summary
from app.tools.alert_tools import acknowledge_alert, get_open_alerts
from app.tools.supplier_tools import get_supplier_updates


DELIVERY_CODE_PATTERN = re.compile(r"\bD-\d+\b", re.IGNORECASE)
ALERT_CODE_PATTERN = re.compile(r"\bA-\d+\b", re.IGNORECASE)
SUPPLIER_CODE_PATTERN = re.compile(r"\bSUP-[A-Z]\b", re.IGNORECASE)


def _extract_delivery_code(message: str) -> str | None:
    match = DELIVERY_CODE_PATTERN.search(message)
    if not match:
        return None
    return match.group(0).upper()


def _extract_alert_code(message: str) -> str | None:
    match = ALERT_CODE_PATTERN.search(message)
    if not match:
        return None
    return match.group(0).upper()


def _extract_supplier_code(message: str) -> str | None:
    match = SUPPLIER_CODE_PATTERN.search(message)
    if not match:
        return None
    return match.group(0).upper()


def select_tool_deterministically(message: str, today: str) -> dict:
    """
    Keyword-based tool selection, with no LLM involved.

    Used as a fallback for the LLM tool-calling agent when the LLM layer
    is disabled or fails, so the agent stays functional without AI. This
    only covers the tools reachable by simple keyword/code matching; it is
    intentionally less capable than LLM-based selection.
    """
    normalized = message.lower().strip()

    if any(word in normalized for word in ["morning", "briefing", "today", "priority"]):
        return {"tool_name": "build_morning_briefing", "arguments": {"today": today}}

    if "ack" in normalized or "acknowledge" in normalized:
        alert_code = _extract_alert_code(message)

        if alert_code is None:
            return {"tool_name": "unknown", "arguments": {}}

        return {"tool_name": "acknowledge_alert", "arguments": {"alert_code": alert_code}}

    if "alert" in normalized:
        return {"tool_name": "get_open_alerts", "arguments": {}}

    supplier_code = _extract_supplier_code(message)

    if "supplier" in normalized or supplier_code:
        return {
            "tool_name": "get_supplier_updates",
            "arguments": {"supplier_code": supplier_code},
        }

    if "risk" in normalized or "delay" in normalized or "blocked" in normalized:
        delivery_code = _extract_delivery_code(message)

        if delivery_code:
            return {
                "tool_name": "explain_delivery_risk",
                "arguments": {"delivery_code": delivery_code, "today": today},
            }

        return {"tool_name": "get_risk_summary", "arguments": {"today": today}}

    return {"tool_name": "unknown", "arguments": {}}


def _build_response(
    user_message: str,
    intent: str,
    fallback_answer: str,
    data: dict | list | None,
    sources: list[str],
) -> dict:
    """
    Build a chat response.

    Sprint 5:
    Uses the LLM to improve the final answer if ENABLE_LLM=true.
    Falls back to deterministic answer otherwise.
    """
    final_answer, _ = generate_manager_answer(
        user_message=user_message,
        intent=intent,
        structured_data=data,
        sources=sources,
        fallback_answer=fallback_answer,
    )

    return {
        "intent": intent,
        "answer": final_answer,
        "data": data,
        "sources": sources,
    }


def handle_chat_message(message: str, today: str) -> dict:
    """
    Deterministic orchestrator with optional LLM response generation.

    The orchestrator still controls:
    - intent routing
    - entity extraction
    - service/tool selection

    The LLM only rewrites the final answer.
    """
    normalized = message.lower().strip()

    if any(word in normalized for word in ["morning", "briefing", "today", "priority"]):
        result = build_morning_briefing(today=today)
        return _build_response(
            user_message=message,
            intent="morning_briefing",
            fallback_answer=result["answer"],
            data=result["data"],
            sources=result["sources"],
        )

    if "ack" in normalized or "acknowledge" in normalized:
        alert_code = _extract_alert_code(message)

        if alert_code is None:
            return _build_response(
                user_message=message,
                intent="acknowledge_alert",
                fallback_answer="Please provide an alert code, for example: acknowledge A-1001.",
                data=None,
                sources=["alert_history"],
            )

        result = acknowledge_alert(alert_code)
        return _build_response(
            user_message=message,
            intent="acknowledge_alert",
            fallback_answer=result["message"],
            data=result,
            sources=["alert_history"],
        )

    if "alert" in normalized:
        alerts = get_open_alerts()
        return _build_response(
            user_message=message,
            intent="list_alerts",
            fallback_answer=f"There are {len(alerts)} open alerts.",
            data=alerts,
            sources=["alert_history"],
        )

    supplier_code = _extract_supplier_code(message)

    if "supplier" in normalized or supplier_code:
        updates = get_supplier_updates(supplier_code=supplier_code)

        if supplier_code:
            fallback_answer = f"Found {len(updates)} updates for supplier {supplier_code}."
        else:
            fallback_answer = f"Found {len(updates)} supplier updates."

        return _build_response(
            user_message=message,
            intent="supplier_updates",
            fallback_answer=fallback_answer,
            data=updates,
            sources=["supplier_updates", "suppliers"],
        )

    if "risk" in normalized or "delay" in normalized or "blocked" in normalized:
        delivery_code = _extract_delivery_code(message)

        if delivery_code:
            result = explain_delivery_risk(delivery_code=delivery_code, today=today)
            return _build_response(
                user_message=message,
                intent="explain_delivery_risk",
                fallback_answer=result["answer"],
                data=result["data"],
                sources=result["sources"],
            )

        result = get_risk_summary(today=today)
        return _build_response(
            user_message=message,
            intent="risk_summary",
            fallback_answer=result["answer"],
            data=result["data"],
            sources=result["sources"],
        )

    return _build_response(
        user_message=message,
        intent="unknown",
        fallback_answer=(
            "I can help with delivery risks, morning briefing, supplier updates, "
            "open alerts, and acknowledging alerts. "
            "Try: 'Give me the morning briefing' or 'Why is D-102 at risk?'"
        ),
        data=None,
        sources=[],
    )