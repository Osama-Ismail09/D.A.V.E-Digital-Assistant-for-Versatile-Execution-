import logging

from fastapi import APIRouter, HTTPException

from core.ai_service import AIService
from core.models import AIRequest, AIResponse
from providers.cloud.openai.provider import OpenAIProvider


router = APIRouter()

logger = logging.getLogger("dave")

provider = OpenAIProvider()
ai_service = AIService(provider)


@router.post("/chat", response_model=AIResponse)
async def chat(request: AIRequest) -> AIResponse:
    try:
        logger.info(
            "AI request received | provider=%s",
            provider.name,
        )

        response_text = await ai_service.generate(request.prompt)

        logger.info(
            "AI request completed | provider=%s",
            provider.name,
        )

        return AIResponse(
            provider=provider.name,
            response=response_text,
        )

    except Exception as exc:
        logger.exception(
            "AI request failed | provider=%s",
            provider.name,
        )

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc