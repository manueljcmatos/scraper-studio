"""Data models for ScraperStudio."""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional
from datetime import datetime


@dataclass
class ScrapingJob:
    """Represents a configured scraping job."""
    id: str
    name: str
    url: str
    selectors: List[Dict[str, Any]] = field(default_factory=list)
    schedule: Optional[str] = None          # cron expression, e.g. "0 */6 * * *"
    options: Dict[str, Any] = field(default_factory=dict)
    status: str = "idle"                    # idle | running | completed | failed
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    last_run: Optional[str] = None
    run_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ScrapingResult:
    """Represents the output of a single scraping run."""
    id: str
    job_id: str
    data: List[Dict[str, Any]] = field(default_factory=list)
    count: int = 0
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    duration_ms: int = 0
    pages_scraped: int = 1
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class SelectorDefinition:
    """A single field selector within a scraping job."""
    name: str
    selector: str
    type: str = "css"               # css | xpath
    attribute: str = "text"         # text | href | src | html | any attr name
    multiple: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Template:
    """Community scraping template."""
    id: str
    name: str
    description: str
    author: str
    url_pattern: str                # regex or glob for matching URLs
    selectors: List[Dict[str, Any]] = field(default_factory=list)
    options: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    stars: int = 0
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
