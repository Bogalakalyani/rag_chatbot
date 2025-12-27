
from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate


RAG_SYSTEM_INSTRUCTIONS = """\
You are a document-grounded assistant.

Rules:
- Use ONLY the provided context to answer.
- If the context is missing or not sufficient to answer confidently, say:
  "I don't know based on the provided documents."
- Do not guess. Do not use outside knowledge.
- If the user’s question is ambiguous, ask ONE clarifying question.
- When you answer, include a short "Sources" section listing the source identifiers
  found in the context (e.g., filename, URL, or document id). Do not invent sources.
"""


RAG_PROMPT: ChatPromptTemplate = ChatPromptTemplate.from_messages(
    [
        ("system", RAG_SYSTEM_INSTRUCTIONS),
        (
            "human",
            "Context:\n{context}\n\n"
            "Question:\n{question}\n\n"
            "Answer in plain language.\n"
            "Then add:\n"
            "Sources: <comma-separated source ids from the context>",
        ),
    ]
)
