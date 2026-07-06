import json

from app.tools.agent_log_tools import log_agent_tool_call
from app.agent.llm_client import generate_manager_answer, select_tool_with_llm
from app.agent.tool_registry import execute_tool


def _fallback_answer_for_tool_result(tool_name: str, tool_execution: dict) -> str:
    """
    Build a deterministic fallback answer if the LLM answer generation is disabled or fails.
    """
    if not tool_execution.get("success"):
        return f"Could not execute tool {tool_name}: {tool_execution.get('error')}"

    result = tool_execution.get("result")

    if isinstance(result, dict) and "answer" in result:
        return result["answer"]

    return (
        f"Tool {tool_name} executed successfully. "
        f"Result:\n{json.dumps(result, indent=2)}"
    )


def handle_agent_chat_message(message: str, today: str) -> dict:
    """
    LLM-based tool-calling agent.

    Steps:
    1. Ask the LLM to select a tool.
    2. Validate and execute the selected tool through the registry.
    3. Log the tool decision and execution result.
    4. Ask the LLM to generate a final manager-facing answer from the tool result.
    """
    tool_selection = select_tool_with_llm(
        user_message=message,
        today=today,
    )

    tool_name = tool_selection.get("tool_name", "unknown")
    arguments = tool_selection.get("arguments", {})

    if not isinstance(arguments, dict):
        arguments = {}

    tool_execution = execute_tool(
        tool_name=tool_name,
        arguments=arguments,
        today=today,
    )

    success = bool(tool_execution.get("success", False))
    sources = tool_execution.get("sources", [])
    error = tool_execution.get("error")

    log_entry = log_agent_tool_call(
        user_message=message,
        selected_tool=tool_name,
        tool_arguments=arguments,
        success=success,
        sources=sources,
        raw_tool_selection=tool_selection,
        error=error,
    )

    fallback_answer = _fallback_answer_for_tool_result(
        tool_name=tool_name,
        tool_execution=tool_execution,
    )

    final_answer = generate_manager_answer(
        user_message=message,
        intent=f"tool_call:{tool_name}",
        structured_data=tool_execution,
        sources=sources,
        fallback_answer=fallback_answer,
    )

    return {
        "answer": final_answer,
        "selected_tool": tool_name,
        "tool_arguments": arguments,
        "tool_result": tool_execution.get("result") if success else tool_execution,
        "sources": sources,
        "raw_tool_selection": tool_selection,
        "tool_call_log_id": log_entry["id"],
    }