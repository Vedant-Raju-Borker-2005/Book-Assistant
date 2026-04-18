"""
Book model — stores scraped book data along with AI-generated metadata.
"""
from django.db import models


class Book(models.Model):
    """Represents a book scraped from an online source."""

    title = models.CharField(
        max_length=500,
        help_text="Title of the book.",
    )
    author = models.CharField(
        max_length=300,
        blank=True,
        default="",
        help_text="Author name(s).",
    )
    rating = models.FloatField(
        default=0.0,
        help_text="Star rating (0–5).",
    )
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0.00,
        help_text="Price in GBP.",
    )
    description = models.TextField(
        blank=True,
        default="",
        help_text="Full book description / synopsis.",
    )
    image_url = models.URLField(
        max_length=1000,
        blank=True,
        default="",
        help_text="URL to the book cover image.",
    )

    # --- AI-Generated Fields ---
    ai_summary = models.TextField(
        blank=True,
        default="",
        help_text="AI-generated summary of the book description.",
    )
    ai_genre = models.CharField(
        max_length=200,
        blank=True,
        default="",
        help_text="AI-classified genre(s).",
    )

    # --- Metadata ---
    scraped_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the book was scraped.",
    )
    is_indexed = models.BooleanField(
        default=False,
        help_text="Whether the book has been indexed in ChromaDB.",
    )

    class Meta:
        ordering = ["-scraped_at"]
        verbose_name = "Book"
        verbose_name_plural = "Books"

    def __str__(self) -> str:
        return f"{self.title} ({self.rating}★)"
