# Polite Books Scraper

## Target classification

- **Target:** Books to Scrape at `https://books.toscrape.com/`
- **Why this site:** `https://toscrape.com/` describes Books to Scrape as a fictional bookstore that wants to be scraped and as a safe place for beginners to learn web scraping.
- **Scope:** The scraper collects only the first three catalogue pages and their 60 book detail pages.
- **Data collected:** Book title, original price text, numeric GBP price, availability, rating, description, canonical product URL, source catalogue page, and fetch timestamp.
- **Why this is appropriate:** This is an explicitly provided practice sandbox, so the limited educational scrape is appropriate for this target.

### robots.txt observation

I requested `https://books.toscrape.com/robots.txt` once on 2026-09-09. It returned HTTP `404 Not Found` with an HTML 404 response, so **no robots file found**. A missing robots file is not permission to scrape other sites; this project is limited to the explicitly documented Books to Scrape sandbox.

I will not reuse this code on another site without checking its rules and terms first.

## Python lane

This implementation uses Python, `urllib` for polite HTTP requests, Beautiful Soup for HTML parsing, and Pydantic for record validation. Install the scraper dependencies with `scraper/requirements.txt`.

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

## One-command run

```bash
python -m pip install -r scraper/requirements.txt && python scraper/src/main.py
```

Run that command from the repository root. It creates or refreshes `scraper/output/books.json`, `scraper/output/errors.json`, and `scraper/output/run-report.json` in under five minutes when the cache is available.

The cached HTML under `scraper/cache/` is intentionally ignored and is not part of the sample evidence. The output JSON files are small, reusable evidence artifacts.

## Record schema

Each stored book has this shape:

```json
{
	"title": "string",
	"product_url": "https://...",
	"price_text": "£51.77",
	"price_gbp": 51.77,
	"availability_text": "In stock (22 available)",
	"rating_text": "Three",
	"description": "string or null",
	"source_page": "https://books.toscrape.com/",
	"fetched_at": "2026-09-09T17:37:13Z"
}
```

`product_url` is the canonical identity. Pydantic validation runs before a record is stored; invalid records go to `errors.json` and never enter `books.json`.

## Politeness rules

- Identifies itself as `FlyRankInternshipA9/1.0` with a repository link.
- Uses a 10-second request timeout.
- Waits at least 0.5 seconds before every uncached request.
- Caches catalogue and detail HTML, so reruns do not repeatedly contact the site.
- Accepts only HTTP 200 responses as successful pages.
- Retries a timeout or 5xx response once, but never retries 403 or 404.

This scraper does not need a browser: the data is already in the HTML the server sends, so a browser would only add cost.

## Honest limitation

The scraper depends on the current Books to Scrape HTML structure and public availability. If the site changes its markup, becomes unavailable, or introduces access controls, records may fail validation or the run may report failed pages instead of silently guessing.

## Ethics

Use an official API when one exists. Never bypass logins, paywalls, or blocks. Collect only the data you need, identify the client, cache responses, and respect the target site's rules and terms.

## Sample run report

This is a real cached run from `output/run-report.json`:

```json
{
	"start_time": "2026-09-09T17:40:01.641528Z",
	"duration_seconds": 0.517,
	"pages_fetched": 0,
	"cache_hits": 63,
	"valid_records": 60,
	"invalid_records": 0,
	"failed_pages": 0,
	"failures": []
}
```
