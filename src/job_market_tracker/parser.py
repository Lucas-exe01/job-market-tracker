"""Parsers for transforming HTML into job domain objects."""

from __future__ import annotations

from datetime import datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from job_market_tracker.models import JobPosting


def parse_jobs_from_html(html: str, base_url: str) -> list[JobPosting]:
    """Parse a search result page into normalized job postings."""
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select("[data-job-id], article.job-result-card, .job-result")
    jobs: list[JobPosting] = []

    for card in cards:
        source_id = (
            card.get("data-job-id")
            or card.get("data-id")
            or _text(card.select_one(".job-id"))
            or ""
        ).strip()
        title = _text(card.select_one("h2, h3, .job-title"))
        company = _text(card.select_one(".company, .job-company"))
        city = _text(card.select_one(".location, .job-location"))
        category = _text(card.select_one(".category, .job-category")) or "unknown"
        link_tag = card.select_one("a[href]")
        job_url = urljoin(base_url, link_tag["href"]) if link_tag else base_url
        date_text = _text(card.select_one("time"))

        if not source_id and job_url:
            source_id = job_url
        if not title:
            continue

        jobs.append(
            JobPosting(
                source_id=source_id,
                title=title,
                company=company or "unknown",
                city=city or "unknown",
                category=category,
                url=job_url,
                published_at=_parse_datetime(date_text),
            )
        )
    return jobs


def _text(node: object) -> str:
    """Extract text from a BeautifulSoup node safely."""
    if node is None:
        return ""
    return str(node.get_text(" ", strip=True))


def _parse_datetime(raw_value: str) -> datetime | None:
    """Convert known date formats into datetime objects."""
    if not raw_value:
        return None
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(raw_value, fmt)
        except ValueError:
            continue
    return None
