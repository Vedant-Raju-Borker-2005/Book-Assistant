"""
Full RAG (Retrieval-Augmented Generation) pipeline.

Orchestrates:
    1. Embedding the user's question
    2. Retrieving relevant chunks from ChromaDB
    3. Building a context-augmented prompt
    4. Querying the LLM for a grounded answer
    5. Returning the answer with source citations and latency
"""
import logging
import os
import time

import requests
from dotenv import load_dotenv

from . import chunker, embeddings, vector_store

load_dotenv()

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# LLM Configuration
# ---------------------------------------------------------------------------
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "lmstudio")
LLM_API_BASE = os.getenv("LLM_API_BASE", "http://localhost:1234/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "local-model")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# ---------------------------------------------------------------------------
# RAG Prompt Template
# ---------------------------------------------------------------------------
RAG_SYSTEM_PROMPT = (
    "You are a helpful book recommendation assistant. "
    "Answer the user's question based ONLY on the provided context from our book database. "
    "If the context doesn't contain enough information, say so honestly. "
    "Always cite which book(s) your answer is based on."
)

RAG_USER_TEMPLATE = """Context from our book database:
{context}

---
User's question: {question}

Please provide a helpful, accurate answer based on the context above. 
Mention the book titles you are referencing."""


def index_all_books():
    """
    Index all un-indexed books from the Django database into ChromaDB.
    Call this after scraping new books.
    """
    # Lazy import to avoid circular imports with Django
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django

    django.setup()

    from books.models import Book

    unindexed = Book.objects.filter(is_indexed=False).exclude(description="")
    logger.info("Found %d un-indexed books to process.", unindexed.count())

    total_chunks = 0
    for book in unindexed:
        try:
            # Chunk the description
            chunks = chunker.chunk_text(book.description)
            if not chunks:
                logger.debug("No chunks generated for book %d.", book.id)
                continue

            # Generate embeddings
            chunk_embeddings = embeddings.encode(chunks)

            # Store in ChromaDB
            indexed = vector_store.index_book(
                book_id=book.id,
                title=book.title,
                chunks=chunks,
                embeddings=chunk_embeddings,
            )
            total_chunks += indexed

            # Mark as indexed
            book.is_indexed = True
            book.save(update_fields=["is_indexed"])

        except Exception as exc:
            logger.error("Failed to index book %d (%s): %s", book.id, book.title, exc)

    logger.info("Indexing complete. Total chunks indexed: %d", total_chunks)
    return total_chunks


def _build_context(search_results: dict) -> tuple[str, list[dict]]:
    """
    Build a context string and source list from ChromaDB search results.

    Returns:
        Tuple of (context_string, sources_list).
    """
    documents = search_results.get("documents", [[]])[0]
    metadatas = search_results.get("metadatas", [[]])[0]

    if not documents:
        return "", []

    context_parts = []
    sources = []
    seen_titles = set()

    for doc, meta in zip(documents, metadatas):
        title = meta.get("title", "Unknown Book")
        book_id = meta.get("book_id", "")

        context_parts.append(f"[From \"{title}\"]:\n{doc}")

        # Deduplicate sources by title
        if title not in seen_titles:
            sources.append(
                {
                    "title": title,
                    "chunk": doc[:200] + ("..." if len(doc) > 200 else ""),
                    "book_id": int(book_id) if book_id else 0,
                }
            )
            seen_titles.add(title)

    context = "\n\n".join(context_parts)
    return context, sources


def _query_llm(context: str, question: str) -> str:
    """Send the augmented prompt to the configured LLM."""
    user_message = RAG_USER_TEMPLATE.format(context=context, question=question)

    if LLM_PROVIDER == "openai":
        return _query_openai(user_message)
    else:
        return _query_lm_studio(user_message)


def _query_lm_studio(user_message: str) -> str:
    """Call LM Studio's OpenAI-compatible API."""
    url = f"{LLM_API_BASE}/chat/completions"
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.4,
        "max_tokens": 600,
    }

    response = requests.post(
        url,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=60,
    )
    response.raise_for_status()

    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def _query_openai(user_message: str) -> str:
    """Call the OpenAI API."""
    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.4,
        max_tokens=600,
    )
    return response.choices[0].message.content.strip()


def ask(question: str) -> dict:
    """
    Full RAG pipeline: question → embed → retrieve → augment → generate.

    Args:
        question: The user's natural-language question.

    Returns:
        Dict with keys: answer (str), sources (list), latency_ms (float).
    """
    start_time = time.perf_counter()

    try:
        # Step 1: Embed the question
        query_embedding = embeddings.encode_single(question)
        if not query_embedding:
            return {
                "answer": "Failed to generate embedding for the question.",
                "sources": [],
                "latency_ms": _elapsed_ms(start_time),
            }

        # Step 2: Retrieve relevant chunks from ChromaDB
        search_results = vector_store.search(query_embedding, n_results=5)

        # Step 3: Build context from results
        context, sources = _build_context(search_results)

        if not context:
            return {
                "answer": (
                    "I don't have enough information in the book database to answer "
                    "this question. Try scraping some books first using the scraper."
                ),
                "sources": [],
                "latency_ms": _elapsed_ms(start_time),
            }

        # Step 4: Query LLM with augmented context
        try:
            answer = _query_llm(context, question)
        except requests.exceptions.ConnectionError:
            answer = (
                "⚠️ Cannot connect to the LLM server. "
                "Please ensure LM Studio is running on localhost:1234, "
                "or configure the OpenAI API key.\n\n"
                f"Based on the retrieved context, here are the relevant excerpts:\n\n{context}"
            )
        except Exception as llm_exc:
            logger.exception("LLM query failed: %s", llm_exc)
            answer = (
                f"⚠️ LLM query failed: {str(llm_exc)}\n\n"
                f"However, here are the relevant book excerpts:\n\n{context}"
            )

        return {
            "answer": answer,
            "sources": sources,
            "latency_ms": _elapsed_ms(start_time),
        }

    except Exception as exc:
        logger.exception("RAG pipeline error: %s", exc)
        return {
            "answer": f"An error occurred: {str(exc)}",
            "sources": [],
            "latency_ms": _elapsed_ms(start_time),
        }


def _elapsed_ms(start_time: float) -> float:
    """Calculate elapsed time in milliseconds."""
    return round((time.perf_counter() - start_time) * 1000, 2)
