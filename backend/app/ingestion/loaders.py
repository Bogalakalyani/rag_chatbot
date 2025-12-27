
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional
import logging

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.document_loaders.word_document import (
    Docx2txtLoader,
    UnstructuredWordDocumentLoader,
)

logger = logging.getLogger(__name__)


class UnsupportedDocumentType(ValueError):
    """Raised when we don't have a loader for the file extension."""


@dataclass(frozen=True)
class LoaderOptions:
    """
    Production-friendly knobs.

    docx_mode:
      - "docx2txt": lightweight, fewer system deps (good default)
      - "unstructured": richer extraction, may require extra system deps
    """
    text_encoding: str = "utf-8"
    text_autodetect_errors: str = "strict"  
    docx_mode: str = "docx2txt"            
    unstructured_mode: str = "single"      


def load(path: str | Path, *, options: Optional[LoaderOptions] = None) -> List[Document]:
    """
    Load a document into LangChain Documents with safe defaults.

    Supported:
      - .pdf  -> PyPDFLoader
      - .txt  -> TextLoader
      - .docx -> Docx2txtLoader (default) or UnstructuredWordDocumentLoader

    Raises:
      - FileNotFoundError
      - UnsupportedDocumentType
      - RuntimeError (wrapped loader errors)
    """
    options = options or LoaderOptions()

    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f"File not found: {p}")

    ext = p.suffix.lower()

    try:
        if ext == ".pdf":
            return PyPDFLoader(str(p)).load()

        if ext == ".txt":
            return TextLoader(
                str(p),
                encoding=options.text_encoding,
                autodetect_encoding=False
            ).load()

        if ext == ".docx":
            if options.docx_mode == "unstructured":
                return UnstructuredWordDocumentLoader(
                    str(p),
                    mode=options.unstructured_mode,
                ).load()

            return Docx2txtLoader(str(p)).load()

        raise UnsupportedDocumentType(
            f"Unsupported document type: {ext}. Supported: .pdf, .txt, .docx"
        )

    except UnsupportedDocumentType:
        raise

    except Exception as e:
        logger.exception("Failed to load document: %s", p)
        raise RuntimeError(f"Failed to load document {p.name}: {e}") from e
