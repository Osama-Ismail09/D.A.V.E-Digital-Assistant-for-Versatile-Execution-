from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, Field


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

    name: str
    stored_path: str

    media_type: str | None = None

    created_at: datetime = Field(default_factory=utc_now)


class KnowledgeDocument(BaseModel):
    id: str = Field(default_factory=new_id)

    name: str
    stored_path: str

    scope: KnowledgeScope

    conversation_id: str | None = None

    media_type: str | None = None

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class KnowledgeChunk(BaseModel):
    id: str = Field(default_factory=new_id)

    document_id: str

    chunk_index: int
    content: str

    created_at: datetime = Field(default_factory=utc_now)


class MemorySettings(BaseModel):
    personal_memory_enabled: bool = True