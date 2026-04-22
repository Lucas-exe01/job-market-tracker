"""Domain models used by the job market tracker."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class JobPosting:
    """Represent one normalized job posting."""

    source_id: str
    title: str
    company: str
    city: str
    category: str
    url: str
    published_at: datetime | None = None
