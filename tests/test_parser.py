"""Tests for HTML parsing logic."""

from job_market_tracker.parser import parse_jobs_from_html


def test_parse_jobs_from_html_extracts_expected_fields() -> None:
    """Parser should normalize one card into a JobPosting."""
    html = """
    <section>
      <article class="job-result-card" data-job-id="abc-123">
        <h2>Ausbildung Fachinformatiker</h2>
        <div class="company">Tech GmbH</div>
        <div class="location">Berlin</div>
        <div class="category">Ausbildung</div>
        <time>2026-04-21</time>
        <a href="/jobs/abc-123">Details</a>
      </article>
    </section>
    """
    jobs = parse_jobs_from_html(html=html, base_url="https://www.arbeitsagentur.de")
    assert len(jobs) == 1
    assert jobs[0].source_id == "abc-123"
    assert jobs[0].title == "Ausbildung Fachinformatiker"
    assert jobs[0].company == "Tech GmbH"
    assert jobs[0].city == "Berlin"
    assert jobs[0].category == "Ausbildung"
    assert jobs[0].url == "https://www.arbeitsagentur.de/jobs/abc-123"


def test_parse_jobs_ignores_cards_without_title() -> None:
    """Parser should skip malformed cards that do not have a title."""
    html = """
    <article class="job-result-card" data-job-id="no-title">
      <div class="company">NoName</div>
      <a href="/jobs/x">Details</a>
    </article>
    """
    assert parse_jobs_from_html(html=html, base_url="https://example.com") == []
