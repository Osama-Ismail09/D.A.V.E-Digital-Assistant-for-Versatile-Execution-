from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def new_id() -> str:
    return str(uuid4())


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class MemoryStatus(str, Enum):
    ACTIVE = "active"
    DISABLED = "disabled"
    SUPERSEDED = "superseded"


class MemorySource(str, Enum):
    EXPLICIT_USER = "explicit_user"
    CONFIRMED_USER = "confirmed_user"
    SYSTEM = "system"


class KnowledgeScope(str, Enum):
    CONVERSATION = "conversation"
    GLOBAL = "global"


class IngestionStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class Conversation(BaseModel):
    id: str = Field(default_factory=new_id)

    title: str | None = None

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class Message(BaseModel):
    id: str = Field(default_factory=new_id)

    conversation_id: str

    role: MessageRole
    content: str

    created_at: datetime = Field(default_factory=utc_now)


class DurableMemory(BaseModel):
    id: str = Field(default_factory=new_id)

    key: str
    value: str

    category: str | None = None

    source: MemorySource = MemorySource.EXPLICIT_USER
    source_conversation_id: str | None = None

    status: MemoryStatus = MemoryStatus.ACTIVE

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ConversationAttachment(BaseModel):
    id: str = Field(default_factory=new_id)

    conversation_id: str

    original_name: str
    stored_path: str

    media_type: str | None = None
    size_bytes: int | None = None

    created_at: datetime = Field(default_factory=utc_now)


class KnowledgeDocument(BaseModel):
    id: str = Field(default_factory=new_id)

    original_name: str
    stored_path: str

    scope: KnowledgeScope
    conversation_id: str | None = None

    media_type: str | None = None
    size_bytes: int | None = None

    ingestion_status: IngestionStatus = IngestionStatus.PENDING
    ingestion_error: str | None = None

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    @model_validator(mode="after")
    def validate_scope(self):
        if (
            self.scope == KnowledgeScope.CONVERSATION
            and self.conversation_id is None
        ):
            raise ValueError(
                "Conversation-scoped knowledge requires "
                "a conversation_id."
            )

        if (
            self.scope == KnowledgeScope.GLOBAL
            and self.conversation_id is not None
        ):
            raise ValueError(
                "Global knowledge must not have "
                "a conversation_id."
            )

        return self


class KnowledgeChunk(BaseModel):
    id: str = Field(default_factory=new_id)

    document_id: str

    chunk_index: int
    content: str

    created_at: datetime = Field(default_factory=utc_now)


class MemorySettings(BaseModel):
    personal_memory_enabled: bool = True