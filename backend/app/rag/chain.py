
from __future__ import annotations

from functools import lru_cache

from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import (
    Runnable,
    RunnableParallel,
    RunnablePassthrough,
)

from core.llm import llm
from rag.prompt import RAG_PROMPT
from rag.utils import format_docs_runnable
from retrieval.retriever import retriever

def rag_chain(collection_id: str | None = None) -> Runnable[str, str]:
    """
    Production RAG chain with optional collection filtering.

    Args:
        collection_id: Optional collection identifier to filter retrieval

    Input:
        question (str)

    Output:
        answer (str)

    Flow:
        question
          ├─> retriever -> format_docs -> context
          └─> passthrough -> question
        -> prompt
        -> LLM
        -> string output
    """

    context_runnable: Runnable[str, str] = (
        retriever(collection_id=collection_id)
        | format_docs_runnable
    )

    inputs: Runnable[str, dict] = RunnableParallel(
        context=context_runnable,
        question=RunnablePassthrough(),
    )

    chain: Runnable[str, str] = (
        inputs
        | RAG_PROMPT
        | llm()
        | StrOutputParser()
    )

    return chain
