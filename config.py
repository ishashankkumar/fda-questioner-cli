"""
Configuration settings for FDA Questioner CLI
"""
import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
VECTOR_STORE_DIR = PROJECT_ROOT / ".vectorstore"

# Model settings
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Fast and efficient sentence transformer
CHUNK_SIZE = 2000  # Characters per chunk (increased for more complete context)
CHUNK_OVERLAP = 400  # Overlap between chunks

# Retrieval settings
TOP_K_DOCUMENTS = 5  # Number of similar chunks to retrieve
SIMILARITY_THRESHOLD = 0.5  # Minimum similarity score (0-1)

# LLM settings
MAX_CONTEXT_LENGTH = 4000  # Maximum context to send to LLM
TEMPERATURE = 0.1  # Lower = more focused, higher = more creative

# Create necessary directories
VECTOR_STORE_DIR.mkdir(exist_ok=True)
