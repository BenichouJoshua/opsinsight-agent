from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.seed import seed_data
from app.tools.alert_tools import acknowledge_alert, get_open_alerts
from app.tools.delivery_tools import get_delivery_details, get_upcoming_deliveries
from app.tools.risk_tools import analyze_delivery_risk, analyze_upcoming_delivery_risks
from app.tools.supplier_tools import get_supplier_updates
from app.tools.agent_log_tools import get_agent_tool_call, get_recent_agent_tool_calls
from app.agent.orchestrator import handle_chat_message
from app.agent.tool_calling_agent import handle_agent_chat_message
from app.agent.langgraph_agent import run_langgraph_agent
from app.schemas import (
    AgentChatRequest,
    AgentChatResponse,
    AgentChatV2Response,
    ChatRequest,
    ChatResponse,
)
from app.services.briefing_service import build_morning_briefing
from app.services.business_impact_service import build_delivery_briefing, list_escalations


OPENAPI_TAGS = [
    {
        "name": "System",
        "description": "Root/health checks and demo database seeding.",
    },
    {
        "name": "Assistant",
        "description": (
            "Conversational entry points: deterministic intent routing "
            "and the LLM tool-calling agent."
        ),
    },
    {
        "name": "Deliveries & Risk",
        "description": "Delivery data and technical supply-chain risk analysis.",
    },
    {
        "name": "Business Impact (CRM)",
        "description": (
            "Cross-references delivery risk with CRM customer account "
            "context to decide what should be escalated."
        ),
    },
    {
        "name": "Alerts",
        "description": "Open alerts and acknowledgment.",
    },
    {
        "name": "Suppliers",
        "description": "Supplier update retrieval.",
    },
    {
        "name": "Agent Observability",
        "description": "Audit trail of the LLM agent's tool-call decisions.",
    },
]


app = FastAPI(
    title="OpsInsight Agent API",
    description=(
        "A proof-of-concept manager assistant backend for supply chain "
        "and delivery risk analysis."
    ),
    version="0.1.0",
    openapi_tags=OPENAPI_TAGS,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["System"], include_in_schema=False)
def root() -> dict:
    return {
        "message": "OpsInsight Agent API is running.",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["System"], include_in_schema=False)
def health_check() -> dict:
    return {
        "status": "ok",
        "service": "opsinsight-agent",
        "version": "0.1.0",
    }


@app.post("/seed", tags=["System"])
def seed_database() -> dict:
    seed_data()
    return {
        "success": True,
        "message": "Database seeded successfully.",
    }


@app.post("/chat", response_model=ChatResponse, tags=["Assistant"])
def chat(request: ChatRequest) -> ChatResponse:
    """
    Chat with the assistant.

    Sprint 4 version:
    This does not use an LLM yet.
    It uses a deterministic orchestrator to route known intents
    to the right business services.
    """
    result = handle_chat_message(
        message=request.message,
        today=request.today,
    )

    return ChatResponse(**result)


@app.post("/agent-chat", response_model=AgentChatResponse, tags=["Assistant"])
def agent_chat(request: AgentChatRequest) -> AgentChatResponse:
    """
    Chat with the LLM tool-calling agent.

    Sprint 6 version:
    The LLM selects one backend tool.
    The backend validates and executes the tool.
    The LLM writes the final manager-facing answer.
    """
    result = handle_agent_chat_message(
        message=request.message,
        today=request.today,
    )

    return AgentChatResponse(**result)


@app.post("/agent-chat/v2", response_model=AgentChatV2Response, tags=["Assistant"])
def agent_chat_v2(request: AgentChatRequest) -> AgentChatV2Response:
    """
    Chat with the multi-step LLM agent (LangGraph).

    Unlike /agent-chat (which selects exactly one tool), this runs a reasoning
    loop: the LLM can call several tools in sequence before answering. The
    business logic stays in the deterministic tools; the LLM only orchestrates
    and phrases the final answer. `tool_chain` exposes every tool it called, in
    order.
    """
    result = run_langgraph_agent(
        message=request.message,
        today=request.today,
    )

    return AgentChatV2Response(**result)


