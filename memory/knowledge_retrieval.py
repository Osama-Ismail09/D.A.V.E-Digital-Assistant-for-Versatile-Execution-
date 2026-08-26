import re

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


class KnowledgeRetriever:
    def __init__(
        self,
        repository: MemoryRepository,
        *,
        max_results: int = 5,
        minimum_score: int = 1,
    ) -> None:
        self.repository = repository
        self.max_results = max_results
        self.minimum_score = minimum_score

    def retrieve(
        self,
        query: str,
        *,
        conversation_id: str | None = None,
    ) -> list[tuple[KnowledgeDocument, KnowledgeChunk]]:
        query_tokens = tokenize(query)

        if not query_tokens:
            return []

        documents: list[KnowledgeDocument] = []

        global_documents = (
            self.repository.list_knowledge_documents(
                scope=KnowledgeScope.GLOBAL
            )
        )

        documents.extend(global_documents)

        if conversation_id is not None:
            conversation_documents = (
                self.repository.list_knowledge_documents(
                    scope=KnowledgeScope.CONVERSATION,
                    conversation_id=conversation_id,
                )
            )

            documents.extend(
                conversation_documents
            )

        scored_results: list[
            tuple[
                int,
                KnowledgeDocument,
                KnowledgeChunk,
            ]
        ] = []

        for document in documents:
            if (
                document.ingestion_status
                != IngestionStatus.READY
            ):
                continue

            chunks = (
                self.repository.get_knowledge_chunks(
                    document.id
                )
            )

            for chunk in chunks:
                chunk_tokens = tokenize(
                    chunk.content
                )

                score = len(
                    query_tokens & chunk_tokens
                )

                if score >= self.minimum_score:
                    scored_results.append(
                        (
                            score,
                            document,
                            chunk,
                        )
                    )

        scored_results.sort(
            key=lambda item: (
                item[0],
                item[2].chunk_index,
            ),
            reverse=True,
        )

        return [
            (document, chunk)
            for _, document, chunk
            in scored_results[
                : self.max_results
            ]
        ]