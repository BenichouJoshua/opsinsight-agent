from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., description="User message to the assistant")
    today: str = Field(
        default="2026-07-03",
        description="Simulated current date in YYYY-MM-DD format",
    )


class ChatResponse(BaseModel):
    intent: str
    answer: str
    data: dict | list | None = None
    sources: list[str] = []


class AgentChatRequest(BaseModel):
    message: str = Field(..., description="User message to the tool-calling agent")
    today: str = Field(
        default="2026-07-03",
        description="Simulated current date in YYYY-MM-DD format",
    )


class AgentChatResponse(BaseModel):
    answer: str
    selected_tool: str | None = None
    tool_arguments: dict | None = None
    tool_result: dict | list | None = None
    sources: list[str] = []
    raw_tool_selection: dict | None = None
    tool_call_log_id: int | None = None
    llm_used: bool = False
    llm_error: str | None = None
    answer_error: str | None = None


class AgentChatV2Response(BaseModel):
    answer: str
    tool_chain: list[dict] = []
    llm_used: bool = False
    llm_error: str | None = None