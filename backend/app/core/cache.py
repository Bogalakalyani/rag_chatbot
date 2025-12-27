
import hashlib
import logging
from collections import OrderedDict
from typing import Optional

logger = logging.getLogger(__name__)


class QueryCache:
    """
    In-memory LRU cache for query responses.
    Stores the last N question-answer pairs per collection.
    """
    
    def __init__(self, maxsize: int = 5):
        """
        Initialize cache with maximum size.
        
        Args:
            maxsize: Maximum number of cached queries per collection
        """
        self.maxsize = maxsize
        self._cache: dict[str, OrderedDict] = {}
        logger.info(f"QueryCache initialized with maxsize={maxsize}")
    
    def _get_cache_key(self, question: str) -> str:
        """
        Generate cache key from question using hash.
        
        Args:
            question: User question
            
        Returns:
            Hash of the question (lowercase, stripped)
        """
        normalized = question.lower().strip()
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def get(self, collection_id: str, question: str) -> Optional[str]:
        """
        Get cached answer for a question.
        
        Args:
            collection_id: Document collection ID
            question: User question
            
        Returns:
            Cached answer if found, None otherwise
        """
        if collection_id not in self._cache:
            logger.debug(f"Cache miss: collection_id={collection_id} not in cache")
            return None
        
        cache_key = self._get_cache_key(question)
        collection_cache = self._cache[collection_id]
        
        if cache_key in collection_cache:
            collection_cache.move_to_end(cache_key)
            answer = collection_cache[cache_key]
            logger.info(
                f"Cache HIT: collection_id={collection_id}, "
                f"question_hash={cache_key[:8]}, "
                f"cache_size={len(collection_cache)}"
            )
            return answer
        
        logger.debug(
            f"Cache MISS: collection_id={collection_id}, "
            f"question_hash={cache_key[:8]}"
        )
        return None
    
    def set(self, collection_id: str, question: str, answer: str) -> None:
        """
        Store answer in cache.
        
        Args:
            collection_id: Document collection ID
            question: User question
            answer: Generated answer
        """
        if collection_id not in self._cache:
            self._cache[collection_id] = OrderedDict()
            logger.debug(f"Created new cache for collection_id={collection_id}")
        
        cache_key = self._get_cache_key(question)
        collection_cache = self._cache[collection_id]

        collection_cache[cache_key] = answer
        collection_cache.move_to_end(cache_key)

        if len(collection_cache) > self.maxsize:
            oldest_key = next(iter(collection_cache))
            collection_cache.pop(oldest_key)
            logger.debug(
                f"Cache eviction: removed oldest entry from collection_id={collection_id}"
            )
        
        logger.info(
            f"Cache SET: collection_id={collection_id}, "
            f"question_hash={cache_key[:8]}, "
            f"cache_size={len(collection_cache)}/{self.maxsize}"
        )
    
    def clear(self, collection_id: Optional[str] = None) -> None:
        """
        Clear cache for a collection or all collections.
        
        Args:
            collection_id: If provided, clear only this collection's cache.
                          If None, clear all caches.
        """
        if collection_id:
            if collection_id in self._cache:
                del self._cache[collection_id]
                logger.info(f"Cache cleared for collection_id={collection_id}")
        else:
            self._cache.clear()
            logger.info("All caches cleared")
    
    def get_stats(self) -> dict:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        return {
            "collections": len(self._cache),
            "total_entries": sum(len(cache) for cache in self._cache.values()),
            "maxsize_per_collection": self.maxsize,
            "collections_detail": {
                cid: len(cache) for cid, cache in self._cache.items()
            }
        }

query_cache = QueryCache(maxsize=5)
