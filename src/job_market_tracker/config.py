"""Configuration helpers for CLI options and defaults."""

from pathlib import Path

DEFAULT_BASE_URL = "https://www.arbeitsagentur.de/jobsuche/suche"
DEFAULT_QUERY = "informatik ausbildung"
DEFAULT_LIMIT = 50
DEFAULT_DB_PATH = Path("data/jobs.db")
DEFAULT_TIMEOUT_SECONDS = 20
