import uuid


class DAVEError(Exception):
    def __init__(
        self,
        message: str,
        *,
        code: str = "DAVE_ERROR",
    ) -> None:
        self.message = message
        self.code = code
        self.diagnostic_id = f"DAVE-{uuid.uuid4().hex[:8].upper()}"

        super().__init__(message)


class AIUnavailableError(DAVEError):
    def __init__(self, message: str = "No AI provider is available.") -> None:
        super().__init__(
            message,
            code="AI_UNAVAILABLE",
        )


class AIProviderError(DAVEError):
    def __init__(self, message: str = "The AI provider failed.") -> None:
        super().__init__(
            message,
            code="AI_PROVIDER_ERROR",
        )