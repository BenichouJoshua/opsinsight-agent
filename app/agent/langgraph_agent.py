"""
Multi-step LLM agent built on LangGraph.

Unlike the single-tool-call agent in ``tool_calling_agent.py``, this agent runs
a reasoning loop: the LLM can call several tools in sequence before writing its
final answer. The graph is:

    START -> agent -> (tools_condition) -> tools -> agent -> ... -> END

Business logic stays where it belongs: each tool below is a thin wrapper around
an existing deterministic service/tool. The LLM only orchestrates (which tools,
in which order) and phrases the final manager-facing answer. The set of bound
tools is the allowlist -- the LLM cannot call anything else.
"""

import json
import os
import uuid
from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.llm_client import get_model_name, is_llm_enabled
from app.agent.prompts import SYSTEM_PROMPT
from app.tools.agent_log_tools import log_agent_tool_call
from app.services.briefing_service import build_morning_briefing
from app.services.business_impact_service import build_delivery_briefing, list_escalations
from app.services.risk_service import explain_delivery_risk, get_risk_summary
from app.tools.alert_tools import acknowledge_alert, get_open_alerts
from app.tools.delivery_tools import get_delivery_details
from app.tools.inventory_tools import get_inventory_status
from app.tools.purchase_order_tools import get_purchase_orders_for_part
from app.tools.supplier_tools import get_supplier_profile, get_supplier_updates


# --- Tools: thin LangChain wrappers over existing deterministic logic ---
# The docstrings ARE the schema the LLM sees to decide when to call each tool.

@tool
def list_deliveries_at_risk_tool(today: str, days: int = 14) -> dict:
    """List every upcoming delivery over the next `days` days from `today`
    (YYYY-MM-DD) with ONLY its risk level: [{delivery_code, risk_level,
    project_name}]. It deliberately does NOT include the reasons, parts, or
    supplier info -- call explain_delivery_risk_tool for a specific delivery to
    get the detailed breakdown."""
    summary = get_risk_summary(today=today, days=days)
    data = summary["data"]

    def project(items):
        return [
            {
                "delivery_code": r["delivery_code"],
                "risk_level": r["risk_level"],
                "project_name": r.get("project_name"),
            }
            for r in items
        ]

    return {
        "deliveries": (
            project(data["high_risks"])
            + project(data["medium_risks"])
            + project(data["low_risks"])
        )
    }


@tool
def explain_delivery_risk_tool(delivery_code: str, today: str) -> dict:
    """Explain why one specific delivery (e.g. D-102, D-205) is at risk, as of
    `today` (YYYY-MM-DD)."""
    return explain_delivery_risk(delivery_code=delivery_code, today=today)


@tool
def build_morning_briefing_tool(today: str) -> dict:
    """Morning operational briefing: today's priorities and what needs the
    manager's attention, as of `today` (YYYY-MM-DD)."""
    return build_morning_briefing(today=today)


@tool
def build_delivery_briefing_tool(delivery_code: str, today: str) -> dict:
    """Whether one specific delivery (e.g. D-102) should be escalated: combines
    its technical risk with the CRM account context (STRATEGIC / AT_RISK /
    STANDARD), as of `today` (YYYY-MM-DD)."""
    return build_delivery_briefing(delivery_code=delivery_code, today=today)


@tool
def list_escalations_tool(today: str, days: int = 14) -> dict:
    """Cross-delivery view: which strategic or at-risk customer accounts have a
    delivery at risk, i.e. what should be escalated across ALL deliveries over
    the next `days` days from `today` (YYYY-MM-DD)."""
    return list_escalations(today=today, days=days)


@tool
def get_delivery_details_tool(delivery_code: str) -> dict:
    """Raw details of a delivery (date, project, required parts) for a code like
    D-102. This is not a risk analysis."""
    result = get_delivery_details(delivery_code)
    if result is None:
        return {"found": False, "message": f"Delivery {delivery_code} was not found."}
    return result


@tool
def get_inventory_status_tool(part_number: str) -> dict:
    """Stock / inventory status for a specific part number like SENSOR-X19 or
    BOARD-A12."""
    result = get_inventory_status(part_number)
    if result is None:
        return {"found": False, "message": f"Part {part_number} was not found."}
    return result


