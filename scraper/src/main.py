"""Fetch and cache the first Books to Scrape catalogue page."""

from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TARGET_URL = "https://books.toscrape.com/"
USER_AGENT = (
    "FlyRankInternshipA9/1.0 "
    "(+https://github.com/LibreTurtle/CRUD_API_Internship_assignment)"
)
REQUEST_TIMEOUT_SECONDS = 10
CACHE_PATH = Path(__file__).parent.parent / "cache" / "catalogue-page-1.html"


def fetch_catalogue_page() -> None:
    if CACHE_PATH.exists():
        print(f"CACHE HIT {CACHE_PATH} ({CACHE_PATH.stat().st_size} bytes)")
        return

    request = Request(TARGET_URL, headers={"User-Agent": USER_AGENT})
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

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_bytes(body)
    print(f"FETCH {TARGET_URL} -> {CACHE_PATH} ({len(body)} bytes)")


def main() -> None:
    fetch_catalogue_page()


if __name__ == "__main__":
    main()