@app.get("/briefing", tags=["Assistant"])
def get_morning_briefing(today: str = "2026-07-03") -> dict:
    """
    Return the morning operational briefing.
    """
    return build_morning_briefing(today=today)


@app.get("/deliveries", tags=["Deliveries & Risk"])
def list_upcoming_deliveries(today: str = "2026-07-03", days: int = 14) -> dict:
    deliveries = get_upcoming_deliveries(today=today, days=days)

    return {
        "count": len(deliveries),
        "deliveries": deliveries,
    }


@app.get("/deliveries/{delivery_code}", tags=["Deliveries & Risk"])
def get_delivery(delivery_code: str) -> dict:
    delivery = get_delivery_details(delivery_code)

    if delivery is None:
        raise HTTPException(
            status_code=404,
            detail=f"Delivery {delivery_code} not found.",
        )

    return delivery


@app.get("/risks", tags=["Deliveries & Risk"])
def list_delivery_risks(today: str = "2026-07-03", days: int = 14) -> dict:
    risks = analyze_upcoming_delivery_risks(today=today, days=days)

    return {
        "count": len(risks),
        "risks": risks,
    }


@app.get("/risks/{delivery_code}", tags=["Deliveries & Risk"])
def get_delivery_risk(delivery_code: str, today: str = "2026-07-03") -> dict:
    risk = analyze_delivery_risk(delivery_code=delivery_code, today=today)

    if risk.get("found") is False:
        raise HTTPException(
            status_code=404,
            detail=f"Delivery {delivery_code} not found.",
        )

    return risk


@app.get("/risks/{delivery_code}/briefing", tags=["Business Impact (CRM)"])
def get_delivery_business_briefing(delivery_code: str, today: str = "2026-07-03") -> dict:
    """
    Return the full manager briefing for a delivery: technical risk
    combined with CRM account context (is this a strategic or at-risk
    account, should it be escalated).
    """
    briefing = build_delivery_briefing(delivery_code=delivery_code, today=today)

    if briefing["data"].get("found") is False:
        raise HTTPException(
            status_code=404,
            detail=f"Delivery {delivery_code} not found.",
        )

    return briefing


@app.get("/escalations", tags=["Business Impact (CRM)"])
def list_delivery_escalations(today: str = "2026-07-03", days: int = 14) -> dict:
    """
    Return every upcoming delivery that should be escalated: technical
    risk HIGH/MEDIUM combined with a STRATEGIC or AT_RISK customer account.
    """
    return list_escalations(today=today, days=days)


@app.get("/alerts", tags=["Alerts"])
def list_open_alerts() -> dict:
    alerts = get_open_alerts()

    return {
        "count": len(alerts),
        "alerts": alerts,
    }


@app.post("/alerts/{alert_code}/ack", tags=["Alerts"])
def acknowledge_existing_alert(alert_code: str) -> dict:
    result = acknowledge_alert(alert_code)

    if not result["success"]:
        raise HTTPException(
            status_code=404,
            detail=result["message"],
        )

    return result


@app.get("/supplier-updates", tags=["Suppliers"])
def list_supplier_updates() -> dict:
    updates = get_supplier_updates()

    return {
        "count": len(updates),
        "updates": updates,
    }


@app.get("/supplier-updates/{supplier_code}", tags=["Suppliers"])
def list_updates_for_supplier(supplier_code: str) -> dict:
    updates = get_supplier_updates(supplier_code=supplier_code)

    return {
        "count": len(updates),
        "supplier_code": supplier_code,
        "updates": updates,
    }


@app.get("/agent/tool-calls", tags=["Agent Observability"])
def list_agent_tool_calls(limit: int = 20) -> list[dict]:
    """
    Return recent agent tool-call logs.

    This makes the agent observable:
    user message, selected tool, arguments, success status and sources.
    """
    return get_recent_agent_tool_calls(limit=limit)


@app.get("/agent/tool-calls/{call_id}", tags=["Agent Observability"])
def get_agent_tool_call_by_id(call_id: int) -> dict:
    """
    Return one agent tool-call log by ID.
    """
    tool_call = get_agent_tool_call(call_id)

    if tool_call is None:
        raise HTTPException(status_code=404, detail="Agent tool call not found")

    return tool_call