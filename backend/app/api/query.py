from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
import logging

from graph.qa_graph import build_graph
from core.cache import query_cache

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/query", tags=["Query"])

graph = build_graph()

class QueryRequest(BaseModel):
    collection_id: str = Field(
        ...,
        min_length=1,
        description="Collection identifier returned during ingestion"
    )
    question: str = Field(
        ...,
        min_length=1,
        description="User question to ask against the document"
    )


class QueryResponse(BaseModel):
    collection_id: str
    question: str
    answer: str


@router.post(
    "",
    response_model=QueryResponse,
    status_code=status.HTTP_200_OK,
    summary="Query a document collection",
    description="Ask a question grounded in an ingested document collection"
)
async def query(req: QueryRequest):
    """
    Query a previously ingested document collection using its collection_id.
    Uses in-memory cache for recently asked questions.
    """
    if not req.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty or whitespace"
        )

    logger.info(
        f"Query received: collection_id={req.collection_id}, "
        f"question_length={len(req.question)}"
    )

    cached_answer = query_cache.get(req.collection_id, req.question)
    if cached_answer:
        logger.info(
            f"Returning cached answer for collection_id={req.collection_id}"
        )
        return QueryResponse(
            collection_id=req.collection_id,
            question=req.question,
            answer=cached_answer
        )

    logger.info(
        f"Cache miss - generating answer for collection_id={req.collection_id}"
    )

    try:
        import asyncio
        from functools import partial
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            partial(
                graph.invoke,
                {
                    "collection_id": req.collection_id,
                    "question": req.question
                }
            )
        )

    except Exception as exc:
        logger.error(
            f"Query failed: collection_id={req.collection_id}, error={str(exc)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process query: {str(exc)}"
        )

    if "answer" not in result:
        logger.error(
            f"Invalid response from QA engine: collection_id={req.collection_id}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invalid response from QA engine"
        )

    answer = result["answer"]

    query_cache.set(req.collection_id, req.question, answer)
    logger.info(
        f"Answer generated and cached for collection_id={req.collection_id}"
    )

    return QueryResponse(
        collection_id=req.collection_id,
        question=req.question,
        answer=answer
    )


@router.get(
    "/cache/stats",
    summary="Get cache statistics",
    description="View in-memory cache statistics"
)
async def get_cache_stats():
    """
    Get statistics about the query cache.
    """
    stats = query_cache.get_stats()
    logger.info(f"Cache stats requested: {stats}")
    return stats


@router.delete(
    "/cache/{collection_id}",
    summary="Clear cache for a collection",
    description="Clear cached queries for a specific collection"
)
async def clear_cache(collection_id: str):
    """
    Clear cache for a specific collection.
    """
    query_cache.clear(collection_id)
    logger.info(f"Cache cleared for collection_id={collection_id}")
    return {"message": f"Cache cleared for collection {collection_id}"}
