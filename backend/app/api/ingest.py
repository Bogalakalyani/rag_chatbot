from fastapi import APIRouter, UploadFile, File, HTTPException, status
from pathlib import Path
import uuid
import shutil
import logging

from ingestion.service import ingest_document

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

import tempfile
import os

UPLOAD_DIR = Path(tempfile.gettempdir()) / "document_uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

logger.info(f"Upload directory: {UPLOAD_DIR}")

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def _validate_file(file: UploadFile) -> str:
    """
    Validate file extension and return normalized suffix.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must have a filename"
        )

    suffix = Path(file.filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    return suffix


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Ingest a document and create a vector collection",
)
async def ingest(file: UploadFile = File(...)):
    """
    Ingest a single document (PDF, DOCX, TXT) and return a collection_id.
    """

    logger.info(f"Ingestion started: filename={file.filename}")

    _validate_file(file)

    collection_id = f"doc_{uuid.uuid4().hex}"
    logger.info(f"Generated collection_id={collection_id}")

    safe_filename = f"{collection_id}{Path(file.filename).suffix.lower()}"
    file_path = UPLOAD_DIR / safe_filename

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"File saved: path={file_path}, size={file_path.stat().st_size}")

        result = await ingest_document(
            path=str(file_path),
            collection=collection_id
        )
        
        logger.info(
            f"Ingestion completed: collection_id={collection_id}, "
            f"loaded={result['loaded']}, chunks={result['chunks']}, "
            f"stored={result['stored']}"
        )

    except Exception as exc:
        if file_path.exists():
            file_path.unlink(missing_ok=True)
        
        logger.error(
            f"Ingestion failed: collection_id={collection_id}, error={str(exc)}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest document: {str(exc)}"
        )

    finally:
        file.file.close()

    return {
        "collection_id": collection_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "message": "Document ingested successfully"
    }
