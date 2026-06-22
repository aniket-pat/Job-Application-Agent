import requests
from typing import List, Any
from .base import Adapter, Job


def _get_nested(obj: Any, path: str) -> Any:
    """Walk a dot-separated path through dicts/lists."""
    for key in path.split("."):
        try:
            if isinstance(obj, list):
                obj = obj[int(key)]
            elif isinstance(obj, dict):
                obj = obj.get(key)
            else:
                return None
        except (IndexError, ValueError):
            return None
        if obj is None:
            return None
    return obj


class JsonApiAdapter(Adapter):
    """Generic adapter for career sites that expose a JSON search endpoint."""

    def fetch_jobs(self, keywords: List[str]) -> List[Job]:
        cfg = self.config
        url = cfg["url"]
        method = cfg.get("method", "GET").upper()
        field_map = cfg.get("field_map", {})
        jobs_path = cfg.get("jobs_path", "")

        headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
            **cfg.get("headers", {}),
        }

        params = dict(cfg.get("query_params", {}))
        body = dict(cfg.get("body", {}))

        if keywords:
            kw_str = " ".join(keywords)
            if cfg.get("keyword_param"):
                if method == "GET":
                    params[cfg["keyword_param"]] = kw_str
                else:
                    body[cfg["keyword_param"]] = kw_str

        if method == "GET":
            response = requests.get(url, params=params, headers=headers, timeout=15)
        else:
            response = requests.post(url, json=body, params=params, headers=headers, timeout=15)

        response.raise_for_status()
        data = response.json()

        raw_jobs = _get_nested(data, jobs_path) if jobs_path else data
        if not isinstance(raw_jobs, list):
            raw_jobs = []

        base_url = cfg.get("base_url", "")
        jobs = []
        for item in raw_jobs:
            title = _get_nested(item, field_map.get("title", "title")) or ""
            location = _get_nested(item, field_map.get("location", "location")) or ""
            team = _get_nested(item, field_map.get("team", "team")) or ""
            description = _get_nested(item, field_map.get("description", "description")) or ""
            posted_on = _get_nested(item, field_map.get("posted_on", "posted_on")) or ""

            href = _get_nested(item, field_map.get("url", "url")) or ""
            job_url = f"{base_url}{href}" if (base_url and href and not href.startswith("http")) else href

            if title:
                jobs.append(Job(
                    title=str(title),
                    company=self.company,
                    location=str(location),
                    url=job_url,
                    team=str(team),
                    description=str(description),
                    posted_on=str(posted_on),
                ))

        return jobs
