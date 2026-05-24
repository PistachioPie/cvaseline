# ADR-0002: JD Extraction via Jina AI Reader

## Status
Accepted

## Context
The tool needs to extract job description text from URLs across multiple job sites: LinkedIn, JobsDB, and company career pages. Direct scraping with `requests` + `BeautifulSoup` fails on JavaScript-rendered pages and is blocked by LinkedIn. Playwright with a login session violates LinkedIn's ToS and risks account bans. Paid scraping APIs (Proxycurl) conflict with the zero-cost goal.

## Decision
Use **Jina AI Reader** (`https://r.jina.ai/{url}`) as the primary extraction layer. It is a free public service that runs a headless browser and returns clean markdown text, handling JS-rendered pages including LinkedIn public job postings.

Fallback: if Jina Reader returns an empty or very short response (< 100 characters), display a text area for the user to paste the JD manually.

## Consequences
- Zero cost, one-line implementation (`requests.get("https://r.jina.ai/" + url)`).
- Handles LinkedIn public posts, JobsDB, and most company career pages.
- Does not handle LinkedIn posts behind login — manual paste fallback covers this.
- Introduces a dependency on an external free service; if Jina Reader goes down, the fallback keeps the app functional.
- Demonstrates awareness of JS-heavy scraping challenges — a talking point in interviews.
