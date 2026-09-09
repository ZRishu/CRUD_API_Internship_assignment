"""Discover catalogue books and extract provenance-rich raw records."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from time import sleep
from typing import Any, cast
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urljoin

from bs4 import BeautifulSoup

TARGET_URL = "https://books.toscrape.com/"
USER_AGENT = (
    "FlyRankInternshipA9/1.0 "
    "(+https://github.com/LibreTurtle/CRUD_API_Internship_assignment)"
)
REQUEST_TIMEOUT_SECONDS = 10
CACHE_DIR = Path(__file__).parent.parent / "cache"
MIN_REQUEST_DELAY_SECONDS = 0.5


def load_catalogue_page(page_url: str, page_number: int) -> tuple[str, bool]:
    cache_path = CACHE_DIR / f"catalogue-page-{page_number}.html"
    if cache_path.exists():
        print(f"CACHE HIT page={page_number} ({cache_path.stat().st_size} bytes)")
        return cache_path.read_text(encoding="utf-8"), False

    sleep(MIN_REQUEST_DELAY_SECONDS)

    request = Request(page_url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            status_code = response.status
            body = response.read()
    except HTTPError as error:
        raise RuntimeError(f"Fetch failed with HTTP {error.code}") from error
    except URLError as error:
        raise RuntimeError(f"Fetch failed: {error.reason}") from error

    if status_code != 200:
        raise RuntimeError(f"Fetch failed with HTTP {status_code}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path.write_bytes(body)
    print(f"FETCH page={page_number} ({len(body)} bytes)")
    return body.decode("utf-8"), True


def discover_books() -> tuple[list[tuple[str, str]], int, int]:
    current_url = TARGET_URL
    discovered_urls: list[str] = []
    source_pages: dict[str, str] = {}
    catalogue_pages = 0

    for page_number in range(1, 4):
        html, _ = load_catalogue_page(current_url, page_number)
        soup = BeautifulSoup(html, "html.parser")
        catalogue_pages += 1

        for link in soup.select("article.product_pod h3 a[href]"):
            href = cast(str, link.get("href"))
            book_url = urljoin(current_url, href)
            discovered_urls.append(book_url)
            source_pages.setdefault(book_url, current_url)

        next_link = soup.select_one("li.next a[href]")
        if next_link is None:
            break
        next_href = cast(str, next_link.get("href"))
        current_url = urljoin(current_url, next_href)

    unique_books = [(url, source_pages[url]) for url in source_pages]
    return unique_books, len(discovered_urls), catalogue_pages


def detail_cache_path(book_url: str) -> Path:
    digest = hashlib.sha256(book_url.encode("utf-8")).hexdigest()[:16]
    return CACHE_DIR / "details" / f"{digest}.html"


def load_detail_page(book_url: str) -> tuple[str, datetime]:
    cache_path = detail_cache_path(book_url)
    if cache_path.exists():
        fetched_at = datetime.fromtimestamp(
            cache_path.stat().st_mtime, tz=timezone.utc
        )
        return cache_path.read_text(encoding="utf-8"), fetched_at

    sleep(MIN_REQUEST_DELAY_SECONDS)
    request = Request(book_url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            status_code = response.status
            body = response.read()
    except HTTPError as error:
        raise RuntimeError(f"Fetch failed with HTTP {error.code}: {book_url}") from error
    except URLError as error:
        raise RuntimeError(f"Fetch failed: {error.reason}: {book_url}") from error

    if status_code != 200:
        raise RuntimeError(f"Fetch failed with HTTP {status_code}: {book_url}")

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_bytes(body)
    return body.decode("utf-8"), datetime.now(timezone.utc)


def text_or_none(element: Any) -> str | None:
    if element is None:
        return None
    return element.get_text(" ", strip=True)


def extract_raw_record(
    html: str,
    book_url: str,
    source_page: str,
    fetched_at: datetime,
) -> dict[str, str | None]:
    soup = BeautifulSoup(html, "html.parser")
    product_page = soup.select_one("article.product_page")
    if product_page is None:
        raise ValueError(f"Product area missing: {book_url}")

    product_main = product_page.select_one("div.product_main")
    if product_main is None:
        raise ValueError(f"Product details missing: {book_url}")

    rating = product_main.select_one("p.star-rating")
    rating_text = None
    if rating is not None:
        class_names = cast(list[str], rating.get("class") or [])
        rating_text = next(
            (class_name for class_name in class_names if class_name != "star-rating"),
            None,
        )

    description_heading = product_page.select_one("#product_description")
    description = None
    if description_heading is not None:
        description = text_or_none(description_heading.find_next_sibling("p"))

    return {
        "title": text_or_none(product_main.select_one("h1")),
        "product_url": book_url,
        "price_text": text_or_none(product_main.select_one(".price_color")),
        "availability_text": text_or_none(product_main.select_one(".availability")),
        "rating_text": rating_text,
        "description": description,
        "source_page": source_page,
        "fetched_at": fetched_at.isoformat().replace("+00:00", "Z"),
    }


def main() -> None:
    unique_books, discovered, catalogue_pages = discover_books()
    print(
        f"catalogue_pages={catalogue_pages} "
        f"discovered={discovered} unique_urls={len(unique_books)}"
    )

    records = []
    for book_url, source_page in unique_books:
        html, fetched_at = load_detail_page(book_url)
        records.append(extract_raw_record(html, book_url, source_page, fetched_at))

    if records:
        print(json.dumps(records[0], indent=2, ensure_ascii=False))
    print(f"detail_pages={len(records)}")


if __name__ == "__main__":
    main()
