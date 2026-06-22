#!/usr/bin/env python3
"""
Job Application Pipeline — Phase 1: Fetch
Usage:
  python pipeline.py                     # run all confirmed companies
  python pipeline.py --company Apple     # run a single company by name
  python pipeline.py --keywords "devops" "platform" "sre"
"""

import argparse
import sys
import os
import yaml
from typing import List
from adapters import get_adapter
from adapters.base import Job

_HERE = os.path.dirname(os.path.abspath(__file__))

DEFAULT_KEYWORDS = ["devops", "platform", "infrastructure", "sre", "site reliability", "cloud"]


def load_companies(path: str = None) -> List[dict]:
    if path is None:
        path = os.path.join(_HERE, "companies.yaml")
    with open(path) as f:
        data = yaml.safe_load(f)
    return data.get("companies", [])


def print_jobs(jobs: List[Job], company: str) -> None:
    if not jobs:
        print(f"  [no results]")
        return
    for job in jobs:
        print(f"  • {job.title}")
        print(f"    Location : {job.location or 'N/A'}")
        print(f"    Team     : {job.team or 'N/A'}")
        print(f"    URL      : {job.url}")
        if job.posted_on:
            print(f"    Posted   : {job.posted_on}")
        print()


def run(company_filter: str = None, keywords: List[str] = None) -> None:
    companies = load_companies()
    keywords = keywords or DEFAULT_KEYWORDS

    for cfg in companies:
        name = cfg.get("name", "Unknown")
        status = cfg.get("status", "todo")
        adapter_type = cfg.get("type", "todo")

        if company_filter and name.lower() != company_filter.lower():
            continue

        if adapter_type == "todo":
            print(f"\n[SKIP] {name} — adapter type not yet verified ({cfg.get('notes', '')})")
            continue

        print(f"\n{'='*60}")
        print(f"Fetching: {name}  (adapter: {adapter_type}, status: {status})")
        print(f"Keywords : {', '.join(keywords)}")
        print(f"{'='*60}")

        try:
            adapter = get_adapter(cfg)
            jobs = adapter.fetch_jobs(keywords)
            print(f"Found {len(jobs)} job(s):\n")
            print_jobs(jobs, name)
        except Exception as e:
            print(f"  [ERROR] {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Job Application Pipeline")
    parser.add_argument("--company", help="Run only this company (by name)")
    parser.add_argument("--keywords", nargs="+", help="Keywords to search for")
    args = parser.parse_args()

    run(company_filter=args.company, keywords=args.keywords)
