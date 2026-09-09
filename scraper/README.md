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

## Stage 0 status

This stage creates the scraper boundary and records the target classification. Fetching, extraction, normalization, validation, storage, and reporting will be implemented and tested in later stages.

## Run

The entry file is currently a Stage 0 placeholder:

```bash
python src/main.py
```
