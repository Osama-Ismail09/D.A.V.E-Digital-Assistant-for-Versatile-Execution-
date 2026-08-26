from pathlib import Path

from memory.models import (
    Conversation,
    KnowledgeScope,
    Message,
    MessageRole,
)
from memory.repository import MemoryRepository


class ConversationService:
    def __init__(
        self,
        repository: MemoryRepository,
    ) -> None:
        self.repository = repository

    def get_or_create_conversation(
        self,
        conversation_id: str | None,
    ) -> Conversation:
        if conversation_id:
            conversation = self.repository.get_conversation(
                conversation_id
            )

            if conversation is None:
                raise ValueError(
                    f"Conversation not found: {conversation_id}"
                )

            return conversation

        conversation = Conversation()

        self.repository.create_conversation(
            conversation
        )

        return conversation

    def add_user_message(
        self,
        conversation_id: str,
        content: str,
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=MessageRole.USER,
            content=content,
        )

        return self.repository.add_message(message)

    def add_assistant_message(
        self,
        conversation_id: str,
        content: str,
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=MessageRole.ASSISTANT,
            content=content,
        )

        return self.repository.add_message(message)

    def get_conversation_messages(
        self,
        conversation_id: str,
    ) -> list[Message]:
        return self.repository.get_messages(
            conversation_id
        )

    def delete_conversation(
        self,
        conversation_id: str,
    ) -> bool:
        conversation = self.repository.get_conversation(
            conversation_id
        )

        if conversation is None:
            return False

        documents = self.repository.list_knowledge_documents(
            scope=KnowledgeScope.CONVERSATION,
            conversation_id=conversation_id,
        )

        for document in documents:
            stored_path = Path(
                document.stored_path
            )

            if stored_path.exists():
                stored_path.unlink()

            parent = stored_path.parent

            if parent.exists():
                try:
                    parent.rmdir()
                except OSError:
                    pass

        return self.repository.delete_conversation(
            conversation_id
        )