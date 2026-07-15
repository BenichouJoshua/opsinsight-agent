"""
Tests for the multi-step LangGraph agent.

The LLM's decisions are scripted with a fake chat model, so the REAL graph runs
deterministically: real state, real loop, real ToolNode, real allowlist, real
tools against the seeded test DB. Only the model output is faked -- no network
call, no quota, fully reproducible.
"""

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.agent import langgraph_agent
from app.tools.agent_log_tools import get_recent_agent_tool_calls

TODAY = "2026-07-15"


class _FakeChatModel:
    """Returns pre-scripted AIMessages, one per invoke, ignoring the input."""

    def __init__(self, responses):
        self._responses = list(responses)

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        return self._responses.pop(0)


def _use_scripted_llm(monkeypatch, responses):
    monkeypatch.setattr(langgraph_agent, "is_llm_enabled", lambda: True)
    monkeypatch.setattr(langgraph_agent, "_create_llm", lambda: _FakeChatModel(responses))
    # Force the cached graph to rebuild with the fake model.
    monkeypatch.setattr(langgraph_agent, "_graph", None)


def _tool_call(name, args, call_id):
    return {"name": name, "args": args, "id": call_id, "type": "tool_call"}


def test_run_agent_captures_multi_step_tool_chain(test_db, monkeypatch):
    """A scripted two-step plan drives the real graph: the second call depends
    on the first, and both are captured in order in tool_chain."""
    responses = [
        AIMessage(
            content="",
            tool_calls=[_tool_call("list_deliveries_at_risk_tool", {"today": TODAY, "days": 14}, "c1")],
        ),
        AIMessage(
            content="",
            tool_calls=[
                _tool_call("explain_delivery_risk_tool", {"delivery_code": "D-205", "today": TODAY}, "c2")
            ],
        ),
        AIMessage(content="Final manager answer."),
    ]
    _use_scripted_llm(monkeypatch, responses)

    result = langgraph_agent.run_langgraph_agent("what is at risk and why?", today=TODAY)

    assert result["llm_used"] is True
    assert result["llm_error"] is None
    assert [step["tool"] for step in result["tool_chain"]] == [
        "list_deliveries_at_risk_tool",
        "explain_delivery_risk_tool",
    ]
    assert result["tool_chain"][1]["arguments"]["delivery_code"] == "D-205"
    assert result["answer"] == "Final manager answer."


def test_list_deliveries_at_risk_tool_is_a_trimmed_projection(test_db):
    """The atomic list tool runs the real service but returns ONLY code + level +
    project, so the agent must chain to explain_delivery_risk for the detail.
    D-205 must appear as HIGH. No LLM involved."""
    result = langgraph_agent.list_deliveries_at_risk_tool.invoke({"today": TODAY, "days": 14})

    deliveries = result["deliveries"]
    d205 = next(d for d in deliveries if d["delivery_code"] == "D-205")
    assert d205["risk_level"] == "HIGH"
    # The trim is the whole point: no detailed reasons/parts/supplier leak here.
    assert set(d205.keys()) == {"delivery_code", "risk_level", "project_name"}


def test_run_agent_logs_each_step_with_its_result(test_db, monkeypatch):
    """Every tool call is persisted as a v2 log row, grouped by turn_id and
    ordered by step_index, with the tool's real result captured."""
    responses = [
        AIMessage(
            content="",
            tool_calls=[_tool_call("list_deliveries_at_risk_tool", {"today": TODAY, "days": 14}, "c1")],
        ),
        AIMessage(content="Here is the answer."),
    ]
    _use_scripted_llm(monkeypatch, responses)

    langgraph_agent.run_langgraph_agent("what is at risk?", today=TODAY)

    v2_logs = [log for log in get_recent_agent_tool_calls(limit=10) if log["agent_version"] == "v2"]
    assert len(v2_logs) == 1
    entry = v2_logs[0]
    assert entry["selected_tool"] == "list_deliveries_at_risk_tool"
    assert entry["step_index"] == 0
    assert entry["turn_id"] is not None
    # The real tool result is stored so we can see what the LLM saw.
    assert "deliveries" in entry["tool_result"]
    # The final answer is stored on the first row so the logs show the reply.
    assert entry["answer"] == "Here is the answer."


