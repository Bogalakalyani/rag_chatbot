# Document-Aware QA Service

Production-grade RAG (Retrieval-Augmented Generation) system using LangChain and LangGraph.

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

- **HUGGINGFACEHUB_API_TOKEN**: Get from [Hugging Face Settings](https://huggingface.co/settings/tokens)
- **LANGCHAIN_API_KEY** (optional): Get from [LangSmith](https://smith.langchain.com/settings) for tracing

**How Configuration Works:**
1. `.env` file contains your environment-specific values (API keys, model names, etc.)
2. `app/config.py` defines a `Settings` class that inherits from Pydantic's `BaseSettings`
3. The `model_config = SettingsConfigDict(env_file="../.env")` tells Pydantic where the .env file is
4. When `settings = Settings()` is executed, Pydantic **automatically**:
   - Opens and reads the .env file
   - Parses each KEY=VALUE pair
   - Matches them to class fields
   - Creates a settings object with those values
5. All modules import `settings` from `config.py` for centralized configuration
6. You can override any setting by adding it to `.env`

**The loading happens automatically** - no explicit file reading code needed! Pydantic's `BaseSettings` handles it all when the class is instantiated.

Want to see exactly how it works? Run:
```bash
python simple_example.py
```

### 3. Test Configuration (Optional)

```bash
python test_config.py
```

This will verify your `.env` file is being loaded correctly.

### 4. Run the Application

```bash
# From the backend directory
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Health Check
```bash
GET /health
```

### Ingest Document
```bash
POST /ingest
Content-Type: multipart/form-data

file: <your-document.pdf|.docx|.txt>
```

Response:
```json
{
  "collection_id": "doc_abc123...",
  "filename": "document.pdf",
  "content_type": "application/pdf",
  "message": "Document ingested successfully"
}
```

### Query Document
```bash
POST /query
Content-Type: application/json

{
  "collection_id": "doc_abc123...",
  "question": "What is the main topic?"
}
```

Response:
```json
{
  "collection_id": "doc_abc123...",
  "question": "What is the main topic?",
  "answer": "Based on the provided documents..."
}
```

## Configuration

Default settings are in `app/config.py`. You can override them via environment variables in `.env`:

- **CHROMA_DIR**: Vector store directory (default: `data/chroma`)
- **CHUNK_SIZE**: Text chunk size (default: `500`)
- **TOP_K**: Number of retrieved chunks (default: `4`)
- **EMBEDDING_MODEL**: Embedding model name
- **PRIMARY_MODEL**: Primary LLM model
- **FALLBACK_MODEL**: Fallback LLM model

## Project Structure

```
app/
├── api/              # FastAPI endpoints
│   ├── ingest.py     # Document ingestion
│   └── query.py      # Question answering
├── core/             # Core components
│   ├── embeddings.py # Embedding configuration
│   ├── llm.py        # LLM with fallback
│   └── vector_store.py # Chroma vector store
├── ingestion/        # Document processing
│   ├── loaders.py    # Document loaders
│   ├── splitter.py   # Text splitting
│   └── service.py    # Ingestion service
├── retrieval/        # Retrieval logic
│   └── retriever.py  # Vector retriever
├── rag/              # RAG components
│   ├── chain.py      # RAG chain
│   ├── prompt.py     # Prompt templates
│   └── utils.py      # Utilities
├── graph/            # LangGraph workflow
│   └── qa_graph.py   # QA graph
├── config.py         # Configuration
└── main.py           # FastAPI app
```

## Features

- ✅ Multi-format document support (PDF, DOCX, TXT)
- ✅ Collection-based document isolation
- ✅ Configurable text chunking strategies
- ✅ Multiple retrieval methods (similarity, MMR, threshold)
- ✅ LLM fallback mechanism
- ✅ LangSmith tracing integration
- ✅ Production-ready error handling
