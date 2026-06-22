import requests
from typing import List
from .base import Adapter, Job


class GreenhouseAdapter(Adapter):
    """
    Generic adapter for any company hosted on Greenhouse.
    Fetches all jobs from the public board API, then filters by keyword locally
    because Greenhouse v1 API has no server-side keyword search parameter.
    """

    def fetch_jobs(self, keywords: List[str]) -> List[Job]:
        cfg = self.config
        board = cfg["board"]

        url = f"https://api.greenhouse.io/v1/boards/{board}/jobs"
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Accept": "application/json",
        }

        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        raw_jobs = response.json().get("jobs", [])

        kw_lower = [k.lower() for k in keywords] if keywords else []

        jobs = []
        for item in raw_jobs:
            title = item.get("title", "")
            absolute_url = item.get("absolute_url", "")

            location_obj = item.get("location", {})
            location = location_obj.get("name", "") if isinstance(location_obj, dict) else ""

            departments = item.get("departments", [])
            team = departments[0].get("name", "") if departments else ""

            if kw_lower:
                searchable = f"{title} {team}".lower()
                if not any(kw in searchable for kw in kw_lower):
                    continue

            if title:
                jobs.append(Job(
                    title=title,
                    company=self.company,
                    location=location,
                    url=absolute_url,
                    team=team,
                ))

        return jobs
