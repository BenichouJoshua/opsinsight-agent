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