import logging

from fastapi import APIRouter, HTTPException

from core.ai_router import AIRouter, NoProviderAvailableError
from core.ai_service import AIService
from core.models import AIRequest, AIResponse
from providers.cloud.openai.provider import OpenAIProvider
from providers.local.ollama.provider import OllamaProvider


router = APIRouter()

logger = logging.getLogger("dave")

cloud_provider = OpenAIProvider()
local_provider = OllamaProvider()

ai_router = AIRouter(
    cloud_provider=cloud_provider,
    local_provider=local_provider,
)


@router.post("/chat", response_model=AIResponse)
async def chat(request: AIRequest) -> AIResponse:
    try:
        logger.info(
            "AI request received | mode=%s",
            request.mode.value,
        )

        provider = await ai_router.get_provider(request.mode)

        logger.info(
            "AI provider selected | mode=%s | provider=%s",
            request.mode.value,
            provider.name,
        )

        ai_service = AIService(provider)

        response_text = await ai_service.generate(request.prompt)

        logger.info(
            "AI request completed | mode=%s | provider=%s",
            request.mode.value,
            provider.name,
        )

        return AIResponse(
            provider=provider.name,
            mode=request.mode,
            response=response_text,
        )

    except NoProviderAvailableError as exc:
        logger.exception(
            "No AI provider available | mode=%s",
            request.mode.value,
        )

        raise HTTPException(
            status_code=503,
            detail={
                "message": "No AI providers are currently available.",
                "mode": request.mode.value,
                "online": exc.online,
                "local_available": exc.local_available,
                "cloud_available": exc.cloud_available,
            },
        ) from exc

    except RuntimeError as exc:
        logger.exception(
            "AI routing failed | mode=%s",
            request.mode.value,
        )

        raise HTTPException(
            status_code=503,
            detail={
                "message": str(exc),
                "mode": request.mode.value,
            },
        ) from exc

    except Exception as exc:
        logger.exception(
            "AI request failed | mode=%s",
            request.mode.value,
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": "AI request failed.",
                "mode": request.mode.value,
                "error": str(exc),
            },
        ) from exc