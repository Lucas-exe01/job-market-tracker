"""Shared pytest fixtures."""

import sqlite3

import pytest


@pytest.fixture()
def sqlite_connection():
    """Provide a fresh in-memory SQLite connection for each test."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
