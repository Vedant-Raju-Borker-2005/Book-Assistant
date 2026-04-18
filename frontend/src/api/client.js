/**
 * API client for communicating with the Django backend.
 * Wraps Axios with a configured base URL and error handling.
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 2 minutes (RAG pipeline can be slow)
  headers: {
    'Content-Type': 'application/json',
  },
});

// ---------------------------------------------------------------------------
// Response Interceptor — Normalize errors
// ---------------------------------------------------------------------------
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.error ||
      error.response?.data?.detail ||
      error.message ||
      'An unexpected error occurred';
    console.error('[API Error]', message);
    return Promise.reject(new Error(message));
  }
);

// ---------------------------------------------------------------------------
// API Methods
// ---------------------------------------------------------------------------

/**
 * Fetch all books from the backend.
 * @param {string} [search] - Optional search query for title filtering.
 * @returns {Promise<Object>} Paginated list of books.
 */
export async function getBooks(search = '') {
  const params = {};
  if (search) params.search = search;
  const response = await apiClient.get('/books/', { params });
  return response.data;
}

/**
 * Ask a question via the RAG pipeline.
 * @param {string} question - The user's natural-language question.
 * @returns {Promise<Object>} Object with answer, sources, and latency_ms.
 */
export async function askQuestion(question) {
  const response = await apiClient.post('/ask/', { question });
  return response.data;
}

/**
 * Trigger the web scraper to collect book data.
 * @param {number} [pages=2] - Number of pages to scrape.
 * @returns {Promise<Object>} Scraping result summary.
 */
export async function triggerScrape(pages = 2) {
  const response = await apiClient.post('/scrape/', { pages });
  return response.data;
}

export default apiClient;
