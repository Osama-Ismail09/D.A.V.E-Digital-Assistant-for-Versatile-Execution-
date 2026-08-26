import logging

from fastapi import APIRouter, HTTPException

from core.ai_router import AIRouter, NoProviderAvailableError
from core.ai_service import AIService
from core.errors import DAVEError
from core.models import AIRequest, AIResponse
from memory.context_builder import ConversationContextBuilder
from memory.conversation_service import ConversationService
from memory.knowledge_retrieval import KnowledgeRetriever
from memory.memory_intent import (
    extract_explicit_memory_statement,
)
from memory.retrieval import MemoryRetriever
from memory.service import MemoryService
from memory.sqlite_repository import SQLiteMemoryRepository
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

memory_repository = SQLiteMemoryRepository()

conversation_service = ConversationService(
    repository=memory_repository,
)

memory_service = MemoryService(
    repository=memory_repository,
)

memory_retriever = MemoryRetriever(
    memory_service=memory_service,
)

knowledge_retriever = KnowledgeRetriever(
    repository=memory_repository,
)

context_builder = ConversationContextBuilder()


@router.post("/chat", response_model=AIResponse)
async def chat(request: AIRequest) -> AIResponse:
    try:
        logger.info(
            "AI request received | "
            "mode=%s | "
            "conversation_id=%s",
            request.mode.value,
            request.conversation_id,
        )

        conversation = (
            conversation_service.get_or_create_conversation(
                request.conversation_id
            )
        )

        previous_messages = (
            conversation_service.get_conversation_messages(
                conversation.id
            )
        )

        conversation_service.add_user_message(
            conversation_id=conversation.id,
            content=request.prompt,
        )

        memory_statement = (
            extract_explicit_memory_statement(
                request.prompt
            )
        )

        if memory_statement is not None:
            if not memory_service.is_personal_memory_enabled():
                response_text = (
                    "Personal memory is currently disabled. "
                    "I did not save that as durable memory."
                )

                conversation_service.add_assistant_message(
                    conversation_id=conversation.id,
                    content=response_text,
                )

                logger.info(
                    "Durable memory request rejected | "
                    "reason=memory_disabled | "
                    "conversation_id=%s",
                    conversation.id,
                )

                return AIResponse(
                    provider="dave-memory",
                    mode=request.mode,
                    conversation_id=conversation.id,
                    response=response_text,
                )

            stored_memory = (
                memory_service.remember_explicit_statement(
                    memory_statement,
                    source_conversation_id=conversation.id,
                )
            )

            response_text = (
                "I'll remember that: "
                f"{stored_memory.value}"
            )

            conversation_service.add_assistant_message(
                conversation_id=conversation.id,
                content=response_text,
            )

            logger.info(
                "Durable memory stored | "
                "memory_id=%s | "
                "conversation_id=%s",
                stored_memory.id,
                conversation.id,
            )

            return AIResponse(
                provider="dave-memory",
                mode=request.mode,
                conversation_id=conversation.id,
                response=response_text,
            )

        relevant_memories = (
            memory_retriever.retrieve(
                request.prompt
            )
        )

        logger.info(
            "Durable memory retrieval completed | "
            "conversation_id=%s | "
            "results=%s",
            conversation.id,
            len(relevant_memories),
        )

        knowledge_results = (
            knowledge_retriever.retrieve(
                request.prompt,
                conversation_id=conversation.id,
            )
        )

        logger.info(
            "Knowledge retrieval completed | "
            "conversation_id=%s | "
            "results=%s",
            conversation.id,
            len(knowledge_results),
        )

        context = context_builder.build(
            messages=previous_messages,
            current_prompt=request.prompt,
            durable_memories=relevant_memories,
            knowledge_results=knowledge_results,
        )

        provider = await ai_router.get_provider(
            request.mode
        )

        logger.info(
            "AI provider selected | "
            "mode=%s | "
            "provider=%s | "
            "conversation_id=%s",
            request.mode.value,
            provider.name,
            conversation.id,
        )

        ai_service = AIService(provider)

        response_text = await ai_service.generate(
            context
        )

        conversation_service.add_assistant_message(
            conversation_id=conversation.id,
            content=response_text,
        )

        logger.info(
            "AI request completed | "
            "mode=%s | "
            "provider=%s | "
            "conversation_id=%s",
            request.mode.value,
            provider.name,
            conversation.id,
        )

        return AIResponse(
            provider=provider.name,
            mode=request.mode,
            conversation_id=conversation.id,
            response=response_text,
        )

    except ValueError as exc:
        logger.warning(
            "Conversation or knowledge error | "
            "mode=%s | "
            "conversation_id=%s | "
            "error=%s",
            request.mode.value,
            request.conversation_id,
            str(exc),
        )

        raise HTTPException(
            status_code=404,
            detail={
                "message": str(exc),
                "mode": request.mode.value,
                "conversation_id": request.conversation_id,
            },
        ) from exc

    except NoProviderAvailableError as exc:
        logger.error(
            "No AI provider available | "
            "diagnostic_id=%s | "
            "mode=%s | "
            "online=%s | "
            "local_available=%s | "
            "cloud_available=%s | "
            "conversation_id=%s",
            exc.diagnostic_id,
            request.mode.value,
            exc.online,
            exc.local_available,
            exc.cloud_available,
            request.conversation_id,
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
                "conversation_id": request.conversation_id,
            },
        ) from exc

    except RuntimeError as exc:
        logger.error(
            "DAVE runtime failure | "
            "mode=%s | "
            "conversation_id=%s | "
            "error=%s",
            request.mode.value,
            request.conversation_id,
            str(exc),
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": str(exc),
                "mode": request.mode.value,
                "conversation_id": request.conversation_id,
            },
        ) from exc

    except DAVEError as exc:
        logger.error(
            "DAVE error | "
            "diagnostic_id=%s | "
            "code=%s | "
            "mode=%s | "
            "conversation_id=%s | "
            "message=%s",
            exc.diagnostic_id,
            exc.code,
            request.mode.value,
            request.conversation_id,
            exc.message,
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": exc.message,
                "code": exc.code,
                "diagnostic_id": exc.diagnostic_id,
                "mode": request.mode.value,
                "conversation_id": request.conversation_id,
            },
        ) from exc

    except Exception:
        logger.exception(
            "Unexpected AI request failure | "
            "mode=%s | "
            "conversation_id=%s",
            request.mode.value,
            request.conversation_id,
        )

        raise HTTPException(
            status_code=500,
            detail={
                "message": "An unexpected AI error occurred.",
                "mode": request.mode.value,
                "conversation_id": request.conversation_id,
            },
        )