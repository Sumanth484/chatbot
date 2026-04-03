from pydantic import BaseModel, Field
from typing import List, Optional


class ChatMessage(BaseModel):
    role: str = Field(..., description="system/user/assistant")
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]


class ChatResponse(BaseModel):
    reply: str


class LogAnalysisRequest(BaseModel):
    logs: str = Field(..., min_length=1, description="DevOps log text to analyze")
    context: Optional[str] = Field(None, description="Optional context about the environment or service")


class LogAnalysisResponse(BaseModel):
    summary: str
    root_cause: str
    remediation: str
    next_steps: str
