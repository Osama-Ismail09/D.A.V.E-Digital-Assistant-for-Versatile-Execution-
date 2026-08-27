import re
from dataclasses import dataclass

from memory.models import (
    IngestionStatus,
    KnowledgeChunk,
    KnowledgeDocument,
    KnowledgeScope,
)
from memory.repository import MemoryRepository


_WORD_PATTERN = re.compile(r"[a-zA-Z0-9']+")

_STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "do",
    "does",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "me",
    "my",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "was",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "with",
    "you",
    "your",
}


def tokenize(text: str) -> set[str]:
    words = {
        word.lower()
        for word in _WORD_PATTERN.findall(text)
    }

    return words - _STOP_WORDS


@dataclass(frozen=True)
class KnowledgeSearchResult:
    document: KnowledgeDocument
    chunk: KnowledgeChunk
    score: int


class KnowledgeRetriever:
    def __init__(
        self,
        repository: MemoryRepository,
        *,
        max_results: int = 5,
        minimum_score: int = 2,
    ) -> None:
        self.repository = repository
        self.max_results = max_results
        self.minimum_score = minimum_score

    def retrieve(
        self,
        query: str,
        *,
        conversation_id: str | None = None,
    ) -> list[KnowledgeSearchResult]:
        query_tokens = tokenize(query)

        if not query_tokens:
            return []

        documents = self._eligible_documents(
            conversation_id=conversation_id
        )

        results: list[KnowledgeSearchResult] = []

        for document in documents:
            if document.ingestion_status != IngestionStatus.READY:
                continue

            filename_tokens = tokenize(
                document.original_name
            )

            chunks = self.repository.get_knowledge_chunks(
                document.id
            )

            for chunk in chunks:
                chunk_tokens = tokenize(
                    chunk.content
                )

                chunk_overlap = len(
                    query_tokens & chunk_tokens
                )

                filename_overlap = len(
                    query_tokens & filename_tokens
                )

                score = (
                    chunk_overlap * 2
                    + filename_overlap
                )

                if score < self.minimum_score:
                    continue

                results.append(
                    KnowledgeSearchResult(
                        document=document,
                        chunk=chunk,
                        score=score,
                    )
                )

        results.sort(
            key=lambda result: (
                result.score,
                result.document.updated_at,
                -result.chunk.chunk_index,
            ),
            reverse=True,
        )

        return self._deduplicate(
            results
        )[: self.max_results]

    def _eligible_documents(
        self,
        *,
        conversation_id: str | None,
    ) -> list[KnowledgeDocument]:
        documents: list[KnowledgeDocument] = []

        documents.extend(
            self.repository.list_knowledge_documents(
                scope=KnowledgeScope.GLOBAL
            )
        )

        if conversation_id is not None:
            documents.extend(
                self.repository.list_knowledge_documents(
                    scope=KnowledgeScope.CONVERSATION,
                    conversation_id=conversation_id,
                )
            )

        return documents

    @staticmethod
    def _deduplicate(
        results: list[KnowledgeSearchResult],
    ) -> list[KnowledgeSearchResult]:
        seen: set[tuple[str, str]] = set()
        deduplicated: list[KnowledgeSearchResult] = []

        for result in results:
            key = (
                result.document.id,
                result.chunk.content,
            )

            if key in seen:
                continue

            seen.add(key)
            deduplicated.append(
                result
            )

        return deduplicated