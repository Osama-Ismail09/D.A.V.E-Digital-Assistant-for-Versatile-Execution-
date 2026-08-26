from pathlib import Path
import sqlite3

from core.settings import settings


def get_database_path() -> Path:
    return Path(settings.database_path)


def get_connection() -> sqlite3.Connection:
    database_path = get_database_path()

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(database_path)

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON;"
    )

    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );


            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,

                conversation_id TEXT NOT NULL,

                role TEXT NOT NULL,
                content TEXT NOT NULL,

                created_at TEXT NOT NULL,

                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            );


            CREATE TABLE IF NOT EXISTS durable_memories (
                id TEXT PRIMARY KEY,

                key TEXT NOT NULL,
                value TEXT NOT NULL,

                category TEXT,

                source TEXT NOT NULL,
                source_conversation_id TEXT,

                status TEXT NOT NULL,

                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,

                FOREIGN KEY (source_conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE SET NULL
            );


            CREATE TABLE IF NOT EXISTS conversation_attachments (
                id TEXT PRIMARY KEY,

                conversation_id TEXT NOT NULL,

                name TEXT NOT NULL,
                stored_path TEXT NOT NULL,

                media_type TEXT,

                created_at TEXT NOT NULL,

                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            );


            CREATE TABLE IF NOT EXISTS knowledge_documents (
                id TEXT PRIMARY KEY,

                name TEXT NOT NULL,
                stored_path TEXT NOT NULL,

                scope TEXT NOT NULL,

                conversation_id TEXT,

                media_type TEXT,

                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,

                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            );


            CREATE TABLE IF NOT EXISTS knowledge_chunks (
                id TEXT PRIMARY KEY,

                document_id TEXT NOT NULL,

                chunk_index INTEGER NOT NULL,
                content TEXT NOT NULL,

                created_at TEXT NOT NULL,

                FOREIGN KEY (document_id)
                    REFERENCES knowledge_documents(id)
                    ON DELETE CASCADE
            );


            CREATE TABLE IF NOT EXISTS memory_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),

                personal_memory_enabled INTEGER NOT NULL
                    CHECK (personal_memory_enabled IN (0, 1))
            );


            INSERT OR IGNORE INTO memory_settings (
                id,
                personal_memory_enabled
            )
            VALUES (
                1,
                1
            );


            CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
                ON messages(conversation_id);


            CREATE INDEX IF NOT EXISTS idx_durable_memories_key
                ON durable_memories(key);


            CREATE INDEX IF NOT EXISTS idx_durable_memories_status
                ON durable_memories(status);


            CREATE INDEX IF NOT EXISTS idx_attachments_conversation_id
                ON conversation_attachments(conversation_id);


            CREATE INDEX IF NOT EXISTS idx_knowledge_documents_scope
                ON knowledge_documents(scope);


            CREATE INDEX IF NOT EXISTS idx_knowledge_documents_conversation_id
                ON knowledge_documents(conversation_id);


            CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_document_id
                ON knowledge_chunks(document_id);
            """
        )