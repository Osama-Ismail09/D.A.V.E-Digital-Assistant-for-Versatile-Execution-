import re

from memory.models import DurableMemory, MemoryStatus
from memory.service import MemoryService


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


class MemoryRetriever:
    def __init__(
        self,
        memory_service: MemoryService,
        *,
        max_results: int = 5,
        minimum_score: int = 1,
    ) -> None:
        self.memory_service = memory_service
        self.max_results = max_results
        self.minimum_score = minimum_score

    def retrieve(
        self,
        query: str,
    ) -> list[DurableMemory]:
        if not self.memory_service.is_personal_memory_enabled():
            return []

        query_tokens = tokenize(query)

        if not query_tokens:
            return []

        memories = self.memory_service.list_durable_memories(
            active_only=True
        )

        scored_memories: list[
            tuple[int, DurableMemory]
        ] = []

        for memory in memories:
            if memory.status != MemoryStatus.ACTIVE:
                continue

            searchable_text = " ".join(
                part
                for part in (
                    memory.category,
                    memory.value,
                )
                if part
            )

            memory_tokens = tokenize(
                searchable_text
            )

            score = len(
                query_tokens & memory_tokens
            )

            if score >= self.minimum_score:
                scored_memories.append(
                    (score, memory)
                )

        scored_memories.sort(
            key=lambda item: (
                item[0],
                item[1].updated_at,
            ),
            reverse=True,
        )

        return [
            memory
            for _, memory in scored_memories[
                : self.max_results
            ]
        ]