"""HTTP client for collecting raw job listing pages."""

from __future__ import annotations

import requests


class FetchError(RuntimeError):
    """Raised when remote job data cannot be fetched."""


def fetch_jobs_page(url: str, timeout: int) -> str:
    """Fetch one search page and return its HTML body."""
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise FetchError(f"Could not fetch jobs from {url}: {exc}") from exc
    return response.text
