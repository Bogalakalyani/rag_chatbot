from __future__ import annotations
import logging
from pathlib import Path
from typing import Sequence

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_text_splitters import TokenTextSplitter

from config import settings

logger = logging.getLogger(__name__)


class SplitterError(Exception):
    """Raised when text splitting fails or input is invalid."""


def split(
    docs: Sequence[Document],
    *,
    method: str = "recursive",
    chunk_size: int | None = None,
    chunk_overlap: int | None = None
) -> list[Document]:
    """
    Split loaded documents into chunks suitable for embeddings.

    :param docs: List of Document objects
    :param method: "recursive" (default) or "token"
    :param chunk_size: Max tokens/characters per chunk
    :param chunk_overlap: Overlap between chunks
    :returns: List of split Document objects

    Notes:
    - Recursive splitting tries to preserve paragraphs/sentences first.
      (Recommended for most RAG use cases.) :contentReference[oaicite:6]{index=6}
    - Token splitting uses token counts directly and can match
      specific models more closely. :contentReference[oaicite:7]{index=7}
    """

    if not docs:
        raise SplitterError("No documents provided to split.")

    chunk_size = chunk_size or settings.CHUNK_SIZE
    chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP

    try:
        if method == "recursive":
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )
            logger.info(
                "Using RecursiveCharacterTextSplitter (chunk_size=%d, overlap=%d)",
                chunk_size,
                chunk_overlap
            )
            return splitter.split_documents(docs)

        if method == "token":
            splitter = TokenTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                encoding_name=settings.TOKENIZER_NAME,
            )
            logger.info(
                "Using TokenTextSplitter (chunk_size=%d, overlap=%d, encoding=%s)",
                chunk_size,
                chunk_overlap,
                settings.TOKENIZER_NAME,
            )
            return splitter.split_documents(docs)

        raise SplitterError(f"Unsupported split method: {method}")

    except Exception as exc:
        logger.exception(
            "Text splitting failed for %d docs", len(docs)
        )
        raise

