# 📚 Book Intelligence Platform

A full-stack **Document Intelligence Platform** that scrapes book data, stores it in a Django backend, and implements a **RAG (Retrieval-Augmented Generation)** pipeline for intelligent Q&A.

## Architecture

```
┌─────────────────┐     ┌──────────────────────────────────┐     ┌─────────────────┐
│  React Frontend │────▶│     Django REST Framework        │────▶│     MySQL       │
│  (Tailwind CSS) │     │                                  │     │  (Metadata DB)  │
└─────────────────┘     │  ┌────────────┐ ┌─────────────┐  │     └─────────────────┘
                        │  │  Scraper   │ │ RAG Pipeline │  │     ┌─────────────────┐
                        │  │ (Selenium) │ │  (ChromaDB)  │──│────▶│   ChromaDB      │
                        │  └────────────┘ └─────────────┘  │     │ (Vector Store)  │
                        └──────────────────────────────────┘     └─────────────────┘
                                    │                │
                                    ▼                ▼
                           ┌──────────────┐  ┌──────────────────┐
                           │  LM Studio   │  │ sentence-        │
                           │  / OpenAI    │  │ transformers     │
                           └──────────────┘  └──────────────────┘
```

## Tech Stack

| Layer       | Technology                           |
|-------------|--------------------------------------|
| Frontend    | React.js, Tailwind CSS, Axios        |
| Backend     | Django REST Framework, Python 3.11+  |
| Database    | MySQL (metadata), ChromaDB (vectors) |
| Scraping    | Selenium, webdriver-manager          |
| Embeddings  | sentence-transformers (MiniLM-L6)    |
| LLM         | LM Studio (local) / OpenAI API      |

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env       # Edit with your settings

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start server
python manage.py runserver
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

### 3. Usage

1. Open **http://localhost:5173** in your browser
2. Click **"Scrape Books"** to collect book data from books.toscrape.com
3. Browse the **Library** tab to see scraped books with AI summaries
4. Switch to **Ask AI** tab to query the book collection using natural language

## API Endpoints

| Method | Endpoint       | Description                              |
|--------|----------------|------------------------------------------|
| GET    | `/api/books/`  | List all books (paginated, searchable)   |
| POST   | `/api/ask/`    | Ask a question via RAG pipeline          |
| POST   | `/api/scrape/` | Trigger web scraper                      |

### Example: Ask a Question

```bash
curl -X POST http://localhost:8000/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "What fantasy books do you have?"}'
```

Response:
```json
{
  "answer": "Based on the book collection...",
  "sources": [
    {"title": "Book Title", "chunk": "Relevant excerpt..."}
  ],
  "latency_ms": 1234.56
}
```

## Environment Variables

| Variable          | Default                    | Description                        |
|-------------------|----------------------------|------------------------------------|
| `DJANGO_SECRET_KEY` | `insecure-dev-key`       | Django secret key                  |
| `DB_NAME`         | `book_assistant`           | MySQL database name                |
| `DB_USER`         | `root`                     | MySQL username                     |
| `DB_PASSWORD`     | (empty)                    | MySQL password                     |
| `LLM_PROVIDER`    | `lmstudio`                 | `lmstudio` or `openai`            |
| `LLM_API_BASE`    | `http://localhost:1234/v1` | LLM API endpoint                   |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2`        | sentence-transformers model name   |
| `CHROMA_PERSIST_DIR` | `./chroma_db`           | ChromaDB storage directory         |

## Project Structure

```
Book Assistant/
├── backend/
│   ├── config/          # Django settings, URLs, WSGI
│   ├── books/           # Book model, serializers, views
│   ├── scraper/         # Selenium scraper + LLM service
│   ├── rag/             # Chunker, embeddings, vector store, pipeline
│   ├── manage.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/  # Navbar, BookCard, BookGrid, QAInterface
    │   ├── api/         # Axios client
    │   ├── App.jsx
    │   └── index.css    # Tailwind + custom styles
    ├── tailwind.config.js
    └── package.json
```

## License

MIT
