from abc import ABC, abstractmethod

from memory.models import (
    Conversation,
    DurableMemory,
    MemorySettings,
    Message,
)


class MemoryRepository(ABC):
    @abstractmethod
    def create_conversation(
        self,
        conversation: Conversation,
    ) -> Conversation:
        pass

    @abstractmethod
    def get_conversation(
        self,
        conversation_id: str,
    ) -> Conversation | None:
        pass

    @abstractmethod
    def list_conversations(
        self,
    ) -> list[Conversation]:
        pass

    @abstractmethod
    def delete_conversation(
        self,
        conversation_id: str,
    ) -> bool:
        pass

    @abstractmethod
    def add_message(
        self,
        message: Message,
    ) -> Message:
        pass

    @abstractmethod
    def get_messages(
        self,
        conversation_id: str,
    ) -> list[Message]:
        pass

    @abstractmethod
    def save_durable_memory(
        self,
        memory: DurableMemory,
    ) -> DurableMemory:
        pass

    @abstractmethod
    def get_durable_memory(
        self,
        memory_id: str,
    ) -> DurableMemory | None:
        pass

    @abstractmethod
    def list_durable_memories(
        self,
    ) -> list[DurableMemory]:
        pass

    @abstractmethod
    def update_durable_memory(
        self,
        memory: DurableMemory,
    ) -> DurableMemory:
        pass

    @abstractmethod
    def delete_durable_memory(
        self,
        memory_id: str,
    ) -> bool:
        pass

    @abstractmethod
    def get_memory_settings(
        self,
    ) -> MemorySettings:
        pass

    @abstractmethod
    def update_memory_settings(
        self,
        settings: MemorySettings,
    ) -> MemorySettings:
        pass