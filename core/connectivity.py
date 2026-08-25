import httpx


class ConnectivityDetector:
    def __init__(
        self,
        test_url: str = "https://api.openai.com",
        timeout: float = 3.0,
    ) -> None:
        self.test_url = test_url
        self.timeout = timeout

    async def is_online(self) -> bool:
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                follow_redirects=True,
            ) as client:
                response = await client.get(self.test_url)

            return response.status_code < 500

        except httpx.HTTPError:
            return False