from pathlib import Path
import sqlite3

from core.settings import settings


SCHEMA_VERSION = 2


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


def _get_column_names(
    connection: sqlite3.Connection,
    table_name: str,
) -> set[str]:
    rows = connection.execute(
        f"PRAGMA table_info({table_name});"
    ).fetchall()

    return {
        row["name"]
        for row in rows
    }


def _migrate_conversation_attachments(
    connection: sqlite3.Connection,
) -> None:
    columns = _get_column_names(
        connection,
        "conversation_attachments",
    )

    if "original_name" not in columns:
        connection.execute(
            """
            ALTER TABLE conversation_attachments
            ADD COLUMN original_name TEXT
            """
        )

        if "name" in columns:
            connection.execute(
                """
                UPDATE conversation_attachments
                SET original_name = name
                WHERE original_name IS NULL
                """
            )

    columns = _get_column_names(
        connection,
        "conversation_attachments",
    )

    if "size_bytes" not in columns:
        connection.execute(
            """
            ALTER TABLE conversation_attachments
            ADD COLUMN size_bytes INTEGER
            """
        )


def _migrate_knowledge_documents(
    connection: sqlite3.Connection,
) -> None:
    columns = _get_column_names(
        connection,
        "knowledge_documents",
    )

    if "original_name" not in columns:
        connection.execute(
            """
            ALTER TABLE knowledge_documents
            ADD COLUMN original_name TEXT
            """
        )

        if "name" in columns:
            connection.execute(
                """
                UPDATE knowledge_documents
                SET original_name = name
                WHERE original_name IS NULL
                """
            )

    columns = _get_column_names(
        connection,
        "knowledge_documents",
    )

    if "size_bytes" not in columns:
        connection.execute(
            """
            ALTER TABLE knowledge_documents
            ADD COLUMN size_bytes INTEGER
            """
        )

    columns = _get_column_names(
        connection,
        "knowledge_documents",
    )

    if "ingestion_status" not in columns:
        connection.execute(
            """
            ALTER TABLE knowledge_documents
            ADD COLUMN ingestion_status TEXT
            NOT NULL DEFAULT 'pending'
            """
        )

    columns = _get_column_names(
        connection,
        "knowledge_documents",
    )

    if "ingestion_error" not in columns:
        connection.execute(
            """
            ALTER TABLE knowledge_documents
            ADD COLUMN ingestion_error TEXT
            """
        )


def _set_schema_version(
    connection: sqlite3.Connection,
) -> None:
    connection.execute(
        """
        INSERT INTO schema_metadata (
            id,
            schema_version
        )
        VALUES (1, ?)
        ON CONFLICT(id)
        DO UPDATE SET
            schema_version = excluded.schema_version
        """,
        (SCHEMA_VERSION,),
    )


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

                original_name TEXT NOT NULL,
                stored_path TEXT NOT NULL,

                media_type TEXT,
                size_bytes INTEGER,

                created_at TEXT NOT NULL,

                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            );


            CREATE TABLE IF NOT EXISTS knowledge_documents (
                id TEXT PRIMARY KEY,

                original_name TEXT NOT NULL,
                stored_path TEXT NOT NULL,

                scope TEXT NOT NULL,

                conversation_id TEXT,

                media_type TEXT,
                size_bytes INTEGER,

                ingestion_status TEXT NOT NULL
                    DEFAULT 'pending',

                ingestion_error TEXT,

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
                id INTEGER PRIMARY KEY
                    CHECK (id = 1),

                personal_memory_enabled INTEGER NOT NULL
                    CHECK (
                        personal_memory_enabled
                        IN (0, 1)
                    )
            );


            CREATE TABLE IF NOT EXISTS schema_metadata (
                id INTEGER PRIMARY KEY
                    CHECK (id = 1),

                schema_version INTEGER NOT NULL
            );


            INSERT OR IGNORE INTO memory_settings (
                id,
                personal_memory_enabled
            )
            VALUES (
                1,
                1
            );


            CREATE INDEX IF NOT EXISTS
                idx_messages_conversation_id
                ON messages(conversation_id);


            CREATE INDEX IF NOT EXISTS
                idx_durable_memories_key
                ON durable_memories(key);


            CREATE INDEX IF NOT EXISTS
                idx_durable_memories_status
                ON durable_memories(status);


            CREATE INDEX IF NOT EXISTS
                idx_attachments_conversation_id
                ON conversation_attachments(
                    conversation_id
                );


            CREATE INDEX IF NOT EXISTS
                idx_knowledge_documents_scope
                ON knowledge_documents(scope);


            CREATE INDEX IF NOT EXISTS
                idx_knowledge_documents_conversation_id
                ON knowledge_documents(
                    conversation_id
                );


            CREATE INDEX IF NOT EXISTS
                idx_knowledge_chunks_document_id
                ON knowledge_chunks(document_id);
            """
        )

        # Upgrade databases created before the
        # Phase 3 knowledge schema existed.
        _migrate_conversation_attachments(
            connection
        )

        _migrate_knowledge_documents(
            connection
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS
                idx_knowledge_documents_ingestion_status
                ON knowledge_documents(
                    ingestion_status
                )
            """
        )

        _set_schema_version(
            connection
        )