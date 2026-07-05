import os
from dotenv import load_dotenv

load_dotenv()

# PostgreSQL Connection
DB_SCHEMA = os.getenv("DB_SCHEMA", "healthcare")

DATABASE_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5433")),
    "dbname": os.getenv("DB_NAME", "nithin"),
    "user": os.getenv("DB_USER", "nithin"),
    "options": f"-c search_path={DB_SCHEMA}",
}

if os.getenv("DB_PASSWORD"):
    DATABASE_CONFIG["password"] = os.getenv("DB_PASSWORD")

# Ollama Settings
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")  # generation LLM
OLLAMA_EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
OLLAMA_API_BASE = os.getenv("OLLAMA_API_BASE", "http://localhost:11434")

# LangChain Settings
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
