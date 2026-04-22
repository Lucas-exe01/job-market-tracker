# job-market-tracker

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-pytest-brightgreen)](https://docs.pytest.org/)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](./LICENSE)

CLI portfolio project that collects IT jobs and Ausbildung opportunities from Germany's employment portal, stores data in SQLite, and displays market insights in the terminal.

## Features

- `fetch`: collect job postings and store only new entries (deduplication enabled)
- `stats`: display dashboard with total jobs, top cities, top companies, and jobs by category
- `list`: list saved jobs with optional filters by city and keyword
- Configurable source URL, query, timeout, database path, and limits via CLI options

## Motivation (Deutsch)

Ich baue dieses Projekt als praxisnahes Portfolio fuer meine Bewerbung um eine Ausbildung im IT-Bereich in Deutschland.  
Der Fokus liegt auf sauberem Python-Code, testbarer CLI-Architektur und realen Arbeitsmarktdaten.

## Project Structure

`src/` application code  
`tests/` pytest suite  
`data/` local SQLite database  
`demo/` command examples and demo notes

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```bash
job-market-tracker fetch --query "ausbildung informatiker" --limit 50
job-market-tracker stats --top 5
job-market-tracker list --city Berlin --keyword python --limit 20
```

## Tests

```bash
pytest
```

## Demo

See `demo/cli-demo.md` for an example command flow.
