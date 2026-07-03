# OpsInsight Agent

OpsInsight Agent is a small proof-of-concept manager assistant for supply chain and delivery risk analysis.

The goal is to simulate an industrial environment where operational data is spread across multiple internal systems: deliveries, inventory, purchase orders, suppliers, supplier updates, and alert history.

The assistant helps a manager identify delivery risks, understand why a risk exists, and decide what action should be taken.

---

## Business Problem

In an industrial environment, delivery risks often come from multiple connected causes:

- a critical part is missing
- inventory is empty
- a supplier is late
- a purchase order has not been received
- a delivery date is approaching
- a supplier update mentions possible delays
- a previous alert has not been acknowledged

A manager usually needs to check several systems to understand the real situation.

OpsInsight Agent aims to reduce this effort by connecting to multiple mocked systems, analyzing the data, and producing clear operational insights.

---

## Example Questions

The assistant should eventually answer questions such as:

- Which deliveries are at risk this week?
- Why is delivery D-102 at high risk?
- Which supplier is causing the most risk?
- What changed since yesterday?
- Give me this morning's operational briefing.
- What should I prioritize today?
- Mark alert A-1001 as acknowledged.

---

## Why an Agent?

A simple script is enough when the business rule is fixed and repetitive.

Example:

> If inventory is 0 and delivery date is within 7 days, create an alert.

However, an agent becomes useful when the user request is variable, vague, or requires combining multiple sources.

Example:

> Is the Radar Control Unit project safe for next week?

To answer this, the assistant may need to:
- identify the project
- find upcoming deliveries
- check required parts
- check inventory
- check purchase orders
- check supplier updates
- analyze the risk
- summarize the result for a manager

The agent is not meant to replace deterministic business logic.

The design principle is:

> Deterministic rules should be implemented as testable tools.  
> The agent should orchestrate these tools and communicate the result clearly.

---

## Core Design Principle

OpsInsight Agent separates critical business logic from the AI layer.

The system is designed in layers:

1. Data layer  
   Stores mocked operational data.

2. Tool layer  
   Provides controlled functions to access and analyze data.

3. Service layer  
   Combines several tools into business workflows.

4. Agent layer  
   Understands user intent, selects the right tools, and produces a manager-facing response.

5. API layer  
   Exposes the system through FastAPI endpoints.

---

## Target Architecture

```text
User / Manager
    |
    v
FastAPI API
    |
    v
Agent Orchestrator
    |
    +--> Delivery Tool
    +--> Inventory Tool
    +--> Purchase Order Tool
    +--> Supplier Tool
    +--> Risk Tool
    +--> Alert Tool
    |
    v
Structured insight
    |
    v
Manager-facing answer with sources and recommended actions