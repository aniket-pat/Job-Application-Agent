import requests
from bs4 import BeautifulSoup
from typing import List
from urllib.parse import urlencode, urljoin
from .base import Adapter, Job


class HtmlScrapeAdapter(Adapter):
    """Generic adapter for career sites that render jobs as server-side HTML."""

    def fetch_jobs(self, keywords: List[str]) -> List[Job]:
        cfg = self.config
        url = cfg["url"]
        selectors = cfg.get("selectors", {})

        params = dict(cfg.get("query_params", {}))
        if keywords and cfg.get("keyword_param"):
            params[cfg["keyword_param"]] = " ".join(keywords)

        full_url = f"{url}?{urlencode(params)}" if params else url

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        }

        response = requests.get(full_url, headers=headers, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        cards = soup.select(selectors.get("job_card", ""))

        jobs = []
        base_url = cfg.get("base_url", "")
        for card in cards:
            title_el = card.select_one(selectors.get("title", ""))
            location_el = card.select_one(selectors.get("location", ""))
            team_el = card.select_one(selectors.get("team", ""))
            link_el = card.select_one(selectors.get("link", selectors.get("title", "")))

            title = title_el.get_text(strip=True) if title_el else ""
            location = location_el.get_text(strip=True) if location_el else ""
            team = team_el.get_text(strip=True) if team_el else ""

            href = link_el.get("href", "") if link_el else ""
            job_url = urljoin(base_url, href) if href else full_url

            if title:
                jobs.append(Job(
                    title=title,
                    company=self.company,
                    location=location,
                    url=job_url,
                    team=team,
                ))

        return jobs
