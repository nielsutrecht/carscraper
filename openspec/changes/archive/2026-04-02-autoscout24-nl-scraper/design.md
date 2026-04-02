## Context

The project root acts as the `carscrape` package. `db.py` is at the root; scrapers live in `scrapers/`. A Playwright-based `scrapers/autoscout.py` already exists but cannot be invoked from a top-level entry point — `run.py` is missing.

The existing scraper drives Chromium via Playwright's synchronous API. It paginates through AutoScout24 search results (up to 20 pages per model), evaluates an inline JS snippet to extract listing card DOM data, then parses leaf text nodes into structured fields.

CLAUDE.md mentions `mcp__claude-in-chrome__*` tools for browser automation; the existing code uses Playwright instead. Playwright is the better fit for an automated script that runs unattended — `mcp__claude-in-chrome__*` requires an interactive MCP session.

## Goals / Non-Goals

**Goals:**
- Provide a `run.py` that can be executed with `python run.py` to scrape AutoScout24 and persist results
- Validate that `scrapers/autoscout.py` correctly extracts all DB fields (title, year, mileage, price, fuel, transmission, location, seller_type)
- Capture the `playwright` dependency so the project is reproducible

**Non-Goals:**
- Marktplaats or Gaspedaal scrapers (separate changes)
- HTML report generation (separate change)
- Async Playwright or headless-CI setup
- Scraping individual listing detail pages (card data only)

## Decisions

**Playwright over mcp__claude-in-chrome__***
AutoScout24 renders results client-side via React. Playwright gives full programmatic control with no interactive dependency. The MCP tools require a running Claude session and are designed for interactive use, not automated pipelines.

**Synchronous Playwright API**
The scraper already uses `playwright.sync_api`. Keeping it synchronous avoids adding async complexity for a sequential single-user script. All scrapers share one browser instance passed as a `Page` argument.

**Inline JS extraction (`_EXTRACT_JS`)**
AutoScout24's listing cards have no stable, semantic class names. Extracting all leaf text nodes from each `<article>` element and parsing them with regex is resilient to minor DOM restructuring. The alternative (CSS selector per field) would break more easily.

**run.py at project root**
`db.py` is already at the root. `run.py` follows the same convention: `python run.py` from the repo root is the natural invocation pattern. No package install step required.

## Risks / Trade-offs

**DOM changes break parsing** → Mitigation: the leaf-text approach is relatively resilient; add integration test against a saved page snapshot if breakage becomes frequent.

**AutoScout24 rate limiting / bot detection** → Mitigation: the scraper already adds a 1.5 s sleep between page loads; headless=False makes detection harder. Accept occasional failures.

**Playwright Chromium not installed** → Mitigation: document `playwright install chromium` in README; add to requirements.txt comment.

**20-page cap per model** → AutoScout24 hard-caps at page 20 (~400 results/model). Acceptable given the narrow filter criteria (V70/XC70, gasoline, NL only).
