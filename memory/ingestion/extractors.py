from abc import ABC, abstractmethod
from pathlib import Path
from docx import Document

import fitz


class UnsupportedDocumentTypeError(ValueError):
    pass


class DocumentExtractor(ABC):
    @abstractmethod
    def supports(
        self,
        path: Path,
    ) -> bool:
        pass

    @abstractmethod
    def extract(
        self,
        path: Path,
    ) -> str:
        pass


class PlainTextExtractor(DocumentExtractor):
    SUPPORTED_SUFFIXES = {
        ".txt",
        ".md",
        ".markdown",
    }

    def supports(
        self,
        path: Path,
    ) -> bool:
        return path.suffix.lower() in self.SUPPORTED_SUFFIXES

    def extract(
        self,
        path: Path,
    ) -> str:
        return path.read_text(
            encoding="utf-8",
        )


class PDFExtractor(DocumentExtractor):
    def supports(
        self,
        path: Path,
    ) -> bool:
        return path.suffix.lower() == ".pdf"

    def extract(
        self,
        path: Path,
    ) -> str:
        text_parts: list[str] = []

        with fitz.open(path) as document:
            for page in document:
                page_text = page.get_text("text")

                if page_text:
                    text_parts.append(
                        page_text
                    )

        return "\n\n".join(
            text_parts
        )


class DOCXExtractor(DocumentExtractor):
    def supports(
        self,
        path: Path,
    ) -> bool:
        return path.suffix.lower() == ".docx"

    def extract(
        self,
        path: Path,
    ) -> str:
        document = Document(path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n\n".join(paragraphs)


class ExtractorRegistry:
    def __init__(
        self,
        extractors: list[DocumentExtractor] | None = None,
    ) -> None:
        self.extractors = (
            extractors
            if extractors is not None
            else [
                PlainTextExtractor(),
                PDFExtractor(),
                DOCXExtractor(),
            ]
        )

    def get_extractor(
        self,
        path: Path,
    ) -> DocumentExtractor:
        for extractor in self.extractors:
            if extractor.supports(path):
                return extractor

        raise UnsupportedDocumentTypeError(
            f"Unsupported document type: {path.suffix or '<no extension>'}"
        )

    def extract(
        self,
        path: Path,
    ) -> str:
        if not path.exists():
            raise FileNotFoundError(
                f"Document file not found: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Document path is not a file: {path}"
            )

        extractor = self.get_extractor(path)

        return extractor.extract(path)