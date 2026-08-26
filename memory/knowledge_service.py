from datetime import datetime, timezone
from pathlib import Path

from memory.file_storage import KnowledgeFileStorage
from memory.models import (
    IngestionStatus,
    KnowledgeChunk,
    KnowledgeDocument,
    KnowledgeScope,
)
from memory.repository import MemoryRepository


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class KnowledgeService:
    def promote_conversation_document_to_global(
        self,
        document_id: str,
    ) -> KnowledgeDocument:
        document = self._require_document(
            document_id
        )

        if document.scope != KnowledgeScope.CONVERSATION:
            raise RuntimeError(
                "Only conversation-scoped knowledge "
                "can be promoted to global knowledge."
            )

        new_stored_path = (
            self.file_storage.promote_to_global(
                document=document
            )
        )

        old_path = Path(
            document.stored_path
        )

        document.scope = KnowledgeScope.GLOBAL
        document.conversation_id = None
        document.stored_path = new_stored_path
        document.updated_at = utc_now()

        updated_document = (
            self.repository.update_knowledge_document(
                document
            )
        )

        if old_path.exists():
            old_path.unlink()

        old_parent = old_path.parent

        if old_parent.exists():
            try:
                old_parent.rmdir()
            except OSError:
                pass

        return updated_document

    def __init__(
        self,
        repository: MemoryRepository,
        file_storage: KnowledgeFileStorage | None = None,
    ) -> None:
        self.repository = repository
        self.file_storage = (
            file_storage
            if file_storage is not None
            else KnowledgeFileStorage()
        )

    def create_conversation_document(
        self,
        *,
        conversation_id: str,
        source_path: str,
        original_name: str | None = None,
        media_type: str | None = None,
    ) -> KnowledgeDocument:
        conversation = self.repository.get_conversation(
            conversation_id
        )

        if conversation is None:
            raise ValueError(
                f"Conversation not found: {conversation_id}"
            )

        source = Path(source_path)

        if not source.exists():
            raise FileNotFoundError(
                f"Source file not found: {source}"
            )

        resolved_name = (
            original_name
            if original_name is not None
            else source.name
        )

        document = KnowledgeDocument(
            original_name=resolved_name,
            stored_path="",
            scope=KnowledgeScope.CONVERSATION,
            conversation_id=conversation_id,
            media_type=media_type,
            size_bytes=source.stat().st_size,
            ingestion_status=IngestionStatus.PENDING,
        )

        self.repository.create_knowledge_document(
            document
        )

        try:
            stored_path = (
                self.file_storage.store_conversation_file(
                    source_path=str(source),
                    conversation_id=conversation_id,
                    document_id=document.id,
                    original_name=resolved_name,
                )
            )

            document.stored_path = stored_path
            document.updated_at = utc_now()

            return self.repository.update_knowledge_document(
                document
            )

        except Exception:
            self.repository.delete_knowledge_document(
                document.id
            )
            raise

    def create_global_document(
        self,
        *,
        source_path: str,
        original_name: str | None = None,
        media_type: str | None = None,
    ) -> KnowledgeDocument:
        source = Path(source_path)

        if not source.exists():
            raise FileNotFoundError(
                f"Source file not found: {source}"
            )

        resolved_name = (
            original_name
            if original_name is not None
            else source.name
        )

        document = KnowledgeDocument(
            original_name=resolved_name,
            stored_path="",
            scope=KnowledgeScope.GLOBAL,
            conversation_id=None,
            media_type=media_type,
            size_bytes=source.stat().st_size,
            ingestion_status=IngestionStatus.PENDING,
        )

        self.repository.create_knowledge_document(
            document
        )

        try:
            stored_path = (
                self.file_storage.store_global_file(
                    source_path=str(source),
                    document_id=document.id,
                    original_name=resolved_name,
                )
            )

            document.stored_path = stored_path
            document.updated_at = utc_now()

            return self.repository.update_knowledge_document(
                document
            )

        except Exception:
            self.repository.delete_knowledge_document(
                document.id
            )
            raise

    def get_document(
        self,
        document_id: str,
    ) -> KnowledgeDocument | None:
        return self.repository.get_knowledge_document(
            document_id
        )

    def list_global_documents(
        self,
    ) -> list[KnowledgeDocument]:
        return self.repository.list_knowledge_documents(
            scope=KnowledgeScope.GLOBAL
        )

    def list_conversation_documents(
        self,
        conversation_id: str,
    ) -> list[KnowledgeDocument]:
        conversation = self.repository.get_conversation(
            conversation_id
        )

        if conversation is None:
            raise ValueError(
                f"Conversation not found: {conversation_id}"
            )

        return self.repository.list_knowledge_documents(
            scope=KnowledgeScope.CONVERSATION,
            conversation_id=conversation_id,
        )

    def mark_processing(
        self,
        document_id: str,
    ) -> KnowledgeDocument:
        document = self._require_document(
            document_id
        )

        document.ingestion_status = (
            IngestionStatus.PROCESSING
        )
        document.ingestion_error = None
        document.updated_at = utc_now()

        return self.repository.update_knowledge_document(
            document
        )

    def mark_ready(
        self,
        document_id: str,
    ) -> KnowledgeDocument:
        document = self._require_document(
            document_id
        )

        document.ingestion_status = (
            IngestionStatus.READY
        )
        document.ingestion_error = None
        document.updated_at = utc_now()

        return self.repository.update_knowledge_document(
            document
        )

    def mark_failed(
        self,
        document_id: str,
        error: str,
    ) -> KnowledgeDocument:
        document = self._require_document(
            document_id
        )

        document.ingestion_status = (
            IngestionStatus.FAILED
        )
        document.ingestion_error = error
        document.updated_at = utc_now()

        return self.repository.update_knowledge_document(
            document
        )

    def add_chunk(
        self,
        *,
        document_id: str,
        chunk_index: int,
        content: str,
    ) -> KnowledgeChunk:
        document = self._require_document(
            document_id
        )

        if document.ingestion_status not in (
            IngestionStatus.PENDING,
            IngestionStatus.PROCESSING,
        ):
            raise RuntimeError(
                "Knowledge chunks can only be added "
                "while a document is pending or processing."
            )

        chunk = KnowledgeChunk(
            document_id=document_id,
            chunk_index=chunk_index,
            content=content,
        )

        return self.repository.add_knowledge_chunk(
            chunk
        )

    def get_chunks(
        self,
        document_id: str,
    ) -> list[KnowledgeChunk]:
        self._require_document(
            document_id
        )

        return self.repository.get_knowledge_chunks(
            document_id
        )

    def delete_document(
        self,
        document_id: str,
    ) -> bool:
        document = self.repository.get_knowledge_document(
            document_id
        )

        if document is None:
            return False

        self.file_storage.delete_document_file(
            document
        )

        return self.repository.delete_knowledge_document(
            document_id
        )

    def _require_document(
        self,
        document_id: str,
    ) -> KnowledgeDocument:
        document = self.repository.get_knowledge_document(
            document_id
        )

        if document is None:
            raise ValueError(
                f"Knowledge document not found: {document_id}"
            )

        return document