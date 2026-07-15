"""
Tests for the multi-step LangGraph agent.

The LLM's decisions are scripted with a fake chat model, so the REAL graph runs
deterministically: real state, real loop, real ToolNode, real allowlist, real
tools against the seeded test DB. Only the model output is faked -- no network
call, no quota, fully reproducible.
"""

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.agent import langgraph_agent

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
            tool_calls=[_tool_call("get_risk_summary_tool", {"today": TODAY, "days": 14}, "c1")],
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
        "get_risk_summary_tool",
        "explain_delivery_risk_tool",
    ]
    assert result["tool_chain"][1]["arguments"]["delivery_code"] == "D-205"
    assert result["answer"] == "Final manager answer."


def test_get_risk_summary_tool_surfaces_high_risk_delivery(test_db):
    """The @tool wrapper runs the real deterministic service against seeded data:
    D-205 must come back as a HIGH risk. No LLM involved."""
    result = langgraph_agent.get_risk_summary_tool.invoke({"today": TODAY, "days": 14})

    high_codes = [risk["delivery_code"] for risk in result["data"]["high_risks"]]
    assert "D-205" in high_codes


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
