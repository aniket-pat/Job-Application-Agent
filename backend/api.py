#!/usr/bin/env python3
"""
FastAPI wrapper around pipeline.py.
Usage: uvicorn api:app --reload
"""

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from pipeline import load_companies, DEFAULT_KEYWORDS
from adapters import get_adapter
from adapters.base import Job

app = FastAPI(title="Job Application Pipeline API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/jobs")
def get_jobs(
    company: Optional[str] = Query(None, description="Filter by company name"),
    keywords: Optional[str] = Query(None, description="Comma-separated keywords"),
) -> List[dict]:
    kw_list = [k.strip() for k in keywords.split(",")] if keywords else DEFAULT_KEYWORDS
    companies = load_companies()

    results = []
    for cfg in companies:
        name = cfg.get("name", "")
        if cfg.get("type") == "todo":
            continue
        if company and name.lower() != company.lower():
            continue

        try:
            adapter = get_adapter(cfg)
            jobs: List[Job] = adapter.fetch_jobs(kw_list)
            for job in jobs:
                results.append({
                    "company": job.company,
                    "title": job.title,
                    "location": job.location,
                    "team": job.team,
                    "posted_on": job.posted_on,
                    "url": job.url,
                })
        except Exception as e:
            results.append({
                "company": name,
                "title": f"[ERROR: {e}]",
                "location": "",
                "team": "",
                "posted_on": "",
                "url": "",
            })

    return results
