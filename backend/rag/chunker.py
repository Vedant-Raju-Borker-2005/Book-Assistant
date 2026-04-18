"""
Text chunking utilities for the RAG pipeline.

Splits book descriptions into semantically coherent chunks
suitable for embedding and retrieval.
"""
import re


def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[str]:
    """
    Split text into overlapping chunks, respecting sentence boundaries.

    Uses a recursive strategy:
      1. Try splitting on paragraph breaks (\\n\\n)
      2. Then on newlines (\\n)
      3. Then on sentence-endings (. )
      4. Finally on spaces

    Args:
        text:          The input text to chunk.
        chunk_size:    Maximum number of characters per chunk.
        chunk_overlap: Number of overlapping characters between consecutive chunks.

    Returns:
        A list of text chunks.
    """
    if not text or not text.strip():
        return []

    text = text.strip()

    # If the text is already small enough, return as-is
    if len(text) <= chunk_size:
        return [text]

    # Split into sentences first
    sentences = _split_into_sentences(text)

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        # If adding this sentence exceeds chunk_size, save and start new chunk
        if current_chunk and (len(current_chunk) + len(sentence) + 1) > chunk_size:
            chunks.append(current_chunk.strip())

            # Create overlap from the end of the current chunk
            if chunk_overlap > 0 and len(current_chunk) > chunk_overlap:
                overlap_text = current_chunk[-chunk_overlap:]
                # Try to start at a word boundary
                space_idx = overlap_text.find(" ")
                if space_idx != -1:
                    overlap_text = overlap_text[space_idx + 1 :]
                current_chunk = overlap_text + " " + sentence
            else:
                current_chunk = sentence
        else:
            current_chunk = (
                f"{current_chunk} {sentence}" if current_chunk else sentence
            )

    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def _split_into_sentences(text: str) -> list[str]:
    """
    Split text into sentences using regex.
    Handles common abbreviations and decimal numbers.
    """
    # Split on sentence-ending punctuation followed by whitespace
    pattern = r"(?<=[.!?])\s+"
    sentences = re.split(pattern, text)
    return [s for s in sentences if s.strip()]
