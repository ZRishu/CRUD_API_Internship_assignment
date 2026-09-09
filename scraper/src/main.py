"""Discover the first three catalogue pages and their book URLs."""

from pathlib import Path
from time import sleep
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


def discover_books() -> tuple[list[str], int, int]:
    current_url = TARGET_URL
    discovered_urls: list[str] = []
    catalogue_pages = 0

    for page_number in range(1, 4):
        html, _ = load_catalogue_page(current_url, page_number)
        soup = BeautifulSoup(html, "html.parser")
        catalogue_pages += 1

        for link in soup.select("article.product_pod h3 a[href]"):
            discovered_urls.append(urljoin(current_url, link["href"]))

        next_link = soup.select_one("li.next a[href]")
        if next_link is None:
            break
        current_url = urljoin(current_url, next_link["href"])

    unique_urls = list(dict.fromkeys(discovered_urls))
    return unique_urls, len(discovered_urls), catalogue_pages


def main() -> None:
    unique_urls, discovered, catalogue_pages = discover_books()
    print(
        f"catalogue_pages={catalogue_pages} "
        f"discovered={discovered} unique_urls={len(unique_urls)}"
    )


if __name__ == "__main__":
    main()
