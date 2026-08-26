import hashlib
from datetime import datetime, timezone

from memory.models import (
    DurableMemory,
    MemorySettings,
    MemorySource,
    MemoryStatus,
)
from memory.repository import MemoryRepository


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def memory_key_for_statement(
    statement: str,
) -> str:
    normalized = " ".join(
        statement.lower().split()
    )

    digest = hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()[:16]

    return f"explicit:{digest}"


class MemoryService:
    def __init__(
        self,
        repository: MemoryRepository,
    ) -> None:
        self.repository = repository

    def is_personal_memory_enabled(self) -> bool:
        settings = self.repository.get_memory_settings()

        return settings.personal_memory_enabled

    def set_personal_memory_enabled(
        self,
        enabled: bool,
    ) -> MemorySettings:
        settings = MemorySettings(
            personal_memory_enabled=enabled
        )

        return self.repository.update_memory_settings(
            settings
        )

    def create_durable_memory(
        self,
        *,
        key: str,
        value: str,
        category: str | None = None,
        source_conversation_id: str | None = None,
    ) -> DurableMemory:
        if not self.is_personal_memory_enabled():
            raise RuntimeError(
                "Personal memory is currently disabled."
            )

        memory = DurableMemory(
            key=key,
            value=value,
            category=category,
            source=MemorySource.EXPLICIT_USER,
            source_conversation_id=source_conversation_id,
            status=MemoryStatus.ACTIVE,
        )

        return self.repository.save_durable_memory(
            memory
        )

    def remember_explicit_statement(
        self,
        statement: str,
        *,
        source_conversation_id: str | None = None,
    ) -> DurableMemory:
        if not self.is_personal_memory_enabled():
            raise RuntimeError(
                "Personal memory is currently disabled."
            )

        key = memory_key_for_statement(statement)

        existing_memories = (
            self.repository.list_durable_memories()
        )

        for existing in existing_memories:
            if (
                existing.key == key
                and existing.status == MemoryStatus.ACTIVE
            ):
                existing.value = statement
                existing.updated_at = utc_now()

                return self.repository.update_durable_memory(
                    existing
                )

        memory = DurableMemory(
            key=key,
            value=statement,
            category="explicit",
            source=MemorySource.EXPLICIT_USER,
            source_conversation_id=source_conversation_id,
            status=MemoryStatus.ACTIVE,
        )

        return self.repository.save_durable_memory(
            memory
        )

    def get_durable_memory(
        self,
        memory_id: str,
    ) -> DurableMemory | None:
        return self.repository.get_durable_memory(
            memory_id
        )

    def list_durable_memories(
        self,
        *,
        active_only: bool = True,
    ) -> list[DurableMemory]:
        memories = (
            self.repository.list_durable_memories()
        )

        if not active_only:
            return memories

        return [
            memory
            for memory in memories
            if memory.status == MemoryStatus.ACTIVE
        ]

    def update_durable_memory(
        self,
        memory_id: str,
        *,
        key: str | None = None,
        value: str | None = None,
        category: str | None = None,
    ) -> DurableMemory:
        memory = self.repository.get_durable_memory(
            memory_id
        )

        if memory is None:
            raise ValueError(
                f"Durable memory not found: {memory_id}"
            )

        if key is not None:
            memory.key = key

        if value is not None:
            memory.value = value

        if category is not None:
            memory.category = category

        memory.updated_at = utc_now()

        return self.repository.update_durable_memory(
            memory
        )

    def supersede_durable_memory(
        self,
        memory_id: str,
    ) -> DurableMemory:
        memory = self.repository.get_durable_memory(
            memory_id
        )

        if memory is None:
            raise ValueError(
                f"Durable memory not found: {memory_id}"
            )

        memory.status = MemoryStatus.SUPERSEDED
        memory.updated_at = utc_now()

        return self.repository.update_durable_memory(
            memory
        )

    def delete_durable_memory(
        self,
        memory_id: str,
    ) -> bool:
        return self.repository.delete_durable_memory(
            memory_id
        )