@tool
def get_purchase_orders_for_part_tool(part_number: str) -> dict:
    """Purchase orders for a specific part number like SENSOR-X19 or BOARD-A12."""
    return {"purchase_orders": get_purchase_orders_for_part(part_number)}


@tool
def get_supplier_profile_tool(supplier_code: str) -> dict:
    """Profile, contact and reliability score of a supplier like SUP-A, SUP-B or
    SUP-C."""
    result = get_supplier_profile(supplier_code)
    if result is None:
        return {"found": False, "message": f"Supplier {supplier_code} was not found."}
    return result


@tool
def get_supplier_updates_tool(supplier_code: str | None = None) -> dict:
    """Recent supplier updates/messages. Pass a supplier_code (SUP-A / SUP-B /
    SUP-C) for one supplier, or omit it for all suppliers."""
    return {"updates": get_supplier_updates(supplier_code=supplier_code)}


@tool
def get_open_alerts_tool() -> dict:
    """All currently open operational alerts."""
    return {"alerts": get_open_alerts()}


@tool
def acknowledge_alert_tool(alert_code: str) -> dict:
    """Acknowledge (mark as handled) an open alert by its code, e.g. A-1001.
    This is a WRITE action; only use it when the user explicitly asks to
    acknowledge an alert."""
    return acknowledge_alert(alert_code)


TOOLS = [
    list_deliveries_at_risk_tool,
    explain_delivery_risk_tool,
    build_morning_briefing_tool,
    build_delivery_briefing_tool,
    list_escalations_tool,
    get_delivery_details_tool,
    get_inventory_status_tool,
    get_purchase_orders_for_part_tool,
    get_supplier_profile_tool,
    get_supplier_updates_tool,
    get_open_alerts_tool,
    acknowledge_alert_tool,
]


class AgentState(TypedDict):
    """Running conversation. `add_messages` appends new messages instead of
    overwriting, so the history grows across the loop."""

    messages: Annotated[list[BaseMessage], add_messages]


# The compiled graph is built lazily and cached: building requires the API key,
# which must not be needed just to import this module.
_graph = None


def _create_llm():
    """Create the chat model. Isolated so tests can inject a scripted fake and
    exercise the real graph deterministically, without any network call."""
    return ChatGoogleGenerativeAI(
        model=get_model_name(),
        google_api_key=os.getenv("LLM_API_KEY"),
        temperature=0,
    )


def _build_graph():
    llm_with_tools = _create_llm().bind_tools(TOOLS)

    def agent_node(state: AgentState) -> dict:
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    builder = StateGraph(AgentState)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)  # -> "tools" or END
    builder.add_edge("tools", "agent")
    return builder.compile()


def _get_graph():
    global _graph
    if _graph is None:
        _graph = _build_graph()
    return _graph


def _extract_tool_chain(messages: list[BaseMessage]) -> list[dict]:
    """Flatten every tool the LLM decided to call, in order. This is the v2
    observability signal: with multi-step you see the whole chain, not one call."""
    chain = []
    for msg in messages:
        for call in getattr(msg, "tool_calls", None) or []:
            chain.append({"tool": call["name"], "arguments": call["args"]})
    return chain


def _parse_tool_result(content):
    """Tool results come back as JSON strings from the tools node; parse them
    into objects for logging, falling back to the raw string."""
    if content is None or not isinstance(content, str):
        return content
    try:
        return json.loads(content)
    except (json.JSONDecodeError, ValueError):
        return content


def _extract_steps(messages: list[BaseMessage]) -> list[dict]:
    """Pair each tool call with the result it produced, in order. This is what
    makes the chain inspectable: for every step you can see what the tool
    returned, and therefore why the LLM decided it still needed more."""
    results = {}
    for msg in messages:
        if isinstance(msg, ToolMessage):
            status = getattr(msg, "status", "success")
            results[msg.tool_call_id] = (msg.content, status != "error")

    steps = []
    for msg in messages:
        for call in getattr(msg, "tool_calls", None) or []:
            content, success = results.get(call["id"], (None, True))
            steps.append(
                {
                    "tool": call["name"],
                    "arguments": call["args"],
                    "result": _parse_tool_result(content),
                    "success": success,
                }
            )
    return steps


