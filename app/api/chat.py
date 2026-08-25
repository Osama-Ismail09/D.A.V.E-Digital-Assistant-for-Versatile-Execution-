import logging

from fastapi import APIRouter, HTTPException

from core.ai_router import AIRouter, NoProviderAvailableError
from core.ai_service import AIService
from core.errors import DAVEError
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
        logger.error(
            "No AI provider available | "
            "diagnostic_id=%s | "
            "mode=%s | "
            "online=%s | "
            "local_available=%s | "
            "cloud_available=%s",
            exc.diagnostic_id,
            request.mode.value,
            exc.online,
            exc.local_available,
            exc.cloud_available,
        )

        raise HTTPException(
            status_code=503,
            detail={
                "message": exc.message,
                "code": exc.code,
                "diagnostic_id": exc.diagnostic_id,
                "mode": request.mode.value,
                "online": exc.online,
                "local_available": exc.local_available,
                "cloud_available": exc.cloud_available,
            },
        ) from exc

    except RuntimeError as exc:
        logger.error(
            "AI routing failed | mode=%s | error=%s",
            request.mode.value,
            str(exc),
        )

        raise HTTPException(
            status_code=503,
            detail={
                "message": str(exc),
                "mode": request.mode.value,
            },
        ) from exc

    except DAVEError as exc:
        logger.error(
            "DAVE error | "
            "diagnostic_id=%s | "
            "code=%s | "
            "mode=%s | "
            "message=%s",
            exc.diagnostic_id,
            exc.code,
            request.mode.value,
            exc.message,
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": exc.message,
                "code": exc.code,
                "diagnostic_id": exc.diagnostic_id,
                "mode": request.mode.value,
            },
        ) from exc

    except Exception:
        logger.exception(
            "Unexpected AI request failure | mode=%s",
            request.mode.value,
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected AI error occurred.",
                "mode": request.mode.value,
            },
        )