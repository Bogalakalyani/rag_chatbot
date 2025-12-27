
import os
from dotenv import load_dotenv


load_dotenv()

class Settings:

    CHROMA_DIR: str = os.getenv("CHROMA_DIR", "data/chroma")
    CHROMA_COLLECTION: str = os.getenv("CHROMA_COLLECTION", "documents")

    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    EMBEDDING_DEVICE: str = os.getenv("EMBEDDING_DEVICE", "cpu")
    EMBEDDING_CACHE_DIR: str = os.getenv("EMBEDDING_CACHE_DIR", "data/embeddings_cache")

    LLM_MODEL: str = os.getenv("LLM_MODEL", "mistralai/Mistral-7B-Instruct-v0.2")

    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))
    TOKENIZER_NAME: str = os.getenv("TOKENIZER_NAME", "cl100k_base")

    TOP_K: int = int(os.getenv("TOP_K", "4"))
    RETRIEVER_SEARCH_TYPE: str = os.getenv("RETRIEVER_SEARCH_TYPE", "similarity")
    RETRIEVER_FETCH_K: int = int(os.getenv("RETRIEVER_FETCH_K", "20"))
    RETRIEVER_LAMBDA: float = float(os.getenv("RETRIEVER_LAMBDA", "0.5"))
    RETRIEVER_SCORE_THRESHOLD: float = float(os.getenv("RETRIEVER_SCORE_THRESHOLD", "0.0"))

    HUGGINGFACEHUB_API_TOKEN: str = os.getenv("HUGGINGFACEHUB_API_TOKEN", "")
    PROVIDER: str = os.getenv("PROVIDER", "novita")
    PRIMARY_MODEL: str = os.getenv("PRIMARY_MODEL", "meta-llama/Llama-3.2-3B-Instruct")
    FALLBACK_MODEL: str = os.getenv("FALLBACK_MODEL", "mistralai/Mistral-7B-Instruct-v0.2")

    LANGCHAIN_TRACING_V2: str = os.getenv("LANGCHAIN_TRACING_V2", "true")
    LANGCHAIN_ENDPOINT: str = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
    LANGCHAIN_API_KEY: str = os.getenv("LANGCHAIN_API_KEY", "")
    LANGCHAIN_PROJECT: str = os.getenv("LANGCHAIN_PROJECT", "rag_agent_example")

settings = Settings()
