"""SQLite persistence layer for job postings."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from job_market_tracker.models import JobPosting


def get_connection(db_path: Path) -> sqlite3.Connection:
    """Create a SQLite connection ensuring parent directories exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database(conn: sqlite3.Connection) -> None:
    """Create required tables and indexes if they do not exist."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id TEXT NOT NULL,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            city TEXT NOT NULL,
            category TEXT NOT NULL,
            url TEXT NOT NULL,
            published_at TEXT,
            fetched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(source_id, url)
        )
        """
    )
    conn.commit()


def insert_jobs(conn: sqlite3.Connection, jobs: list[JobPosting]) -> int:
    """Insert jobs and return count of newly stored records."""
    inserted = 0
    for job in jobs:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO jobs (
                source_id, title, company, city, category, url, published_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job.source_id,
                job.title,
                job.company,
                job.city,
                job.category,
                job.url,
                job.published_at.isoformat() if job.published_at else None,
            ),
        )
        inserted += 1 if cursor.rowcount == 1 else 0
    conn.commit()
    return inserted


def get_total_jobs(conn: sqlite3.Connection) -> int:
    """Return total amount of stored job postings."""
    row = conn.execute("SELECT COUNT(*) AS total FROM jobs").fetchone()
    return int(row["total"]) if row else 0


def get_top_cities(conn: sqlite3.Connection, limit: int = 5) -> list[sqlite3.Row]:
    """Return most frequent cities and their posting counts."""
    return conn.execute(
        """
        SELECT city, COUNT(*) AS total
        FROM jobs
        GROUP BY city
        ORDER BY total DESC, city ASC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()


def get_top_companies(conn: sqlite3.Connection, limit: int = 5) -> list[sqlite3.Row]:
    """Return most frequent companies and their posting counts."""
    return conn.execute(
        """
        SELECT company, COUNT(*) AS total
        FROM jobs
        GROUP BY company
        ORDER BY total DESC, company ASC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()


def get_jobs_by_category(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Return posting counts grouped by category."""
    return conn.execute(
        """
        SELECT category, COUNT(*) AS total
        FROM jobs
        GROUP BY category
        ORDER BY total DESC, category ASC
        """
    ).fetchall()


def list_jobs(
    conn: sqlite3.Connection, city: str | None, keyword: str | None, limit: int
) -> list[sqlite3.Row]:
    """Return filtered jobs according to optional city and keyword parameters."""
    query = """
        SELECT title, company, city, category, url, published_at, fetched_at
        FROM jobs
        WHERE 1=1
    """
    params: list[object] = []
    if city:
        query += " AND LOWER(city) LIKE LOWER(?)"
        params.append(f"%{city}%")
    if keyword:
        query += " AND (LOWER(title) LIKE LOWER(?) OR LOWER(company) LIKE LOWER(?))"
        params.extend([f"%{keyword}%", f"%{keyword}%"])
    query += " ORDER BY fetched_at DESC LIMIT ?"
    params.append(limit)
    return conn.execute(query, params).fetchall()
