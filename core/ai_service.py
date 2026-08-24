from providers.base import AIProvider


class AIService:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    async def generate(self, prompt: str) -> str:
        if not await self.provider.is_available():
            raise RuntimeError(
                f"AI provider '{self.provider.name}' is unavailable."
            )

        return await self.provider.generate(prompt)