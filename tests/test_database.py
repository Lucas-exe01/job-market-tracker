"""Tests for database behavior and deduplication."""

from datetime import datetime

from job_market_tracker.database import (
    get_jobs_by_category,
    get_top_cities,
    get_total_jobs,
    initialize_database,
    insert_jobs,
    list_jobs,
)
from job_market_tracker.models import JobPosting


def test_insert_jobs_deduplicates_by_source_id_and_url(sqlite_connection) -> None:
    """Duplicate jobs should not be inserted twice."""
    initialize_database(sqlite_connection)
    job = JobPosting(
        source_id="1",
        title="Python Developer",
        company="Acme",
        city="Hamburg",
        category="IT",
        url="https://example.com/1",
        published_at=datetime(2026, 4, 20),
    )
    first = insert_jobs(sqlite_connection, [job])
    second = insert_jobs(sqlite_connection, [job])
    assert first == 1
    assert second == 0
    assert get_total_jobs(sqlite_connection) == 1


def test_stats_queries_return_expected_aggregates(sqlite_connection) -> None:
    """Stats queries should compute grouped counts correctly."""
    initialize_database(sqlite_connection)
    jobs = [
        JobPosting("1", "A", "CompA", "Berlin", "Ausbildung", "https://x/1"),
        JobPosting("2", "B", "CompA", "Berlin", "Ausbildung", "https://x/2"),
        JobPosting("3", "C", "CompB", "Munich", "Internship", "https://x/3"),
    ]
    insert_jobs(sqlite_connection, jobs)
    cities = get_top_cities(sqlite_connection, limit=5)
    categories = get_jobs_by_category(sqlite_connection)
    assert cities[0]["city"] == "Berlin"
    assert cities[0]["total"] == 2
    assert categories[0]["category"] == "Ausbildung"
    assert categories[0]["total"] == 2


def test_list_jobs_filters_city_and_keyword(sqlite_connection) -> None:
    """List query should apply city and keyword filters."""
    initialize_database(sqlite_connection)
    insert_jobs(
        sqlite_connection,
        [
            JobPosting("1", "Python Engineer", "A", "Berlin", "IT", "https://x/1"),
            JobPosting("2", "Data Analyst", "B", "Munich", "IT", "https://x/2"),
        ],
    )
    rows = list_jobs(sqlite_connection, city="berlin", keyword="python", limit=10)
    assert len(rows) == 1
    assert rows[0]["city"] == "Berlin"
