# Document QA System - Full Stack Application

A RAG (Retrieval-Augmented Generation) system with a web interface for document-based question answering.

## Overview

This application allows users to upload documents (PDF, DOCX, TXT) and ask questions about their content using AI. It consists of:

- **Backend**: FastAPI-based RAG system using LangChain and LangGraph
- **Frontend**: Clean, modern web interface with drag-and-drop file upload

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- A Hugging Face API token ([Get one here](https://huggingface.co/settings/tokens))
- A modern web browser (Chrome, Firefox, Safari, or Edge)

## Quick Start Guide

### 1. Backend Setup

#### Install Dependencies

```bash
cd backend
python -m venv myenv
myenv/scripts/activate
cd app
pip install -r requirements.txt
```

#### Configure Environment

Copy the example environment file:

**Windows (Command Prompt):**
```bash
copy .env.example .env
```

**Windows (PowerShell) or Git Bash:**
```bash
cp .env.example .env
```

Edit `.env` and add your Hugging Face API token:

```env
HUGGINGFACEHUB_API_TOKEN=your_huggingface_token_here
```

Optional: Add LangSmith API key for tracing (debugging):

```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_api_key_here
```

#### Start the Backend Server

```bash
python main.py 
```

The backend API will be available at `http://localhost:8000`

### 2. Frontend Setup

Open a new terminal window:

#### Option A: Python HTTP Server (Recommended)

```bash
cd frontend
python -m http.server 8080
```

#### Option B: Node.js HTTP Server

```bash
cd frontend
npx http-server -p 8080
```

The frontend will be available at `http://localhost:8080`

## How to Run the Complete Application

### Step-by-Step Instructions

1. **Start the Backend** (Terminal 1):
    ```bash
    cd backend
    python -m venv myenv
    myenv/scripts/activate
    cd app
    pip install -r requirements.txt
    python main.py
    ```
   Wait until you see: `Uvicorn running on http://127.0.0.1:8000`

2. **Start the Frontend** (Terminal 2):
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Wait until you see: `Serving HTTP on :: port 8080`

3. **Open Your Browser**:
   - Navigate to `http://localhost:8080`
   - You should see the Document QA interface

4. **Upload a Document**:
   - Drag and drop a file (PDF, DOCX, or TXT) or click to browse
   - Click "Upload Document"
   - Wait for the success message

5. **Ask Questions**:
   - Type your question in the chat input
   - Press Enter or click send
   - View the AI-generated answer

