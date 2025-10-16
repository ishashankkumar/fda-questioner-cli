"""
Configuration settings for FDA Questioner CLI
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Silence tokenizers warnings about forking
os.environ["TOKENIZERS_PARALLELISM"] = "false"

# Load environment variables from .env file if it exists
# Look for .env in: current directory, home directory, or config directory
env_locations = [
    Path.cwd() / ".env",  # Current working directory
    Path.home() / ".fda-questioner-cli" / ".env",  # User config directory
    Path(__file__).parent.parent / ".env",  # Project root
]

for env_file in env_locations:
    if env_file.exists():
        load_dotenv(env_file)
        break

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
VECTOR_STORE_DIR = os.getenv("VECTOR_STORE_DIR", str(PROJECT_ROOT / ".vectorstore"))
VECTOR_STORE_DIR = Path(VECTOR_STORE_DIR)

# Model settings
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "2000"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "400"))

# Retrieval settings
TOP_K_DOCUMENTS = int(os.getenv("TOP_K_DOCUMENTS", "5"))
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.5"))

# LLM settings
MAX_CONTEXT_LENGTH = int(os.getenv("MAX_CONTEXT_LENGTH", "4000"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.1"))

# OpenAI settings (optional, will use environment variable if not set here)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# Ollama settings
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# Create necessary directories
VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
