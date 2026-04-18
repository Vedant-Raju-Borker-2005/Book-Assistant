"""
Embedding service using sentence-transformers.

Uses a singleton pattern to avoid reloading the model on every request.
Default model: all-MiniLM-L6-v2 (fast, lightweight, good quality).
"""
import logging
import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Singleton instance
_model = None


def _get_model():
    """Lazy-load the sentence-transformers model (singleton)."""
    global _model
    if _model is None:
        logger.info("Loading embedding model: %s", EMBEDDING_MODEL_NAME)
        try:
            from sentence_transformers import SentenceTransformer

            _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
            logger.info("Embedding model loaded successfully.")
        except Exception as exc:
            logger.exception("Failed to load embedding model: %s", exc)
            raise
    return _model


def encode(texts: list[str]) -> list[list[float]]:
    """
    Encode a list of text strings into embedding vectors.

    Args:
        texts: List of text strings to embed.

    Returns:
        List of embedding vectors (each a list of floats).
    """
    if not texts:
        return []

    model = _get_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()


def encode_single(text: str) -> list[float]:
    """
    Encode a single text string into an embedding vector.

    Args:
        text: The text string to embed.

    Returns:
        A single embedding vector (list of floats).
    """
    result = encode([text])
    return result[0] if result else []


def get_embedding_dimension() -> int:
    """Return the dimensionality of the embedding model's output."""
    model = _get_model()
    return model.get_sentence_embedding_dimension()
