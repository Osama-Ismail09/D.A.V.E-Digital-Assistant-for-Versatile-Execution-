from openai import AsyncOpenAI

from core.settings import settings
from providers.base import AIProvider


class OpenAIProvider(AIProvider):
    def __init__(self) -> None:
        self._client = AsyncOpenAI(
            api_key=settings.openai_api_key,
        )

    @property
    def name(self) -> str:
        return "openai"

    async def is_available(self) -> bool:
        return bool(settings.openai_api_key)

    async def generate(self, prompt: str) -> str:
        response = await self._client.responses.create(
            model=settings.openai_model,
            input=prompt,
        )

        return response.output_text