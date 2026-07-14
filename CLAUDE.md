# OpsInsight Agent — Claude Code Instructions

## Project
Proof-of-concept manager assistant for supply-chain / delivery-risk analysis over
mocked SQLite data (deliveries, inventory, purchase orders, suppliers, supplier
updates, alert history). It must answer: which deliveries are at risk, why, and
what action the manager should take. A React frontend (`frontend/`) consumes the API.

Layers (respect this separation):
- `app/database.py`, `app/seed.py` — data layer + mocked SQLite data
- `app/tools/` — deterministic business tools
- `app/services/` — business workflows that combine tools
- `app/agent/` — LLM orchestration, prompts, tool registry, agent execution
- `app/evals/` — LLM evaluation cases
- `app/main.py` — FastAPI endpoints
- `app/schemas.py` — API request/response models

## Language
- Explain and answer in **French**.
- Code, identifiers, comments, and commit messages in **English**.

## Working scope
- Inspect only the files directly related to the request; do not scan the whole
  repo unless the task clearly requires it.
- Start from the file the user names, then its direct imports/callers and related
  tests only when needed. Explain before reading many files.
- Make the smallest change that correctly solves the task; prefer targeted edits
  over rewrites, and keep diffs easy to review.
- Do not modify or refactor unrelated files, or clean up unrelated code.
- Do not rename files, functions, classes, routes, or DB fields unless explicitly asked.
- Preserve existing public APIs and behavior unless the request requires a change.
- Explain the plan before editing when more than one file is affected.
- Ask before architectural changes, DB schema changes, or new dependencies.
- After editing, list every modified file and why it changed.

## Technical style
- Prefer clear, deterministic business logic over generic abstractions.
- Avoid premature RAG / vector DB unless clearly needed.
- Prefer mock data, Python modules, FastAPI routes, and tests.

## AI & business-logic invariants
- Keep risk calculation and business rules deterministic and testable — never move
  them into the LLM.
- The LLM must not access the DB directly; it may only call controlled tools from
  the tool registry.
- No free-form SQL generation.
- Preserve the fallback behavior when the LLM is disabled or unavailable.
- Preserve source attribution and tool-call observability.

## Testing
- Run the tests related to the changed behavior first; run the full suite when the
  change is broad.
- If a test fails, say whether the failure is caused by the change or pre-existing.
- Do not edit tests just to make them pass unless the expected behavior legitimately changed.
- Add tests for new business logic when possible.

## Secrets & safety
- Never commit `.env` or `LLM_API_KEY`; if needed, add only a `.env.example` with empty values.
- `/seed` wipes and reseeds the DB — treat it as destructive.

## Communication
- Explain as if to a junior developer; be direct about risks, uncertainty, and trade-offs.
- State assumptions before editing when the request is ambiguous.
- Do not claim success without running the relevant verification.

## Commands
- Tests: `pytest`
- API: `uvicorn app.main:app --reload`
- Commit messages end with: `Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>`
