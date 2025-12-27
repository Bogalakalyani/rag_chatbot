
from __future__ import annotations

import logging
from pathlib import Path
from typing import Sequence
import asyncio
from functools import partial

from langchain_core.documents import Document

from ingestion.loaders import load, UnsupportedDocumentType
from ingestion.splitter import split
from core.vector_store import vectorstore

logger = logging.getLogger(__name__)


class IngestionError(Exception):
    """General ingestion exception"""


async def ingest_document(path: str | Path, collection: str | None = None) -> dict[str, int]:
    """
    Ingest a single document into the vectorstore (async).

    1. Load the file
    2. Split into chunks
    3. Add chunks to the vector database with collection metadata

    Args:
        path: Path to the document file
        collection: Optional collection identifier to tag documents

    Returns:
        A summary dict with counts:
            {"loaded": X, "chunks": Y, "stored": Z}

    Raises:
        FileNotFoundError
        UnsupportedDocumentType
        IngestionError
    """
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f"File not found: {p}")

    try:
        loop = asyncio.get_event_loop()
        documents: Sequence[Document] = await loop.run_in_executor(
            None, partial(load, p)
        )
        loaded_count = len(documents)
        logger.info(f"Loaded {loaded_count} documents from {p.name}")

        chunks: Sequence[Document] = await loop.run_in_executor(
            None, partial(split, documents)
        )
        chunks_count = len(chunks)
        logger.info(f"Split into {chunks_count} chunks")

        if collection:
            for chunk in chunks:
                if chunk.metadata is None:
                    chunk.metadata = {}
                chunk.metadata["collection_id"] = collection

        vs = vectorstore()
        await loop.run_in_executor(
            None, partial(vs.add_documents, chunks)
        )

        stored_count = len(chunks)

        logger.info(
            "Ingested %d docs -> %d chunks into vectorstore (collection: %s)",
            loaded_count,
            stored_count,
            collection or "default",
        )

        return {
            "loaded": loaded_count,
            "chunks": chunks_count,
            "stored": stored_count,
        }

    except UnsupportedDocumentType as e:
        logger.error("Unsupported document type: %s", e)
        raise

    except Exception as exc:
        logger.exception("Failed ingestion for %s", p)
        raise IngestionError(f"Could not ingest {p.name}: {exc}") from exc
