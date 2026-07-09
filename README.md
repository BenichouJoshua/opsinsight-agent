# OpsInsight Agent

OpsInsight Agent is a proof-of-concept manager assistant for supply chain and delivery risk analysis.

The project simulates an industrial environment where operational data is spread across several internal systems: projects, deliveries, critical parts, inventory, purchase orders, suppliers, supplier updates, alert history, and a CRM holding customer account context.

The assistant helps a manager identify delivery risks, understand why a risk exists, see which sources support the analysis, and decide what action should be taken — factoring in not just the technical supply-chain picture, but which customer account is affected.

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

A technical risk also does not carry the same weight for every customer.
A HIGH risk delivery to a strategic or already at-risk account is a different
priority than the same risk on a standard account — information that lives
in a separate system (CRM), not in supply-chain data.

A manager often needs to check several systems to understand the real situation.

OpsInsight Agent reduces that effort by analyzing mocked operational data and producing clear, sourced, manager-facing insights.

---

## Example Questions

The assistant can answer questions such as:

- Give me the morning briefing.
- Which deliveries are at risk?
- Is D-102 at risk?
- Why is D-205 high risk?
- Should D-102 be escalated given the account it ships to?
- Which strategic or at-risk accounts have a delivery at risk this month?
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
- CRM cross-reference: escalation logic that combines technical risk with
  customer account status (STRATEGIC / AT_RISK / STANDARD), both for a
  single delivery and as a cross-delivery escalation overview
- supplier update retrieval
- open alert retrieval
- alert acknowledgment
- FastAPI backend
- deterministic assistant endpoint
- Gemini-powered manager-facing responses
- controlled LLM tool calling, with the full set of business tools
  (risk, business impact/CRM, deliveries, inventory, purchase orders,
  suppliers, alerts) available to the LLM through an allowlisted registry
- resilient agent: if the LLM is disabled or the call fails (bad key,
  quota, network), the agent falls back to deterministic keyword-based
  tool selection instead of crashing, and reports `llm_used`/`llm_error`
  transparently so the manager knows whether AI was actually involved
- persistent agent tool-call logs
- tool selection evaluation runner
- automated pytest suite for business logic

---

## Running Tests

Business logic (`risk_tools`, `risk_service`, `alert_tools`, `delivery_tools`,
`customer_tools`, `business_impact_service`) and the LLM tool allowlist
(`tool_registry`) are covered by an automated pytest suite. Every test runs
against a temporary, seeded SQLite database, so it never touches the real
`opsinsight.db`.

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

# 6. Cross-reference with the CRM: same HIGH risk, different business
#    weight depending on the account (STRATEGIC vs AT_RISK vs STANDARD)
curl http://localhost:8000/risks/D-102/briefing   # STRATEGIC account -> escalate
curl http://localhost:8000/risks/D-520/briefing   # AT_RISK account -> escalate
curl http://localhost:8000/risks/D-415/briefing   # STANDARD account, MEDIUM risk -> no escalation

# 7. Cross-delivery view: every delivery that should be escalated right now,
#    without asking about one delivery at a time
curl http://localhost:8000/escalations

# 8. List open alerts and acknowledge one
curl http://localhost:8000/alerts
curl -X POST http://localhost:8000/alerts/A-1001/ack

# 9. Ask the LLM tool-calling agent directly
#    (requires ENABLE_LLM=true and LLM_API_KEY set in .env; currently backed by Gemini)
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
        business_impact_service  (risk x CRM account context)
               |
               v
        Deterministic Tools
        delivery_tools
        inventory_tools
        purchase_order_tools
        supplier_tools
        risk_tools
        alert_tools
        customer_tools  (mocked CRM)
               |
               v
        SQLite Database
        mocked operational systems, including a CRM-like customers table