# Web Scraper

A fast, concurrent web scraper built in Python.This was a guided project on [boot.dev](https://www.boot.dev/).

## Features

- ⚡ Concurrent scraping with configurable concurrency limits
- 📄 Page limit control to bound crawl scope
- 💾 Results saved to a structured JSON report
- 🚀 Powered by [`uv`](https://github.com/astral-sh/uv) for fast dependency management

## Prerequisites

- [Python 3.9+](https://www.python.org/)
- [`uv`](https://github.com/astral-sh/uv) installed

Install `uv` if you haven't already:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Installation

Clone the repository:

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

`uv` will automatically handle dependencies on the first run.

## Usage

Run the scraper with:

```bash
uv run main.py <max_concurrency> <max_pages>
```

### Arguments

| Argument          | Description                                             |
| ----------------- | ------------------------------------------------------- |
| `max_concurrency` | Maximum number of pages to scrape concurrently          |
| `max_pages`       | Maximum total number of pages to scrape before stopping |

### Example

Scrape up to 100 pages with 10 concurrent workers:

```bash
uv run main.py 10 100
```

## Output

Results are saved to **`report.json`** in the root directory after the scrape completes. Each run overwrites the previous report, so rename or move the file if you want to preserve past results.

```text
<repo-root>/
├── main.py
└── report.json   ← generated after each run
```

### Format

The report is a JSON array of objects. Each object maps a **normalized page key** (domain + path) to the data scraped from that page:

```json
[
  {
    "learnwebscraping.dev/practice/ecommerce/products/ashenfang-longsword-fan-1001": {
      "url": "https://learnwebscraping.dev/practice/ecommerce/products/ashenfang-longsword-fan-1001/",
      "heading": "Ashenfang Longsword",
      "first_paragraph": "A balanced battlefield blade with a smoldering fuller and leather-wrapped grip.",
      "outgoing_links": [
        "https://learnwebscraping.dev/practice/ecommerce/",
        "https://learnwebscraping.dev/practice/ecommerce/categories/",
        "https://learnwebscraping.dev/practice/ecommerce/categories/longswords/"
      ],
      "image_urls": [
        "https://learnwebscraping.dev/images/catalog/longswords.svg"
      ]
    }
  }
]
```

### Fields

| Field             | Type       | Description                                          |
| ----------------- | ---------- | ---------------------------------------------------- |
| _(key)_           | `string`   | Normalized page identifier (domain + path)           |
| `url`             | `string`   | Full canonical URL of the scraped page               |
| `heading`         | `string`   | The primary heading extracted from the page          |
| `first_paragraph` | `string`   | The first paragraph of body text                     |
| `outgoing_links`  | `string[]` | All outbound links found on the page                 |
| `image_urls`      | `string[]` | All image URLs found on the page                     |

## How It Works

The scraper starts from a seed URL and crawls linked pages concurrently. The `max_concurrency` argument throttles how many requests run in parallel (protecting both your machine and the target server), while `max_pages` caps the total number of pages visited so crawls stay bounded. For each page it extracts the heading, first paragraph, outgoing links, and image URLs, then writes everything to `report.json`.


---
