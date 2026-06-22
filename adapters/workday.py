import requests
from typing import List
from .base import Adapter, Job


class WorkdayAdapter(Adapter):
    """
    Generic adapter for any company hosted on Workday's careers platform.
    Endpoint pattern: https://{tenant}.{wd_instance}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs
    All Workday tenants share the same request/response contract.
    """

    def _search(self, url: str, headers: dict, search_text: str) -> List[dict]:
        body = {
            "appliedFacets": {},
            "limit": 20,
            "offset": 0,
            "searchText": search_text,
        }
        response = requests.post(url, json=body, headers=headers, timeout=15)
        response.raise_for_status()
        return response.json().get("jobPostings", [])

    def fetch_jobs(self, keywords: List[str]) -> List[Job]:
        cfg = self.config
        tenant = cfg["tenant"]
        wd_instance = cfg.get("wd_instance", "wd5")
        site = cfg["site"]

        api_url = f"https://{tenant}.{wd_instance}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs"
        base_url = f"https://{tenant}.{wd_instance}.myworkdayjobs.com/en-US/{site}"

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        # Workday's full-text search is AND-based, so joining all keywords returns nothing.
        # Search once per keyword and deduplicate by externalPath.
        search_terms = keywords if keywords else [""]
        seen_paths: set = set()
        jobs: List[Job] = []

        for term in search_terms:
            for item in self._search(api_url, headers, term):
                path = item.get("externalPath", "")
                if path in seen_paths:
                    continue
                seen_paths.add(path)

                title = item.get("title", "")
                location = item.get("locationsText", "")
                posted_on = item.get("postedOn", "")
                job_url = f"{base_url}{path}" if path else base_url

                if title:
                    jobs.append(Job(
                        title=title,
                        company=self.company,
                        location=location,
                        url=job_url,
                        posted_on=posted_on,
                    ))

        return jobs
