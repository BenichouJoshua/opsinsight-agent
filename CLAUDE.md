# OpsInsight Agent — Claude Code Instructions

## Project goal
OpsInsight Agent is a proof-of-concept manager assistant for supply chain and delivery risk analysis.

The goal is to simulate an industrial environment where operational data is spread across:
- deliveries
- inventory
- purchase orders
- suppliers
- supplier updates
- alert history

The assistant should help a manager identify delivery risks, understand why a risk exists, and decide what action should be taken.

## Current priority
Build the smallest impressive POC that can answer:
- Which deliveries are at risk?
- Why is a specific delivery at risk?
- What action should the manager take?

## Technical style
- Keep the architecture simple.
- Prefer clear business logic over generic abstractions.
- Avoid premature RAG/vector DB unless clearly needed.
- Avoid frontend unless explicitly requested.
- Prefer mock data, Python modules, FastAPI routes, and tests.

## Language
- Explain in French.
- Code, identifiers, comments and commit messages can be in English.

## Working rules
- First analyze, then propose a plan, then wait for approval.
- Do not modify files without explaining the plan.
- Keep diffs small.
- Do not refactor unrelated files.
- Add tests for business logic when possible.
- Run tests after changes if possible.
- Summarize changed files and why they changed.

## Commands
- Run tests: pytest
- Run API: uvicorn app.main:app --reload
