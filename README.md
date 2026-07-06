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
- delivery risk analysis
- supplier update retrieval
- open alert retrieval
- alert acknowledgment
- FastAPI backend
- deterministic assistant endpoint
- Gemini-powered manager-facing responses
- controlled LLM tool calling
- persistent agent tool-call logs
- tool selection evaluation runner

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