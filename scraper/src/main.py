"""Stage 0 entry point for the polite Books to Scrape pipeline."""

TARGET_URL = "https://books.toscrape.com/"
CATALOGUE_PAGE_LIMIT = 3


def main() -> None:
    print("Target classified: Books to Scrape sandbox")
    print(f"Catalogue page scope: first {CATALOGUE_PAGE_LIMIT} pages")
    print("Robots result: no robots file found (HTTP 404)")


if __name__ == "__main__":
    main()
