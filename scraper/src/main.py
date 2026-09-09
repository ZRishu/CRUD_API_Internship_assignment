"""Discover catalogue books and extract provenance-rich raw records."""

import hashlib
import json
import os
import re
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
from time import sleep
from typing import Any, cast
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from pydantic import BaseModel, ValidationError, field_validator

TARGET_URL = "https://books.toscrape.com/"
USER_AGENT = (
    "FlyRankInternshipA9/1.0 "
    "(+https://github.com/LibreTurtle/CRUD_API_Internship_assignment)"
)
REQUEST_TIMEOUT_SECONDS = 10
CACHE_DIR = Path(__file__).parent.parent / "cache"
OUTPUT_DIR = Path(__file__).parent.parent / "output"
MIN_REQUEST_DELAY_SECONDS = 0.5
RETRY_DELAY_SECONDS = 1.0


class PageFetchError(RuntimeError):
    pass


class BookRecord(BaseModel):
    title: str
    product_url: str
    price_text: str
    price_gbp: float
    availability_text: str
    rating_text: str
    description: str | None = None
    source_page: str
    fetched_at: str

    @field_validator("product_url", "source_page")
    @classmethod
    def require_https_url(cls, value: str) -> str:
        if not value.startswith("https://"):
            raise ValueError("URL must start with https://")
        return value


def fetch_remote_page(page_url: str) -> bytes:
    for attempt in range(2):
        request = Request(page_url, headers={"User-Agent": USER_AGENT})
        try:
            with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                status_code = response.status
                body = response.read()
        except HTTPError as error:
            if 500 <= error.code < 600 and attempt == 0:
                sleep(RETRY_DELAY_SECONDS)
                continue
            raise PageFetchError(f"HTTP {error.code}: {page_url}") from error
        except (TimeoutError, socket.timeout) as error:
            if attempt == 0:
                sleep(RETRY_DELAY_SECONDS)
                continue
            raise PageFetchError(f"Timeout: {page_url}") from error
        except URLError as error:
            reason = str(error.reason).lower()
            if "timed out" in reason and attempt == 0:
                sleep(RETRY_DELAY_SECONDS)
                continue
            raise PageFetchError(f"Fetch failed: {error.reason}: {page_url}") from error

        if status_code != 200:
            raise PageFetchError(f"HTTP {status_code}: {page_url}")
        return body

    raise PageFetchError(f"Fetch failed after retry: {page_url}")


def load_catalogue_page(
    page_url: str, page_number: int, stats: dict[str, int]
) -> tuple[str, bool]:
    cache_path = CACHE_DIR / f"catalogue-page-{page_number}.html"
    if cache_path.exists():
        stats["cache_hits"] += 1
        print(f"CACHE HIT page={page_number} ({cache_path.stat().st_size} bytes)")
        return cache_path.read_text(encoding="utf-8"), False

    sleep(MIN_REQUEST_DELAY_SECONDS)
    body = fetch_remote_page(page_url)

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path.write_bytes(body)
    stats["pages_fetched"] += 1
    print(f"FETCH page={page_number} ({len(body)} bytes)")
    return body.decode("utf-8"), True


def discover_books(stats: dict[str, int]) -> tuple[list[tuple[str, str]], int, int]:
    current_url = TARGET_URL
    discovered_urls: list[str] = []
    source_pages: dict[str, str] = {}
    catalogue_pages = 0

    for page_number in range(1, 4):
        html, _ = load_catalogue_page(current_url, page_number, stats)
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


def load_detail_page(
    book_url: str, stats: dict[str, int]
) -> tuple[str, datetime]:
    cache_path = detail_cache_path(book_url)
    if cache_path.exists():
        stats["cache_hits"] += 1
        fetched_at = datetime.fromtimestamp(
            cache_path.stat().st_mtime, tz=timezone.utc
        )
        return cache_path.read_text(encoding="utf-8"), fetched_at

    sleep(MIN_REQUEST_DELAY_SECONDS)
    body = fetch_remote_page(book_url)

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_bytes(body)
    stats["pages_fetched"] += 1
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


def normalize_record(raw_record: dict[str, str | None]) -> BookRecord:
    price_text = raw_record.get("price_text")
    if price_text is None:
        raise ValueError("price_text is missing")

    price_match = re.fullmatch(r"£\s*([0-9]+(?:\.[0-9]+)?)", price_text.strip())
    if price_match is None:
        raise ValueError(f"Invalid price_text: {price_text!r}")

    raw_data = cast(Any, raw_record)
    return BookRecord(
        **raw_data,
        price_gbp=float(price_match.group(1)),
    )


def store_records(raw_records: list[dict[str, str | None]]) -> tuple[int, int]:
    valid_records: list[BookRecord] = []
    errors: list[dict[str, object]] = []
    seen_urls: set[str] = set()

    for index, raw_record in enumerate(raw_records):
        product_url = raw_record.get("product_url")
        if product_url in seen_urls:
            continue
        if product_url is not None:
            seen_urls.add(product_url)

        try:
            valid_records.append(normalize_record(raw_record))
        except (ValueError, ValidationError) as error:
            errors.append({"index": index, "reason": str(error), "record": raw_record})

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "books.json").write_text(
        json.dumps(
            [record.model_dump(mode="json") for record in valid_records],
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    (OUTPUT_DIR / "errors.json").write_text(
        json.dumps(errors, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return len(valid_records), len(errors)


def main() -> None:
    started_at = datetime.now(timezone.utc)
    started_clock = time.monotonic()
    stats = {"pages_fetched": 0, "cache_hits": 0, "failed_pages": 0}
    unique_books, discovered, catalogue_pages = discover_books(stats)
    print(
        f"catalogue_pages={catalogue_pages} "
        f"discovered={discovered} unique_urls={len(unique_books)}"
    )

    if os.getenv("SCRAPER_INJECT_FAKE_FAILURE") == "1":
        unique_books.append(
            ("https://books.toscrape.com/catalogue/does-not-exist_9999/index.html", TARGET_URL)
        )

    records = []
    failed_pages: list[dict[str, str]] = []
    for book_url, source_page in unique_books:
        try:
            html, fetched_at = load_detail_page(book_url, stats)
            records.append(extract_raw_record(html, book_url, source_page, fetched_at))
        except (PageFetchError, ValueError) as error:
            stats["failed_pages"] += 1
            failed_pages.append({"url": book_url, "reason": str(error)})

    print(f"detail_pages={len(records)}")
    valid_count, error_count = store_records(records)
    print(f"valid_records={valid_count} invalid_records={error_count}")
    report = {
        "start_time": started_at.isoformat().replace("+00:00", "Z"),
        "duration_seconds": round(time.monotonic() - started_clock, 3),
        "pages_fetched": stats["pages_fetched"],
        "cache_hits": stats["cache_hits"],
        "valid_records": valid_count,
        "invalid_records": error_count,
        "failed_pages": stats["failed_pages"],
        "failures": failed_pages,
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "run-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
