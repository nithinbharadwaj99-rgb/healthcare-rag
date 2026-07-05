# Healthcare RAG

A LangChain-based healthcare analytics assistant that loads records from PostgreSQL, builds a Chroma vector store, and answers natural-language questions with Ollama.

## What It Does

- Loads patient, admission, billing, and diagnosis data from PostgreSQL
- Builds or reuses a local Chroma vector store
- Uses Ollama for embeddings and answer generation
- Logs retrieved source records to Excel and PDF exports

## Project Files

- `main.py` runs the interactive CLI
- `database_loader.py` reads healthcare records from PostgreSQL
- `vector_store.py` creates and loads the Chroma store
- `rag_chain.py` builds the RetrievalQA chain
- `export.py` writes query logs to `exports/`

## Prerequisites

- Python 3.11+
- PostgreSQL with a `healthcare` schema and the required tables
- Ollama running locally
- Ollama models pulled locally:
  - `mistral`
  - `nomic-embed-text`

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy the environment template and update values if needed:

```bash
cp .env.example .env
```

4. Make sure PostgreSQL and Ollama are running.

## Run

```bash
python main.py
```

On first run, the app will create `chroma_db/`. Query logs are written to `exports/`.

## Git Notes

The repo ignores local runtime artifacts such as:

- `venv/`
- `chroma_db/`
- `exports/`
- `__pycache__/`
- `.env`