def test_run_agent_logs_turn_even_without_any_tool(test_db, monkeypatch):
    """An out-of-scope request the LLM answers directly (no tool) is still logged
    as a v2 turn with a null tool, so it is not invisible in the audit trail."""
    responses = [AIMessage(content="I can only help with delivery risk, not pizza.")]
    _use_scripted_llm(monkeypatch, responses)

    result = langgraph_agent.run_langgraph_agent("order me a pizza", today=TODAY)

    assert result["tool_chain"] == []
    v2_logs = [log for log in get_recent_agent_tool_calls(limit=10) if log["agent_version"] == "v2"]
    assert len(v2_logs) == 1
    assert v2_logs[0]["selected_tool"] is None
    assert v2_logs[0]["turn_id"] is not None


def test_run_agent_handles_empty_model_response(test_db, monkeypatch):
    """If the model returns empty text with no tool call (transient rate limit /
    safety stop), the agent shows a clear message instead of a blank bubble,
    reports llm_error, and logs the turn as failed -- not 'answered directly'."""
    # Two empties: the agent retries once before giving up.
    _use_scripted_llm(monkeypatch, [AIMessage(content=""), AIMessage(content="")])

    result = langgraph_agent.run_langgraph_agent("what is at risk?", today=TODAY)

    assert result["answer"].strip() != ""
    assert result["llm_error"] is not None
    assert result["tool_chain"] == []

    v2_logs = [log for log in get_recent_agent_tool_calls(limit=10) if log["agent_version"] == "v2"]
    assert len(v2_logs) == 1
    assert v2_logs[0]["success"] is False
    assert v2_logs[0]["error"] is not None


def test_run_agent_degrades_when_llm_disabled(monkeypatch):
    """With the LLM disabled, the agent returns a clear message instead of
    crashing, and reports llm_used=False."""
    monkeypatch.setattr(langgraph_agent, "is_llm_enabled", lambda: False)

    result = langgraph_agent.run_langgraph_agent("hello", today=TODAY)

    assert result["llm_used"] is False
    assert result["llm_error"] is None
    assert result["tool_chain"] == []
    assert "ENABLE_LLM" in result["answer"]


def test_run_agent_reports_llm_error_without_leaking_into_text(test_db, monkeypatch):
    """If the model call fails, the agent degrades gracefully: llm_error is set,
    llm_used is False, and the raw error never leaks into the user-facing text."""

    class _BoomModel:
        def bind_tools(self, tools):
            return self

        def invoke(self, messages):
            raise RuntimeError("429 rate limit exceeded")

    monkeypatch.setattr(langgraph_agent, "is_llm_enabled", lambda: True)
    monkeypatch.setattr(langgraph_agent, "_create_llm", lambda: _BoomModel())
    monkeypatch.setattr(langgraph_agent, "_graph", None)

    result = langgraph_agent.run_langgraph_agent("what is at risk?", today=TODAY)

    assert result["llm_used"] is False
    assert "429 rate limit exceeded" in result["llm_error"]
    assert result["tool_chain"] == []
    assert "429" not in result["answer"]


def test_extract_tool_chain_flattens_calls_in_order():
    """Unit test of the observability helper on a crafted message flow."""
    messages = [
        HumanMessage("q"),
        AIMessage(content="", tool_calls=[_tool_call("get_open_alerts_tool", {}, "c1")]),
        ToolMessage(content="{}", tool_call_id="c1"),
        AIMessage(content="done"),
    ]

    chain = langgraph_agent._extract_tool_chain(messages)

    assert chain == [{"tool": "get_open_alerts_tool", "arguments": {}}]
