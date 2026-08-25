import httpx

from core.settings import settings
from providers.base import AIProvider


class OllamaProvider(AIProvider):
    @property
    def name(self) -> str:
        return "ollama"

    async def is_available(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(
                    f"{settings.ollama_base_url}/api/tags"
                )

            return response.status_code == 200

        except httpx.HTTPError:
            return False

    async def generate(self, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{settings.ollama_base_url}/api/generate",
                json={
                    "model": settings.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                },
            )

            response.raise_for_status()

            data = response.json()

            return data["response"] 