def _log_turn(
    user_message: str,
    steps: list[dict],
    no_tool_error: str | None = None,
    answer: str | None = None,
) -> None:
    """Persist the turn for observability. Normally one row per tool call,
    grouped by a shared turn_id and ordered by step_index. When the agent
    produced no tool call, still record a single "no tool" row so the turn is
    not invisible: a deliberate direct answer (no_tool_error=None) is logged as
    success, an empty/failed answer is logged as failed with the error. The
    final answer is stored on the first row of the turn so the whole exchange is
    visible from the logs. Best-effort: a logging failure must never sink a
    successful answer."""
    turn_id = uuid.uuid4().hex

    if not steps:
        try:
            log_agent_tool_call(
                user_message=user_message,
                selected_tool=None,
                tool_arguments={},
                success=no_tool_error is None,
                sources=[],
                raw_tool_selection={},
                error=no_tool_error,
                llm_used=True,
                tool_result=None,
                turn_id=turn_id,
                step_index=0,
                agent_version="v2",
                answer=answer,
            )
        except Exception:
            pass
        return

    for index, step in enumerate(steps):
        try:
            log_agent_tool_call(
                user_message=user_message,
                selected_tool=step["tool"],
                tool_arguments=step["arguments"],
                success=step["success"],
                sources=[],
                raw_tool_selection={},
                llm_used=True,
                tool_result=step["result"],
                turn_id=turn_id,
                step_index=index,
                agent_version="v2",
                answer=answer if index == 0 else None,
            )
        except Exception:
            pass


def _finish_reason(message: BaseMessage) -> str | None:
    """The provider's reason for stopping (STOP, SAFETY, MAX_TOKENS,
    MALFORMED_FUNCTION_CALL, ...). Useful to explain an empty response."""
    meta = getattr(message, "response_metadata", None) or {}
    return meta.get("finish_reason") or meta.get("finishReason")


def _message_text(message: BaseMessage) -> str:
    content = message.content
    if isinstance(content, list):
        return "".join(
            part if isinstance(part, str) else part.get("text", "")
            for part in content
        )
    return content or ""


def run_langgraph_agent(message: str, today: str) -> dict:
    """
    Run the multi-step LangGraph agent for one user message.

    Returns a dict with the final answer, the ordered tool-call chain, and
    LLM status flags. Never raises: if the LLM is disabled or the call fails,
    it degrades gracefully like the rest of the project.
    """
    if not is_llm_enabled():
        return {
            "answer": "The LangGraph agent requires the LLM to be enabled (ENABLE_LLM=true).",
            "tool_chain": [],
            "llm_used": False,
            "llm_error": None,
        }

    try:
        graph = _get_graph()
        system = SystemMessage(
            SYSTEM_PROMPT
            + f"\n\nSimulated today date: {today}. "
            "Whenever a tool needs a `today` argument, always use this exact date. "
            "Call one or more tools to gather the data you need before answering, "
            "and base your final answer only on tool results."
        )
        inputs = {"messages": [system, HumanMessage(message)]}

        state = graph.invoke(inputs)
        messages = state["messages"]
        answer = _message_text(messages[-1]) if messages else ""

        # Gemini can occasionally return an empty candidate without raising
        # (e.g. a malformed function call or a safety stop). These are often
        # transient, so retry once before giving up.
        if not answer.strip():
            state = graph.invoke(inputs)
            messages = state["messages"]
            answer = _message_text(messages[-1]) if messages else ""

        steps = _extract_steps(messages)

        if not answer.strip():
            # Still empty after a retry. Don't show a blank bubble or mislabel it
            # as a deliberate no-tool answer -- surface it as a soft error the UI
            # can display, capture the provider's finish_reason so we know why,
            # and log the turn as failed.
            reason = _finish_reason(messages[-1]) if messages else None
            empty_error = f"The model returned an empty response (finish_reason={reason})."
            fallback = (
                "The assistant could not produce an answer for this request. "
                "Please rephrase or try again."
            )
            _log_turn(message, steps, no_tool_error=empty_error, answer=fallback)
            return {
                "answer": fallback,
                "tool_chain": _extract_tool_chain(messages),
                "llm_used": True,
                "llm_error": empty_error,
            }

        _log_turn(message, steps, answer=answer)
        return {
            "answer": answer,
            "tool_chain": _extract_tool_chain(messages),
            "llm_used": True,
            "llm_error": None,
        }
    except Exception as exc:
        return {
            "answer": "The assistant is temporarily unavailable. Please try again.",
            "tool_chain": [],
            "llm_used": False,
            "llm_error": str(exc),
        }
