
from __future__ import annotations

from functools import lru_cache
import chromadb
from langchain_chroma import Chroma

from config import settings
from core.embeddings import embeddings


@lru_cache(maxsize=1)
def vectorstore() -> Chroma:
    """
    Application-scoped Chroma vector store.
    
    Single collection for all documents.
    Documents are isolated using collection_id metadata filtering.
    """
    client = chromadb.PersistentClient(
        path=settings.CHROMA_DIR
    )

    return Chroma(
        client=client,
        collection_name=settings.CHROMA_COLLECTION,
        embedding_function=embeddings(),
    )

