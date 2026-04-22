"""CLI entrypoint for the Job Market Tracker application."""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from job_market_tracker.config import (
    DEFAULT_BASE_URL,
    DEFAULT_DB_PATH,
    DEFAULT_LIMIT,
    DEFAULT_QUERY,
    DEFAULT_TIMEOUT_SECONDS,
)
from job_market_tracker.database import (
    get_connection,
    get_jobs_by_category,
    get_top_cities,
    get_top_companies,
    get_total_jobs,
    initialize_database,
    list_jobs,
)
from job_market_tracker.fetcher import FetchError
from job_market_tracker.services import fetch_and_store_jobs

console = Console()


@click.group()
def cli() -> None:
    """Run job market tracker commands."""


@cli.command()
@click.option("--db-path", default=str(DEFAULT_DB_PATH), show_default=True, type=click.Path())
@click.option("--base-url", default=DEFAULT_BASE_URL, show_default=True)
@click.option("--query", default=DEFAULT_QUERY, show_default=True)
@click.option("--limit", default=DEFAULT_LIMIT, show_default=True, type=int)
@click.option("--timeout", default=DEFAULT_TIMEOUT_SECONDS, show_default=True, type=int)
def fetch(db_path: str, base_url: str, query: str, limit: int, timeout: int) -> None:
    """Fetch fresh jobs and save only new entries in SQLite."""
    conn = get_connection(Path(db_path))
    try:
        fetched, inserted = fetch_and_store_jobs(
            conn=conn, base_url=base_url, query=query, limit=limit, timeout=timeout
        )
    except FetchError as exc:
        raise click.ClickException(str(exc)) from exc
    finally:
        conn.close()
    console.print(
        Panel.fit(
            f"Fetched: [bold]{fetched}[/bold]\nInserted: [bold green]{inserted}[/bold green]",
            title="Fetch result",
        )
    )


@cli.command()
@click.option("--db-path", default=str(DEFAULT_DB_PATH), show_default=True, type=click.Path())
@click.option("--top", default=5, show_default=True, type=int)
def stats(db_path: str, top: int) -> None:
    """Show a rich dashboard with market statistics."""
    conn = get_connection(Path(db_path))
    initialize_database(conn)
    total = get_total_jobs(conn)
    cities = get_top_cities(conn, limit=top)
    companies = get_top_companies(conn, limit=top)
    categories = get_jobs_by_category(conn)
    conn.close()

    console.print(Panel.fit(f"[bold cyan]{total}[/bold cyan] jobs stored", title="Total"))

    cities_table = Table(title="Top Cities")
    cities_table.add_column("City")
    cities_table.add_column("Jobs", justify="right")
    for row in cities:
        cities_table.add_row(row["city"], str(row["total"]))

    companies_table = Table(title="Top Companies")
    companies_table.add_column("Company")
    companies_table.add_column("Jobs", justify="right")
    for row in companies:
        companies_table.add_row(row["company"], str(row["total"]))

    category_table = Table(title="Jobs by Category")
    category_table.add_column("Category")
    category_table.add_column("Jobs", justify="right")
    for row in categories:
        category_table.add_row(row["category"], str(row["total"]))

    console.print(cities_table)
    console.print(companies_table)
    console.print(category_table)


@cli.command(name="list")
@click.option("--db-path", default=str(DEFAULT_DB_PATH), show_default=True, type=click.Path())
@click.option("--city", default=None, help="Filter by city (case-insensitive).")
@click.option("--keyword", default=None, help="Filter by keyword in title/company.")
@click.option("--limit", default=20, show_default=True, type=int)
def list_command(db_path: str, city: str | None, keyword: str | None, limit: int) -> None:
    """List jobs with optional city and keyword filters."""
    conn = get_connection(Path(db_path))
    initialize_database(conn)
    rows = list_jobs(conn=conn, city=city, keyword=keyword, limit=limit)
    conn.close()

    table = Table(title="Job Listings")
    table.add_column("Title", overflow="fold")
    table.add_column("Company")
    table.add_column("City")
    table.add_column("Category")
    table.add_column("URL", overflow="fold")

    for row in rows:
        table.add_row(row["title"], row["company"], row["city"], row["category"], row["url"])

    console.print(table)


if __name__ == "__main__":
    cli()
