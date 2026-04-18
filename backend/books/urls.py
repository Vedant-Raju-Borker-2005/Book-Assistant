"""URL routing for the books API."""
from django.urls import path
from .views import BookListView, AskView, ScrapeView

urlpatterns = [
    path("books/", BookListView.as_view(), name="book-list"),
    path("ask/", AskView.as_view(), name="ask"),
    path("scrape/", ScrapeView.as_view(), name="scrape"),
]
