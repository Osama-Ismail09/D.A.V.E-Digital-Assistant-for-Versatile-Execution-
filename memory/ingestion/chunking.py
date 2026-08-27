from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    index: int
    content: str


class TextChunker:
    def __init__(
        self,
        *,
        chunk_size: int = 1200,
        overlap: int = 200,
    ) -> None:
        if chunk_size <= 0:
            raise ValueError(
                "chunk_size must be greater than 0."
            )

        if overlap < 0:
            raise ValueError(
                "overlap cannot be negative."
            )

        if overlap >= chunk_size:
            raise ValueError(
                "overlap must be smaller than chunk_size."
            )

        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(
        self,
        text: str,
    ) -> list[TextChunk]:
        cleaned = text.strip()

        if not cleaned:
            return []

        paragraphs = [
            paragraph.strip()
            for paragraph in cleaned.split("\n\n")
            if paragraph.strip()
        ]

        chunks: list[TextChunk] = []
        current = ""

        for paragraph in paragraphs:
            candidate = (
                paragraph
                if not current
                else f"{current}\n\n{paragraph}"
            )

            if len(candidate) <= self.chunk_size:
                current = candidate
                continue

            if current:
                chunks.append(
                    TextChunk(
                        index=len(chunks),
                        content=current,
                    )
                )

                overlap_text = (
                    current[-self.overlap :]
                    if self.overlap > 0
                    else ""
                )

                current = overlap_text.strip()

            while len(paragraph) > self.chunk_size:
                piece = paragraph[: self.chunk_size]

                chunks.append(
                    TextChunk(
                        index=len(chunks),
                        content=piece,
                    )
                )

                start = (
                    self.chunk_size - self.overlap
                )

                paragraph = paragraph[start:]

            if paragraph:
                current = (
                    paragraph
                    if not current
                    else f"{current}\n\n{paragraph}"
                )

        if current:
            chunks.append(
                TextChunk(
                    index=len(chunks),
                    content=current,
                )
            )

        return chunks