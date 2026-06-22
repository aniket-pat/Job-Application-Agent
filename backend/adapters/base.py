from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from typing import List, Optional


@dataclass
class Job:
    title: str
    company: str
    location: str
    url: str
    description: str = ""
    team: str = ""
    posted_on: str = ""


class Adapter(ABC):
    def __init__(self, config: dict):
        self.config = config
        self.company = config.get("name", "")

    @abstractmethod
    def fetch_jobs(self, keywords: List[str]) -> List[Job]:
        """Fetch jobs matching the given keywords. Returns a list of Job objects."""
        ...
