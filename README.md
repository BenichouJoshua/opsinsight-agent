# OpsInsight Agent

OpsInsight Agent is a proof-of-concept manager assistant for supply chain and delivery risk analysis.

The project simulates an industrial environment where operational data is spread across several internal systems: projects, deliveries, critical parts, inventory, purchase orders, suppliers, supplier updates, and alert history.

The assistant helps a manager identify delivery risks, understand why a risk exists, see which sources support the analysis, and decide what action should be taken.

---

## Project Goal

The goal of this project is not to build a generic chatbot.

The goal is to demonstrate how an AI agent can be safely connected to business systems through controlled tools.

OpsInsight Agent follows a simple principle:

> Deterministic business logic should be implemented as testable backend tools.  
> The LLM should orchestrate those tools and communicate the result clearly.

---

## Business Problem

In an industrial environment, delivery risks usually come from multiple connected causes:

- a critical part is missing
- inventory is empty
- a supplier is late
- a purchase order is expected after the delivery date
- a delivery date is approaching
- a supplier update mentions possible delay
- an existing alert has not been acknowledged

A manager often needs to check several systems to understand the real situation.

OpsInsight Agent reduces that effort by analyzing mocked operational data and producing clear, sourced, manager-facing insights.

---

## Example Questions

The assistant can answer questions such as:

- Give me the morning briefing.
- Which deliveries are at risk?
- Is D-102 at risk?
- Why is D-205 high risk?
- What did SUP-B say recently?
- Show me open alerts.
- Acknowledge A-1001.
- Can you order pizza for the team?

The last example is intentionally out of scope. The agent should refuse it by selecting `unknown`.

---

## Current Capabilities

The current version includes:

- mocked operational database with SQLite
- deterministic business tools
- delivery risk analysis, combining inventory shortages, late purchase orders,
  and supplier update severity
- supplier update retrieval
- open alert retrieval
- alert acknowledgment
- FastAPI backend
- deterministic assistant endpoint
- Gemini-powered manager-facing responses
- controlled LLM tool calling
- persistent agent tool-call logs
- tool selection evaluation runner
- automated pytest suite for business logic

---

## Running Tests

Business logic (`risk_tools`, `risk_service`, `alert_tools`, `delivery_tools`) is
covered by an automated pytest suite. Every test runs against a temporary,
seeded SQLite database, so it never touches the real `opsinsight.db`.

```bash
pip install -r requirements.txt
pytest -v
```

---

## Demo Script

A short sequence to show the project working end to end, using the default
demo date `2026-07-03`.

```bash
# 1. Start the API
uvicorn app.main:app --reload

# 2. Reset and seed the mocked operational database
curl -X POST http://localhost:8000/seed

# 3. See the overall risk picture for the next 14 days
curl http://localhost:8000/risks

# 4. Understand why D-102 is HIGH risk:
#    missing critical part, a late purchase order, and a HIGH severity
#    supplier update, all surfaced with their sources
curl http://localhost:8000/risks/D-102

# 5. Understand why D-205 is HIGH risk, including the recommended
#    approved alternative part (BOARD-A12-ALT)
curl http://localhost:8000/risks/D-205

# 6. List open alerts and acknowledge one
curl http://localhost:8000/alerts
curl -X POST http://localhost:8000/alerts/A-1001/ack

# 7. Ask the LLM tool-calling agent directly (requires a Gemini API key in .env)
curl -X POST http://localhost:8000/agent-chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Why is D-205 at risk?", "today": "2026-07-03"}'
```

---

## Architecture Overview

```text
User / Manager
    |
    v
FastAPI API
    |
    +----------------------+
    |                      |
    v                      v
/chat                  /agent-chat
Deterministic          LLM tool-calling
routing                agent
    |                      |
    |                      v
    |                 Gemini selects
    |                 tool_name + arguments
    |                      |
    |                      v
    |                 Tool Registry
    |                 allowlist validation
    |                      |
    +----------+-----------+
               |
               v
        Business Services
        risk_service
        briefing_service
               |
               v
        Deterministic Tools
        delivery_tools
        inventory_tools
        purchase_order_tools
        supplier_tools
        risk_tools
        alert_tools
               |
               v
        SQLite Database
        mocked operational systems