from providers.base import AIProvider


class MockAIProvider(AIProvider):
    @property
    def name(self) -> str:
        return "mock"

    async def is_available(self) -> bool:
        return True

    async def generate(self, prompt: str) -> str:
        return f"DAVE received your message: {prompt}"