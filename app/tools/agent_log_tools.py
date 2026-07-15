import json
from datetime import datetime

from app.database import get_connection


def log_agent_tool_call(
    user_message: str,
    selected_tool: str | None,
    tool_arguments: dict | None,
    success: bool,
    sources: list[str] | None,
    raw_tool_selection: dict | None,
    error: str | None = None,
    llm_used: bool = True,
    llm_error: str | None = None,
    tool_result: dict | list | None = None,
    turn_id: str | None = None,
    step_index: int | None = None,
    agent_version: str = "v1",
    answer: str | None = None,
) -> dict:
    """
    Persist one agent tool-call decision and execution result.

    This makes the agent observable and auditable. llm_used/llm_error
    must be passed in from the original LLM selection, before any
    deterministic fallback overwrites the tool selection -- otherwise
    the log loses the fact that a fallback happened.

    The multi-step agent (agent_version="v2") logs one row per tool it calls,
    grouped by turn_id and ordered by step_index, and stores each tool's
    result in tool_result so the whole reasoning chain is inspectable.
    """
    created_at = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO agent_tool_calls (
                user_message,
                selected_tool,
                tool_arguments,
                success,
                sources,
                raw_tool_selection,
                error,
                llm_used,
                llm_error,
                created_at,
                tool_result,
                turn_id,
                step_index,
                agent_version,
                answer
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_message,
                selected_tool,
                json.dumps(tool_arguments or {}),
                1 if success else 0,
                json.dumps(sources or []),
                json.dumps(raw_tool_selection or {}),
                error,
                1 if llm_used else 0,
                llm_error,
                created_at,
                json.dumps(tool_result) if tool_result is not None else None,
                turn_id,
                step_index,
                agent_version,
                answer,
            ),
        )

        conn.commit()

        call_id = cursor.lastrowid

    return {
        "id": call_id,
        "user_message": user_message,
        "selected_tool": selected_tool,
        "tool_arguments": tool_arguments or {},
        "success": success,
        "sources": sources or [],
        "raw_tool_selection": raw_tool_selection or {},
        "error": error,
        "llm_used": llm_used,
        "llm_error": llm_error,
        "tool_result": tool_result,
        "turn_id": turn_id,
        "step_index": step_index,
        "agent_version": agent_version,
        "answer": answer,
        "created_at": created_at,
    }


def get_recent_agent_tool_calls(limit: int = 20) -> list[dict]:
    """
    Return recent agent tool-call logs.

    The most recent calls are returned first.
    """
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                id,
                user_message,
                selected_tool,
                tool_arguments,
                success,
                sources,
                raw_tool_selection,
                error,
                llm_used,
                llm_error,
                created_at,
                tool_result,
                turn_id,
                step_index,
                agent_version,
                answer
            FROM agent_tool_calls
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [_row_to_tool_call(row) for row in rows]


def get_agent_tool_call(call_id: int) -> dict | None:
    """
    Return one agent tool-call log by ID.
    """
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                id,
                user_message,
                selected_tool,
                tool_arguments,
                success,
                sources,
                raw_tool_selection,
                error,
                llm_used,
                llm_error,
                created_at,
                tool_result,
                turn_id,
                step_index,
                agent_version,
                answer
            FROM agent_tool_calls
            WHERE id = ?
            """,
            (call_id,),
        ).fetchone()

    if row is None:
        return None

    return _row_to_tool_call(row)


def _safe_json_loads(value: str | None, default):
    """
    Safely parse JSON from SQLite text fields.
    """
    if value is None:
        return default

    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default


def _row_to_tool_call(row) -> dict:
    """
    Convert a SQLite row into a clean Python dictionary.
    """
    return {
        "id": row["id"],
        "user_message": row["user_message"],
        "selected_tool": row["selected_tool"],
        "tool_arguments": _safe_json_loads(row["tool_arguments"], {}),
        "success": bool(row["success"]),
        "sources": _safe_json_loads(row["sources"], []),
        "raw_tool_selection": _safe_json_loads(row["raw_tool_selection"], {}),
        "error": row["error"],
        "llm_used": bool(row["llm_used"]),
        "llm_error": row["llm_error"],
        "tool_result": _safe_json_loads(row["tool_result"], None),
        "turn_id": row["turn_id"],
        "step_index": row["step_index"],
        "agent_version": row["agent_version"],
        "answer": row["answer"],
        "created_at": row["created_at"],
    }