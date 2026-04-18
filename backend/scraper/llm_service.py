"""
LLM integration service for generating book summaries and genre classifications.

Supports two providers:
    - LM Studio  (OpenAI-compatible local server at localhost:1234)
    - OpenAI API (cloud-based)

The provider is selected via the LLM_PROVIDER environment variable.
"""
import json
import logging
import os
from typing import Optional

import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "lmstudio")
LLM_API_BASE = os.getenv("LLM_API_BASE", "http://localhost:1234/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "local-model")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# ---------------------------------------------------------------------------
# Prompt Template
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a literary analyst. Given a book description, you must return "
    "a JSON object with exactly two keys:\n"
    '  "summary": a concise 2-3 sentence summary of the book,\n'
    '  "genre": the most fitting genre classification '
    "(e.g., Fiction, Mystery, Romance, Science Fiction, Fantasy, "
    "Non-Fiction, Thriller, Historical Fiction, etc.).\n\n"
    "Return ONLY valid JSON. No extra text or markdown."
)


def _call_lm_studio(description: str, timeout: int = 30) -> dict:
    """Call LM Studio's OpenAI-compatible API."""
    url = f"{LLM_API_BASE}/chat/completions"
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Book description:\n\n{description}",
            },
        ],
        "temperature": 0.3,
        "max_tokens": 300,
    }
    headers = {"Content-Type": "application/json"}

    response = requests.post(url, json=payload, headers=headers, timeout=timeout)
    response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"].strip()
    return _parse_llm_json(content)


def _call_openai(description: str, timeout: int = 30) -> dict:
    """Call the OpenAI API."""
    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Book description:\n\n{description}",
                },
            ],
            temperature=0.3,
            max_tokens=300,
            timeout=timeout,
        )
        content = response.choices[0].message.content.strip()
        return _parse_llm_json(content)
    except ImportError:
        logger.error("openai package not installed.")
        return _fallback_result()


def _parse_llm_json(content: str) -> dict:
    """Parse the LLM response, handling markdown code fences."""
    # Strip markdown code fences if present
    if content.startswith("```"):
        lines = content.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        content = "\n".join(lines)

    try:
        result = json.loads(content)
        return {
            "summary": result.get("summary", ""),
            "genre": result.get("genre", "Unknown"),
        }
    except json.JSONDecodeError:
        logger.warning("Failed to parse LLM JSON response: %s", content[:200])
        return _fallback_result()


def _fallback_result() -> dict:
    """Return fallback values when LLM call fails."""
    return {"summary": "", "genre": "Unknown"}


def get_summary_and_genre(description: str) -> dict:
    """
    Send a book description to the configured LLM and return
    a dict with 'summary' and 'genre' keys.

    Args:
        description: The full book description text.

    Returns:
        dict with keys 'summary' (str) and 'genre' (str).
    """
    if not description or len(description.strip()) < 20:
        logger.debug("Description too short for AI analysis.")
        return _fallback_result()

    try:
        if LLM_PROVIDER == "openai":
            return _call_openai(description)
        else:
            return _call_lm_studio(description)
    except requests.exceptions.ConnectionError:
        logger.warning(
            "Cannot connect to LLM server at %s. Is it running?", LLM_API_BASE
        )
        return _fallback_result()
    except requests.exceptions.Timeout:
        logger.warning("LLM request timed out.")
        return _fallback_result()
    except Exception as exc:
        logger.exception("Unexpected LLM error: %s", exc)
        return _fallback_result()


def enrich_books_with_ai(books: list[dict]) -> list[dict]:
    """
    Enrich a list of book dicts with AI-generated summary and genre.

    Args:
        books: List of book dicts (must contain 'description' key).

    Returns:
        The same list with 'ai_summary' and 'ai_genre' keys added.
    """
    for i, book in enumerate(books):
        description = book.get("description", "")
        logger.info(
            "Enriching book %d/%d: %s",
            i + 1,
            len(books),
            book.get("title", "Unknown")[:50],
        )

        result = get_summary_and_genre(description)
        book["ai_summary"] = result["summary"]
        book["ai_genre"] = result["genre"]

    return books
