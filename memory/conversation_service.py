from memory.models import Conversation, Message, MessageRole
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