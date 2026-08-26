from datetime import datetime

from memory.database import get_connection
from memory.models import (
    Conversation,
    DurableMemory,
    IngestionStatus,
    KnowledgeChunk,
    KnowledgeDocument,
    KnowledgeScope,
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

    def create_knowledge_document(
        self,
        document: KnowledgeDocument,
    ) -> KnowledgeDocument:
        with get_connection() as connection:
            columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(knowledge_documents)"
                ).fetchall()
            }

            if "name" in columns:
                connection.execute(
                    """
                    INSERT INTO knowledge_documents (
                        id,
                        name,
                        original_name,
                        stored_path,
                        scope,
                        conversation_id,
                        media_type,
                        size_bytes,
                        ingestion_status,
                        ingestion_error,
                        created_at,
                        updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        document.id,
                        document.original_name,
                        document.original_name,
                        document.stored_path,
                        document.scope.value,
                        document.conversation_id,
                        document.media_type,
                        document.size_bytes,
                        document.ingestion_status.value,
                        document.ingestion_error,
                        document.created_at.isoformat(),
                        document.updated_at.isoformat(),
                    ),
                )

            else:
                connection.execute(
                    """
                    INSERT INTO knowledge_documents (
                        id,
                        original_name,
                        stored_path,
                        scope,
                        conversation_id,
                        media_type,
                        size_bytes,
                        ingestion_status,
                        ingestion_error,
                        created_at,
                        updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        document.id,
                        document.original_name,
                        document.stored_path,
                        document.scope.value,
                        document.conversation_id,
                        document.media_type,
                        document.size_bytes,
                        document.ingestion_status.value,
                        document.ingestion_error,
                        document.created_at.isoformat(),
                        document.updated_at.isoformat(),
                    ),
                )

        return document

    def get_knowledge_document(
        self,
        document_id: str,
    ) -> KnowledgeDocument | None:
        with get_connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM knowledge_documents
                WHERE id = ?
                """,
                (document_id,),
            ).fetchone()

        if row is None:
            return None

        return self._row_to_knowledge_document(row)

    def list_knowledge_documents(
        self,
        *,
        scope: KnowledgeScope | None = None,
        conversation_id: str | None = None,
    ) -> list[KnowledgeDocument]:
        query = """
            SELECT *
            FROM knowledge_documents
            WHERE 1 = 1
        """

        parameters: list[object] = []

        if scope is not None:
            query += """
                AND scope = ?
            """
            parameters.append(scope.value)

        if conversation_id is not None:
            query += """
                AND conversation_id = ?
            """
            parameters.append(conversation_id)

        query += """
            ORDER BY updated_at DESC
        """

        with get_connection() as connection:
            rows = connection.execute(
                query,
                parameters,
            ).fetchall()

        return [
            self._row_to_knowledge_document(row)
            for row in rows
        ]

    def update_knowledge_document(
        self,
        document: KnowledgeDocument,
    ) -> KnowledgeDocument:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE knowledge_documents
                SET
                    original_name = ?,
                    stored_path = ?,
                    scope = ?,
                    conversation_id = ?,
                    media_type = ?,
                    size_bytes = ?,
                    ingestion_status = ?,
                    ingestion_error = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    document.original_name,
                    document.stored_path,
                    document.scope.value,
                    document.conversation_id,
                    document.media_type,
                    document.size_bytes,
                    document.ingestion_status.value,
                    document.ingestion_error,
                    document.updated_at.isoformat(),
                    document.id,
                ),
            )

        if cursor.rowcount == 0:
            raise ValueError(
                f"Knowledge document not found: {document.id}"
            )

        return document

    def delete_knowledge_document(
        self,
        document_id: str,
    ) -> bool:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM knowledge_documents
                WHERE id = ?
                """,
                (document_id,),
            )

        return cursor.rowcount > 0

    def add_knowledge_chunk(
        self,
        chunk: KnowledgeChunk,
    ) -> KnowledgeChunk:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO knowledge_chunks (
                    id,
                    document_id,
                    chunk_index,
                    content,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    chunk.id,
                    chunk.document_id,
                    chunk.chunk_index,
                    chunk.content,
                    chunk.created_at.isoformat(),
                ),
            )

        return chunk

    def get_knowledge_chunks(
        self,
        document_id: str,
    ) -> list[KnowledgeChunk]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    document_id,
                    chunk_index,
                    content,
                    created_at
                FROM knowledge_chunks
                WHERE document_id = ?
                ORDER BY chunk_index ASC
                """,
                (document_id,),
            ).fetchall()

        return [
            KnowledgeChunk(
                id=row["id"],
                document_id=row["document_id"],
                chunk_index=row["chunk_index"],
                content=row["content"],
                created_at=datetime.fromisoformat(
                    row["created_at"]
                ),
            )
            for row in rows
        ]

    def delete_knowledge_chunks(
        self,
        document_id: str,
    ) -> int:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM knowledge_chunks
                WHERE document_id = ?
                """,
                (document_id,),
            )

        return cursor.rowcount

    @staticmethod
    def _row_to_knowledge_document(
        row,
    ) -> KnowledgeDocument:
        return KnowledgeDocument(
            id=row["id"],
            original_name=row["original_name"],
            stored_path=row["stored_path"],
            scope=KnowledgeScope(row["scope"]),
            conversation_id=row["conversation_id"],
            media_type=row["media_type"],
            size_bytes=row["size_bytes"],
            ingestion_status=IngestionStatus(
                row["ingestion_status"]
            ),
            ingestion_error=row["ingestion_error"],
            created_at=datetime.fromisoformat(
                row["created_at"]
            ),
            updated_at=datetime.fromisoformat(
                row["updated_at"]
            ),
        )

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