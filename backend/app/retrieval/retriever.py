
from __future__ import annotations

from typing import Optional

from core.vector_store import vectorstore
from config import settings

def retriever(
    *,
    collection_id: Optional[str] = None,
    k: Optional[int] = None,
    metadata_filter: Optional[dict[str, str]] = None,
):
    """
    Chroma retriever with collection_id filtering.

    All documents are stored in a single Chroma collection.
    Documents are isolated using metadata filtering on collection_id.

    Args:
        collection_id: Filter results to only this collection_id.
                      If None, searches all documents.
        k: Number of chunks to retrieve.
        metadata_filter: Additional metadata filters.

    Returns:
        VectorStoreRetriever
    """
    k = k or settings.TOP_K

    search_kwargs: dict[str, object] = {"k": k}


    filter_dict = metadata_filter.copy() if metadata_filter else {}

    if collection_id:
        filter_dict["collection_id"] = collection_id

    if filter_dict:
        search_kwargs["filter"] = filter_dict

    return vectorstore().as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs,
    )
