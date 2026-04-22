"""Tests for CLI behavior."""

from click.testing import CliRunner

from job_market_tracker.cli import cli


def test_fetch_command_inserts_new_records(monkeypatch, tmp_path) -> None:
    """Fetch command should display inserted job counts."""
    sample_html = """
    <article class="job-result-card" data-job-id="123">
      <h2>IT Ausbildung</h2>
      <div class="company">Company X</div>
      <div class="location">Berlin</div>
      <div class="category">Ausbildung</div>
      <a href="/jobs/123">Details</a>
    </article>
    """

    def fake_fetch_jobs_page(url: str, timeout: int) -> str:
        """Return static HTML to isolate CLI test from network."""
        return sample_html

    monkeypatch.setattr("job_market_tracker.services.fetch_jobs_page", fake_fetch_jobs_page)
    runner = CliRunner()
    db_path = tmp_path / "jobs.db"
    result = runner.invoke(cli, ["fetch", "--db-path", str(db_path), "--limit", "5"])
    assert result.exit_code == 0
    assert "Inserted: 1" in result.output


def test_list_command_renders_table(tmp_path) -> None:
    """List command should run even when database is empty."""
    runner = CliRunner()
    db_path = tmp_path / "jobs.db"
    result = runner.invoke(cli, ["list", "--db-path", str(db_path)])
    assert result.exit_code == 0
    assert "Job Listings" in result.output
