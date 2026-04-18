"""
ChromaDB vector store operations.

Handles collection management, document indexing, and similarity search.
Persists data to disk for durability.
"""
import logging
import os
from typing import Optional

import chromadb
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = "book_chunks"

# Singleton client
_client: Optional[chromadb.PersistentClient] = None
_collection = None


def _get_client() -> chromadb.PersistentClient:
    """Get or create the ChromaDB persistent client."""
    global _client
    if _client is None:
        os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
        _client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        logger.info("ChromaDB client initialized at: %s", CHROMA_PERSIST_DIR)
    return _client


def _get_collection():
    """Get or create the book_chunks collection."""
    global _collection
    if _collection is None:
        client = _get_client()
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"description": "Book description chunks for RAG retrieval"},
        )
        logger.info(
            "ChromaDB collection '%s' ready. Current count: %d",
            COLLECTION_NAME,
            _collection.count(),
        )
    return _collection


def index_book(
    book_id: int,
    title: str,
    chunks: list[str],
    embeddings: list[list[float]],
) -> int:
    """
    Index a book's description chunks into ChromaDB.

    Args:
        book_id:    The database ID of the book.
        title:      The book title (stored as metadata).
        chunks:     List of text chunks from the book description.
        embeddings: Corresponding embedding vectors for each chunk.

    Returns:
        Number of chunks indexed.
    """
    if not chunks or not embeddings:
        logger.warning("No chunks/embeddings to index for book %d.", book_id)
        return 0

    collection = _get_collection()

    ids = [f"book_{book_id}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "book_id": str(book_id),
            "title": title,
            "chunk_index": i,
        }
        for i in range(len(chunks))
    ]

    # Upsert to handle re-indexing gracefully
    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
    )

    logger.info("Indexed %d chunks for book '%s' (ID: %d).", len(chunks), title, book_id)
    return len(chunks)


def search(
    query_embedding: list[float],
    n_results: int = 5,
) -> dict:
    """
    Perform a similarity search in the vector store.

    Args:
        query_embedding: The embedding vector of the search query.
        n_results:       Maximum number of results to return.

    Returns:
        ChromaDB query results dict with keys:
        ids, embeddings, documents, metadatas, distances.
    """
    collection = _get_collection()

    if collection.count() == 0:
        logger.warning("ChromaDB collection is empty. No results to return.")
        return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count()),
    )

    logger.info(
        "Search returned %d results.",
        len(results["ids"][0]) if results["ids"] else 0,
    )
    return results


def get_collection_stats() -> dict:
    """Return basic statistics about the vector store."""
    collection = _get_collection()
    return {
        "collection_name": COLLECTION_NAME,
        "total_chunks": collection.count(),
        "persist_dir": CHROMA_PERSIST_DIR,
    }


def clear_collection():
    """Delete and recreate the collection (useful for re-indexing)."""
    global _collection
    client = _get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    _collection = None
    _get_collection()
    logger.info("Collection '%s' cleared and recreated.", COLLECTION_NAME)
