from abc import ABC, abstractmethod


class AIProvider(ABC):
    """
    Base interface for every AI provider used by DAVE.

    Cloud and local AI providers must implement this interface.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Human-readable provider name.
        """
        raise NotImplementedError

    @abstractmethod
    async def is_available(self) -> bool:
        """
        Check whether this provider is currently available.
        """
        raise NotImplementedError

    @abstractmethod
    async def generate(self, prompt: str) -> str:
        """
        Generate a response from the AI provider.
        """
        raise NotImplementedError