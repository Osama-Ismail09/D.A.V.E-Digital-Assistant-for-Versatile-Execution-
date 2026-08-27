from pathlib import Path

from memory.ingestion.chunking import TextChunker
from memory.ingestion.extractors import ExtractorRegistry
from memory.ingestion.normalization import normalize_text
from memory.knowledge_service import KnowledgeService
from memory.models import KnowledgeDocument


class DocumentIngestionService:
    def __init__(
        self,
        knowledge_service: KnowledgeService,
        *,
        extractor_registry: ExtractorRegistry | None = None,
        chunker: TextChunker | None = None,
    ) -> None:
        self.knowledge_service = knowledge_service

        self.extractor_registry = (
            extractor_registry
            if extractor_registry is not None
            else ExtractorRegistry()
        )

        self.chunker = (
            chunker
            if chunker is not None
            else TextChunker()
        )

    def create_and_ingest_conversation_document(
        self,
        *,
        conversation_id: str,
        source_path: str,
        original_name: str | None = None,
        media_type: str | None = None,
    ) -> KnowledgeDocument:
        document = self.knowledge_service.create_conversation_document(
            conversation_id=conversation_id,
            source_path=source_path,
            original_name=original_name,
            media_type=media_type,
        )

        self.ingest(document.id)

        refreshed_document = self.knowledge_service.get_document(
            document.id
        )

        if refreshed_document is None:
            raise RuntimeError(
                "Knowledge document disappeared after ingestion."
            )

        return refreshed_document

    def create_and_ingest_global_document(
        self,
        *,
        source_path: str,
        original_name: str | None = None,
        media_type: str | None = None,
    ) -> KnowledgeDocument:
        document = self.knowledge_service.create_global_document(
            source_path=source_path,
            original_name=original_name,
            media_type=media_type,
        )

        self.ingest(document.id)

        refreshed_document = self.knowledge_service.get_document(
            document.id
        )

        if refreshed_document is None:
            raise RuntimeError(
                "Knowledge document disappeared after ingestion."
            )

        return refreshed_document

    def ingest(
        self,
        document_id: str,
    ) -> None:
        document = self.knowledge_service.get_document(
            document_id
        )

        if document is None:
            raise ValueError(
                f"Knowledge document not found: {document_id}"
            )

        path = Path(
            document.stored_path
        )

        try:
            self.knowledge_service.mark_processing(
                document_id
            )

            extracted_text = self.extractor_registry.extract(
                path
            )

            normalized_text = normalize_text(
                extracted_text
            )

            if not normalized_text:
                raise ValueError(
                    "Document contains no usable text."
                )

            chunks = self.chunker.chunk(
                normalized_text
            )

            if not chunks:
                raise ValueError(
                    "Document produced no knowledge chunks."
                )

            self.knowledge_service.repository.delete_knowledge_chunks(
                document_id
            )

            for chunk in chunks:
                self.knowledge_service.add_chunk(
                    document_id=document_id,
                    chunk_index=chunk.index,
                    content=chunk.content,
                )

            self.knowledge_service.mark_ready(
                document_id
            )

        except Exception as exc:
            self.knowledge_service.mark_failed(
                document_id,
                str(exc),
            )

            raise