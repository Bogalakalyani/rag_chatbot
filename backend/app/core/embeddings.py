
from langchain_huggingface import HuggingFaceEmbeddings
from config import settings

def embeddings(sync: bool = True):
    """
    Return a HuggingFaceEmbeddings instance
    with production-level configuration.

    - model_kwargs sets inference device
    - encode_kwargs sets normalization for cosine similarity
    - cache_folder ensures consistent caching behavior
    """
    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL,
        model_kwargs={"device": settings.EMBEDDING_DEVICE},
        encode_kwargs={"normalize_embeddings": True},
        cache_folder=settings.EMBEDDING_CACHE_DIR,
    )
