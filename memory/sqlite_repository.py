from datetime import datetime

from memory.database import get_connection
from memory.models import (
    Conversation,
    DurableMemory,
    MemorySettings,
    Message,
    MemorySource,
    MemoryStatus,
    MessageRole,
)
from memory.repository import MemoryRepository


class SQLiteMemoryRepository(MemoryRepository):
    def create_conversation(
        self,
        conversation: Conversation,
    ) -> Conversation:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO conversations (
                    id,
                    title,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    conversation.id,
                    conversation.title,
                    conversation.created_at.isoformat(),
                    conversation.updated_at.isoformat(),
                ),
            )

        return conversation

    def get_conversation(
        self,
        conversation_id: str,
    ) -> Conversation | None:
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT
                    id,
                    title,
                    created_at,
                    updated_at
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,),
            ).fetchone()

        if row is None:
            return None

        return Conversation(
            id=row["id"],
            title=row["title"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def list_conversations(
        self,
    ) -> list[Conversation]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    title,
                    created_at,
                    updated_at
                FROM conversations
                ORDER BY updated_at DESC
                """
            ).fetchall()

        return [
            Conversation(
                id=row["id"],
                title=row["title"],
                created_at=datetime.fromisoformat(row["created_at"]),
                updated_at=datetime.fromisoformat(row["updated_at"]),
            )
            for row in rows
        ]

    def delete_conversation(
        self,
        conversation_id: str,
    ) -> bool:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM conversations
                WHERE id = ?
                """,
                (conversation_id,),
            )

        return cursor.rowcount > 0

    def add_message(
        self,
        message: Message,
    ) -> Message:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO messages (
                    id,
                    conversation_id,
                    role,
                    content,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    message.id,
                    message.conversation_id,
                    message.role.value,
                    message.content,
                    message.created_at.isoformat(),
                ),
            )

            connection.execute(
                """
                UPDATE conversations
                SET updated_at = ?
                WHERE id = ?
                """,
                (
                    message.created_at.isoformat(),
                    message.conversation_id,
                ),
            )

        return message

    def get_messages(
        self,
        conversation_id: str,
    ) -> list[Message]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    conversation_id,
                    role,
                    content,
                    created_at
                FROM messages
                WHERE conversation_id = ?
                ORDER BY created_at ASC
                """,
                (conversation_id,),
            ).fetchall()

        return [
            Message(
                id=row["id"],
                conversation_id=row["conversation_id"],
                role=MessageRole(row["role"]),
                content=row["content"],
                created_at=datetime.fromisoformat(row["created_at"]),
            )
            for row in rows
        ]

    def save_durable_memory(
        self,
        memory: DurableMemory,
    ) -> DurableMemory:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO durable_memories (
                    id,
                    key,
                    value,
                    category,
                    source,
                    source_conversation_id,
                    status,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    memory.id,
                    memory.key,
                    memory.value,
                    memory.category,
                    memory.source.value,
                    memory.source_conversation_id,
                    memory.status.value,
                    memory.created_at.isoformat(),
                    memory.updated_at.isoformat(),
                ),
            )

        return memory

    def get_durable_memory(
        self,
        memory_id: str,
    ) -> DurableMemory | None:
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM durable_memories
                WHERE id = ?
                """,
                (memory_id,),
            ).fetchone()

        if row is None:
            return None

        return self._row_to_durable_memory(row)

    def list_durable_memories(
        self,
    ) -> list[DurableMemory]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT *
                FROM durable_memories
                ORDER BY updated_at DESC
                """
            ).fetchall()

        return [
            self._row_to_durable_memory(row)
            for row in rows
        ]

    def update_durable_memory(
        self,
        memory: DurableMemory,
    ) -> DurableMemory:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE durable_memories
                SET
                    key = ?,
                    value = ?,
                    category = ?,
                    source = ?,
                    source_conversation_id = ?,
                    status = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    memory.key,
                    memory.value,
                    memory.category,
                    memory.source.value,
                    memory.source_conversation_id,
                    memory.status.value,
                    memory.updated_at.isoformat(),
                    memory.id,
                ),
            )

        if cursor.rowcount == 0:
            raise ValueError(
                f"Durable memory not found: {memory.id}"
            )

        return memory

    def delete_durable_memory(
        self,
        memory_id: str,
    ) -> bool:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM durable_memories
                WHERE id = ?
                """,
                (memory_id,),
            )

        return cursor.rowcount > 0

    def get_memory_settings(
        self,
    ) -> MemorySettings:
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT personal_memory_enabled
                FROM memory_settings
                WHERE id = 1
                """
            ).fetchone()

        if row is None:
            raise RuntimeError(
                "Memory settings row is missing."
            )

        return MemorySettings(
            personal_memory_enabled=bool(
                row["personal_memory_enabled"]
            )
        )

    def update_memory_settings(
        self,
        settings: MemorySettings,
    ) -> MemorySettings:
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE memory_settings
                SET personal_memory_enabled = ?
                WHERE id = 1
                """,
                (
                    int(settings.personal_memory_enabled),
                ),
            )

        return settings

    @staticmethod
    def _row_to_durable_memory(
        row,
    ) -> DurableMemory:
        return DurableMemory(
            id=row["id"],
            key=row["key"],
            value=row["value"],
            category=row["category"],
            source=MemorySource(row["source"]),
            source_conversation_id=row[
                "source_conversation_id"
            ],
            status=MemoryStatus(row["status"]),
            created_at=datetime.fromisoformat(
                row["created_at"]
            ),
            updated_at=datetime.fromisoformat(
                row["updated_at"]
            ),
        )