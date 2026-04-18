"""
DRF serializers for the books API.
"""
from rest_framework import serializers
from .models import Book


class BookSerializer(serializers.ModelSerializer):
    """Full serializer for the Book model."""

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "rating",
            "price",
            "description",
            "image_url",
            "ai_summary",
            "ai_genre",
            "scraped_at",
            "is_indexed",
        ]
        read_only_fields = ["id", "scraped_at"]


class AskRequestSerializer(serializers.Serializer):
    """Validates incoming Q&A requests."""

    question = serializers.CharField(
        max_length=1000,
        help_text="The natural-language question to ask about the book collection.",
    )


class SourceSerializer(serializers.Serializer):
    """Represents a single source citation in the RAG response."""

    title = serializers.CharField()
    chunk = serializers.CharField()
    book_id = serializers.IntegerField(required=False)


class AskResponseSerializer(serializers.Serializer):
    """Structures the RAG pipeline response."""

    answer = serializers.CharField()
    sources = SourceSerializer(many=True)
    latency_ms = serializers.FloatField(
        help_text="End-to-end response latency in milliseconds.",
    )
