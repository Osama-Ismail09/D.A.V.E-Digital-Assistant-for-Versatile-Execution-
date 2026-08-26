from pydantic import BaseModel

from core.ai_router import RoutingMode


class AIRequest(BaseModel):
    prompt: str
    mode: RoutingMode = RoutingMode.AUTO
    conversation_id: str | None = None


class AIResponse(BaseModel):
    provider: str
    mode: RoutingMode
    conversation_id: str
    response: str