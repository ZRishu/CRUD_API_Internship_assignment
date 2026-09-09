# Polite Books Scraper

## Target classification

- **Target:** Books to Scrape at `https://books.toscrape.com/`
- **Why this site:** `https://toscrape.com/` describes Books to Scrape as a fictional bookstore that wants to be scraped and as a safe place for beginners to learn web scraping.
- **Scope:** The later scraper will collect only the first three catalogue pages. This Stage 0 setup does not fetch catalogue or detail pages yet.
- **Data planned for collection:** Book title, price, availability, rating, product URL, and other fields defined by the later stages.
- **Why this is appropriate:** This is an explicitly provided practice sandbox, so the limited educational scrape is appropriate for this target.

### robots.txt observation

I requested `https://books.toscrape.com/robots.txt` once on 2026-09-09. It returned HTTP `404 Not Found` with an HTML 404 response, so **no robots file found**. A missing robots file is not permission to scrape other sites; this project is limited to the explicitly documented Books to Scrape sandbox.

I will not reuse this code on another site without checking its rules and terms first.

## Fetch, cache, and catalogue discovery

The first three catalogue pages are parsed with Beautiful Soup. The scraper collects each book link, resolves relative links with `urljoin`, follows each page's own `next` link, and removes duplicate URLs. Each page is cached as `cache/catalogue-page-N.html`.

Real requests use the identifying User-Agent, a 10-second timeout, and a 0.5-second delay. Cached pages never leave the computer.

Run the entry point twice:

```bash
python src/main.py
python src/main.py
```

The discovery checkpoint prints `catalogue_pages=3 discovered=60 unique_urls=60`. The first run fetches any missing pages; later runs report cache hits. Neither run prints the HTML body.

## Raw detail records

The scraper now follows every unique book URL and caches each detail page under `cache/details/`. It extracts the product title, price text, availability text, rating text, and description from the product area. Missing descriptions remain `null`. Every record also includes its absolute product URL, catalogue `source_page`, and UTC `fetched_at` timestamp.

The detail checkpoint prints one complete eight-key raw record and `detail_pages=60`.

## Normalize, validate, and store

Raw records are normalized into a Pydantic `BookRecord` schema. `price_text` is retained beside numeric `price_gbp`, and product/source URLs must start with `https://`. Valid records are written to `output/books.json`; rejected records and their reasons are written to `output/errors.json`.

The output files are rewritten from the unique canonical product URLs on every run, so running the scraper twice keeps exactly 60 records instead of appending duplicates.

## Failure handling and run reports

Each detail page is handled independently. Timeouts and `5xx` responses are retried once after a short pause; `403` and `404` responses are recorded as failures without retrying. The run always writes `output/run-report.json` with start time, duration, fetch/cache counts, valid and invalid record counts, and failed-page details.

To exercise the failure path without repeatedly contacting the real site, inject one made-up URL locally:

```bash
SCRAPER_INJECT_FAKE_FAILURE=1 python scraper/src/main.py
```

The run still keeps the 60 valid books and reports `failed_pages: 1`. Normal runs omit that environment variable.

## Run from the repository root

```bash
python scraper/src/main.py
```

Install scraper dependencies first:

```bash
python -m pip install -r scraper/requirements.txt
```
