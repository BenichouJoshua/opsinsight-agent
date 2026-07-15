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

import os
from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.llm_client import get_model_name, is_llm_enabled
from app.agent.prompts import SYSTEM_PROMPT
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
def get_risk_summary_tool(today: str, days: int = 14) -> dict:
    """Overview of which deliveries are at risk over the next `days` days from
    `today` (YYYY-MM-DD). Use for general "what is at risk" questions."""
    return get_risk_summary(today=today, days=days)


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
    get_risk_summary_tool,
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
        state = graph.invoke({"messages": [system, HumanMessage(message)]})
        messages = state["messages"]
        return {
            "answer": _message_text(messages[-1]) if messages else "",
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
