"""Application use-cases combining fetch, parse, and persistence."""

from __future__ import annotations

from urllib.parse import urlencode

from job_market_tracker.database import initialize_database, insert_jobs
from job_market_tracker.fetcher import fetch_jobs_page
from job_market_tracker.parser import parse_jobs_from_html


def build_search_url(base_url: str, query: str, limit: int) -> str:
    """Create a search URL with query parameters."""
    params = {"was": query, "size": str(limit)}
    return f"{base_url}?{urlencode(params)}"


def fetch_and_store_jobs(
    conn, base_url: str, query: str, limit: int, timeout: int
) -> tuple[int, int]:
    """Fetch jobs from source, persist them, and return (fetched, inserted)."""
    initialize_database(conn)
    url = build_search_url(base_url=base_url, query=query, limit=limit)
    html = fetch_jobs_page(url=url, timeout=timeout)
    jobs = parse_jobs_from_html(html=html, base_url=base_url)
    inserted = insert_jobs(conn=conn, jobs=jobs)
    return len(jobs), inserted
