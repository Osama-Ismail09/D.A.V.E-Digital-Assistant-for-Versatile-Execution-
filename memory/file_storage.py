from pathlib import Path
import shutil

from memory.models import KnowledgeDocument, KnowledgeScope


class KnowledgeFileStorage:
    def promote_to_global(
        self,
        *,
        document: KnowledgeDocument,
    ) -> str:
        source = Path(document.stored_path)

        if not source.exists():
            raise FileNotFoundError(
                f"Stored document file not found: {source}"
            )

        destination_dir = (
            self.knowledge_root
            / document.id
        )

        destination_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination = (
            destination_dir
            / document.original_name
        )

        shutil.copy2(
            source,
            destination,
        )

        return str(destination)
    
    def __init__(
        self,
        *,
        uploads_root: str = "data/uploads",
        knowledge_root: str = "data/knowledge",
    ) -> None:
        self.uploads_root = Path(uploads_root)
        self.knowledge_root = Path(knowledge_root)

    def store_conversation_file(
        self,
        *,
        source_path: str,
        conversation_id: str,
        document_id: str,
        original_name: str,
    ) -> str:
        source = Path(source_path)

        if not source.exists():
            raise FileNotFoundError(
                f"Source file not found: {source}"
            )

        destination_dir = (
            self.uploads_root
            / conversation_id
            / document_id
        )

        destination_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination = (
            destination_dir
            / original_name
        )

        shutil.copy2(
            source,
            destination,
        )

        return str(destination)

    def store_global_file(
        self,
        *,
        source_path: str,
        document_id: str,
        original_name: str,
    ) -> str:
        source = Path(source_path)

        if not source.exists():
            raise FileNotFoundError(
                f"Source file not found: {source}"
            )

        destination_dir = (
            self.knowledge_root
            / document_id
        )

        destination_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination = (
            destination_dir
            / original_name
        )

        shutil.copy2(
            source,
            destination,
        )

        return str(destination)

    def delete_document_file(
        self,
        document: KnowledgeDocument,
    ) -> None:
        path = Path(
            document.stored_path
        )

        if path.exists():
            path.unlink()

        parent = path.parent

        if parent.exists():
            try:
                parent.rmdir()
            except OSError:
                pass