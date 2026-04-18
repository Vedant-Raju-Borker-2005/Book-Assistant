"""
API views for the Book Assistant.

Endpoints:
    GET  /api/books/    — List all books (paginated)
    POST /api/ask/      — Ask a question via RAG pipeline
    POST /api/scrape/   — Trigger the web scraper
"""
import logging
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Book
from .serializers import (
    BookSerializer,
    AskRequestSerializer,
    AskResponseSerializer,
)

logger = logging.getLogger(__name__)


class BookListView(generics.ListAPIView):
    """
    GET /api/books/
    Returns a paginated list of all scraped books.
    Supports ?search= query param for title filtering.
    """

    serializer_class = BookSerializer

    def get_queryset(self):
        queryset = Book.objects.all()
        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(title__icontains=search)
        return queryset


class AskView(APIView):
    """
    POST /api/ask/
    Accepts a natural-language question, runs the RAG pipeline,
    and returns an answer with source citations and latency.
    """

    def post(self, request):
        serializer = AskRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.validated_data["question"]

        try:
            from rag.pipeline import ask as rag_ask

            result = rag_ask(question)
        except Exception as exc:
            logger.exception("RAG pipeline error for question: %s", question)
            return Response(
                {"error": f"RAG pipeline failed: {str(exc)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        response_serializer = AskResponseSerializer(data=result)
        if response_serializer.is_valid():
            return Response(response_serializer.validated_data)
        return Response(result)  # fallback: return raw result


class ScrapeView(APIView):
    """
    POST /api/scrape/
    Triggers the Selenium scraper to collect book data.
    Optionally accepts {"pages": N} to limit scraping depth.
    """

    def post(self, request):
        pages = request.data.get("pages", 2)

        try:
            from scraper.scraper import scrape_books
            from scraper.llm_service import enrich_books_with_ai

            # Step 1: Scrape raw book data
            books = scrape_books(max_pages=int(pages))
            logger.info("Scraped %d books.", len(books))

            # Step 2: Enrich with AI summaries and genres
            enriched = enrich_books_with_ai(books)
            logger.info("Enriched %d books with AI metadata.", len(enriched))

            # Step 3: Save to database
            saved_count = 0
            for book_data in enriched:
                _, created = Book.objects.update_or_create(
                    title=book_data["title"],
                    defaults=book_data,
                )
                if created:
                    saved_count += 1

            # Step 4: Index new books in ChromaDB
            try:
                from rag.pipeline import index_all_books
                index_all_books()
            except Exception as idx_err:
                logger.warning("Indexing error (non-fatal): %s", idx_err)

            return Response(
                {
                    "message": f"Scraped {len(books)} books, saved {saved_count} new.",
                    "total_in_db": Book.objects.count(),
                },
                status=status.HTTP_201_CREATED,
            )

        except Exception as exc:
            logger.exception("Scraping failed.")
            return Response(
                {"error": f"Scraping failed: {str(exc)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
