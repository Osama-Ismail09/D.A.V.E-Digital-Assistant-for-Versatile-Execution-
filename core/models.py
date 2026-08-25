from pydantic import BaseModel

from core.ai_router import RoutingMode


class AIRequest(BaseModel):
    prompt: str
    mode: RoutingMode = RoutingMode.AUTO


class AIResponse(BaseModel):
    provider: str
    mode: RoutingMode
    response: str