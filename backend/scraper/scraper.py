"""
Selenium-based web scraper for books.toscrape.com.

Collects book data including title, price, rating, description,
and cover image URL. Runs in headless Chrome mode.
"""
import logging
import time
from typing import Optional

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    WebDriverException,
)

try:
    from webdriver_manager.chrome import ChromeDriverManager
except ImportError:
    ChromeDriverManager = None

logger = logging.getLogger(__name__)

# Mapping from CSS class to numeric rating
RATING_MAP = {
    "one": 1.0,
    "two": 2.0,
    "three": 3.0,
    "four": 4.0,
    "five": 5.0,
}

BASE_URL = "https://books.toscrape.com"


def _create_driver() -> webdriver.Chrome:
    """Create a headless Chrome WebDriver instance."""
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    if ChromeDriverManager:
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=chrome_options)
    return webdriver.Chrome(options=chrome_options)


def _extract_rating(article) -> float:
    """Extract numeric rating from a book article element."""
    try:
        star_element = article.find_element(By.CSS_SELECTOR, "p.star-rating")
        classes = star_element.get_attribute("class").lower().split()
        for cls in classes:
            if cls in RATING_MAP:
                return RATING_MAP[cls]
    except NoSuchElementException:
        pass
    return 0.0


def _extract_book_detail(driver: webdriver.Chrome, detail_url: str) -> dict:
    """Navigate to a book's detail page and extract description."""
    result = {"description": "", "image_url": ""}
    try:
        driver.get(detail_url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article.product_page"))
        )

        # Extract description
        try:
            desc_element = driver.find_element(
                By.CSS_SELECTOR, "#product_description ~ p"
            )
            result["description"] = desc_element.text.strip()
        except NoSuchElementException:
            logger.debug("No description found for %s", detail_url)

        # Extract full-size image
        try:
            img = driver.find_element(By.CSS_SELECTOR, ".item.active img")
            src = img.get_attribute("src")
            if src:
                result["image_url"] = src
        except NoSuchElementException:
            pass

    except TimeoutException:
        logger.warning("Timeout loading detail page: %s", detail_url)
    except WebDriverException as exc:
        logger.error("WebDriver error on detail page %s: %s", detail_url, exc)

    return result


def scrape_books(max_pages: int = 2) -> list[dict]:
    """
    Scrape books from books.toscrape.com.

    Args:
        max_pages: Maximum number of catalogue pages to scrape.

    Returns:
        List of dicts with keys: title, price, rating, description, image_url.
    """
    driver = _create_driver()
    books = []

    try:
        current_url = f"{BASE_URL}/catalogue/page-1.html"

        for page_num in range(1, max_pages + 1):
            logger.info("Scraping page %d: %s", page_num, current_url)
            driver.get(current_url)

            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "article.product_pod"))
            )

            articles = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
            logger.info("Found %d books on page %d.", len(articles), page_num)

            # Collect basic info from listing page
            page_books = []
            for article in articles:
                try:
                    # Title
                    title_el = article.find_element(By.CSS_SELECTOR, "h3 a")
                    title = title_el.get_attribute("title") or title_el.text
                    detail_href = title_el.get_attribute("href")

                    # Price
                    price_text = article.find_element(
                        By.CSS_SELECTOR, ".price_color"
                    ).text
                    price = float(price_text.replace("£", "").replace("Â", "").strip())

                    # Rating
                    rating = _extract_rating(article)

                    page_books.append(
                        {
                            "title": title.strip(),
                            "price": price,
                            "rating": rating,
                            "detail_url": detail_href,
                        }
                    )
                except Exception as exc:
                    logger.warning("Error parsing book article: %s", exc)
                    continue

            # Visit each book's detail page for description
            for book_data in page_books:
                detail_url = book_data.pop("detail_url", "")
                if detail_url:
                    detail = _extract_book_detail(driver, detail_url)
                    book_data.update(detail)
                    time.sleep(0.3)  # polite delay

                books.append(book_data)

            # Navigate to next page
            try:
                driver.get(current_url)
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "article.product_pod")
                    )
                )
                next_btn = driver.find_element(By.CSS_SELECTOR, "li.next a")
                current_url = next_btn.get_attribute("href")
            except NoSuchElementException:
                logger.info("No more pages after page %d.", page_num)
                break

    except WebDriverException as exc:
        logger.exception("Fatal WebDriver error during scraping: %s", exc)
    finally:
        driver.quit()

    logger.info("Scraping complete. Total books collected: %d", len(books))
    return books
