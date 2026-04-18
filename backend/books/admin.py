"""Admin registration for the Book model."""
from django.contrib import admin
from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """Admin interface for managing books."""

    list_display = ["title", "author", "rating", "ai_genre", "is_indexed", "scraped_at"]
    list_filter = ["ai_genre", "is_indexed", "rating"]
    search_fields = ["title", "author", "description"]
    readonly_fields = ["scraped_at"]
