
from __future__ import annotations
from typing import Sequence

from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda

def format_doc_chunks(
    docs: Sequence[Document],
    include_metadata: bool = True
) -> str:
    """
    Format a list of retrieved documents into a single grounded text block.

    - Includes chunk content
    - Optionally includes metadata like source id, page or filename
    """

    formatted_chunks: list[str] = []

    for idx, doc in enumerate(docs):
        text = doc.page_content.strip()
        if include_metadata and doc.metadata:
            meta_parts = []
            for k, v in doc.metadata.items():
                meta_parts.append(f"{k}: {v}")
            meta_str = "; ".join(meta_parts)
            header = f"[Chunk {idx+1} — {meta_str}]"
        else:
            header = f"[Chunk {idx+1}]"

        formatted_chunks.append(f"{header}\n{text}")

    return "\n\n".join(formatted_chunks)



format_docs_runnable = RunnableLambda(format_doc_chunks)

