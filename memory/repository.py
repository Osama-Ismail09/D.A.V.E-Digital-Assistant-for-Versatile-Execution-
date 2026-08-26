from abc import ABC, abstractmethod

from memory.models import (
    Conversation,
    DurableMemory,
    KnowledgeChunk,
    KnowledgeDocument,
    KnowledgeScope,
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

    @abstractmethod
    def create_knowledge_document(
        self,
        document: KnowledgeDocument,
    ) -> KnowledgeDocument:
        pass

    @abstractmethod
    def get_knowledge_document(
        self,
        document_id: str,
    ) -> KnowledgeDocument | None:
        pass

    @abstractmethod
    def list_knowledge_documents(
        self,
        *,
        scope: KnowledgeScope | None = None,
        conversation_id: str | None = None,
    ) -> list[KnowledgeDocument]:
        pass

    @abstractmethod
    def update_knowledge_document(
        self,
        document: KnowledgeDocument,
    ) -> KnowledgeDocument:
        pass

    @abstractmethod
    def delete_knowledge_document(
        self,
        document_id: str,
    ) -> bool:
        pass

    @abstractmethod
    def add_knowledge_chunk(
        self,
        chunk: KnowledgeChunk,
    ) -> KnowledgeChunk:
        pass

    @abstractmethod
    def get_knowledge_chunks(
        self,
        document_id: str,
    ) -> list[KnowledgeChunk]:
        pass

    @abstractmethod
    def delete_knowledge_chunks(
        self,
        document_id: str,
    ) -> int:
        pass