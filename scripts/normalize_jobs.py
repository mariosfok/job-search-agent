"""Normalize raw job listings into a consistent 10-field JSON structure.

Uses only the Python standard library so this skill stays portable with zero installs.
"""

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

# Query parameters commonly used for ad/referral tracking (safe to strip from job URLs)
TRACKING_PARAMS = {
    "fbclid",
    "gclid",
    "ref",
    "trk",
    "trackingid",
    "source",
}

# Accepted date formats that will be converted into ISO format (YYYY-MM-DD)
DATE_FORMATS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
)

# URL hostname fragments mapped to clean source names
SOURCE_HINTS = (
    ("workable", "workable"),
    ("greenhouse", "greenhouse"),
    ("lever.co", "lever"),
    ("ashbyhq", "ashby"),
    ("smartrecruiters", "smartrecruiters"),
    ("kariera", "kariera"),
    ("skywalker", "skywalker"),
    ("jobfind", "jobfind"),
    ("indeed", "indeed"),
    ("glassdoor", "glassdoor"),
    ("welcometothejungle", "welcometothejungle"),
    ("linkedin", "linkedin"),
)


def clean_text(value: Any) -> str:
    """Convert any value to a trimmed string with single spaces."""
    if value is None:
        return ""
    # Replace newlines, tabs, and repeated spaces with one space
    return re.sub(r"\s+", " ", str(value)).strip()


def clean_url(url: str) -> str:
    """Remove tracking query params, URL fragments, and trailing slashes."""
    raw = clean_text(url)
    if not raw:
        return ""

    # Split the URL into parts: scheme, netloc (domain), path, params, query, fragment
    parsed = urlparse(raw)

    # Keep only query parameters that are NOT tracking parameters
    kept_params = [
        (key, val)
        for key, val in parse_qsl(parsed.query, keep_blank_values=False)
        if not key.lower().startswith("utm_") and key.lower() not in TRACKING_PARAMS
    ]

    # Rebuild the path without a trailing slash (except for the root "/")
    normalized_path = parsed.path.rstrip("/") or "/"
    normalized_query = urlencode(kept_params)

    # Reassemble URL with lowercase scheme/domain and no "#fragment"
    return urlunparse((
        parsed.scheme.lower(),
        parsed.netloc.lower(),
        normalized_path,
        parsed.params,
        normalized_query,
        "",
    ))


def normalize_work_mode(raw_mode: str, location: str = "", title: str = "") -> str:
    """Map work arrangement variants into remote, hybrid, on-site, or unknown."""
    combined = f"{raw_mode} {location} {title}".lower()

    # Check hybrid before remote/on-site because "hybrid remote" mentions both
    if "hybrid" in combined or "υβριδ" in combined:
        return "hybrid"
    if any(token in combined for token in ("remote", "wfh", "work from home", "τηλεργασία")):
        return "remote"
    if any(token in combined for token in ("on-site", "onsite", "on site", "in-office", "in office")):
        return "on-site"
    return "unknown"


def normalize_seniority(raw_seniority: str, title: str = "") -> str:
    """Map seniority labels or title keywords into a standard level."""
    combined = f"{raw_seniority} {title}".lower()

    # Check most specific / highest levels carefully so matching stays predictable
    seniority_rules = (
        ("internship", ("intern", "internship", "πρακτική")),
        ("graduate", ("graduate", "grad ", "new grad")),
        ("entry-level", ("entry-level", "entry level", "trainee", "associate")),
        ("junior", ("junior", "jr.", "jr ")),
        ("manager", ("manager", "head of", "director")),
        ("lead", ("lead", "staff", "principal", "architect")),
        ("senior", ("senior", "sr.", "sr ")),
        ("mid-level", ("mid-level", "mid level", "middle")),
    )

    for label, keywords in seniority_rules:
        if any(keyword in combined for keyword in keywords):
            return label
    return "unspecified"


def normalize_employment_type(raw_type: str, seniority: str = "") -> str:
    """Map contract type variants into a canonical employment type."""
    text = clean_text(raw_type).lower()

    if any(token in text for token in ("full-time", "full time", "ft", "πλήρης")):
        return "full-time"
    if any(token in text for token in ("part-time", "part time", "pt", "μερική")):
        return "part-time"
    if any(token in text for token in ("intern", "πρακτική")):
        return "internship"
    if any(token in text for token in ("freelance", "contract", "contractor")):
        return "freelance"
    if "volunteer" in text or "εθελοντ" in text:
        return "volunteer"

    # If the type is missing but seniority says internship, use internship as default
    if seniority == "internship":
        return "internship"
    return "unknown"


def normalize_date(raw_date: str) -> str:
    """Convert supported date strings to ISO YYYY-MM-DD, else return 'unverified'."""
    text = clean_text(raw_date)
    if not text or text.lower() in {"unknown", "unverified", "n/a", "none"}:
        return "unverified"

    # Handle ISO timestamps such as "2026-12-20T09:30:00Z" by taking the date part
    date_part = text.split("T", 1)[0].strip()

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(date_part, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return "unverified"


def normalize_source(raw_source: str, url: str) -> str:
    """Normalize explicit source text or infer the platform from the job URL."""
    source_text = clean_text(raw_source).lower()
    if source_text:
        return source_text

    hostname = urlparse(url).netloc.lower()
    for hint, label in SOURCE_HINTS:
        if hint in hostname:
            return label

    path = urlparse(url).path.lower()
    if "/careers" in path or "/jobs" in path:
        return "company_career_page"
    return "unknown"


def normalize_job(raw_job: dict[str, Any]) -> dict[str, str]:
    """Normalize a single raw job dictionary into the standard 10-field schema."""
    title = clean_text(raw_job.get("title"))
    company = clean_text(raw_job.get("company"))
    location = clean_text(raw_job.get("location"))
    url = clean_url(raw_job.get("url", ""))
    seniority = normalize_seniority(clean_text(raw_job.get("seniority")), title)

    return {
        "title": title,
        "company": company,
        "location": location,
        "work_mode": normalize_work_mode(clean_text(raw_job.get("work_mode")), location, title),
        "seniority": seniority,
        "employment_type": normalize_employment_type(clean_text(raw_job.get("employment_type")), seniority),
        "posted_date": normalize_date(clean_text(raw_job.get("posted_date"))),
        "source": normalize_source(clean_text(raw_job.get("source")), url),
        "url": url,
        "description_summary": clean_text(raw_job.get("description_summary")),
    }


def normalize_jobs(raw_jobs: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Normalize a list of raw job dictionaries."""
    return [normalize_job(job) for job in raw_jobs]


def main() -> int:
    """Parse CLI arguments, normalize the input JSON file, and write output JSON."""
    parser = argparse.ArgumentParser(description="Normalize raw job listings JSON.")
    parser.add_argument("input_file", help="Path to raw JSON file (list of job objects).")
    parser.add_argument("-o", "--output", help="Optional path for normalized JSON output.")
    args = parser.parse_args()

    input_path = Path(args.input_file)
    data = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        print("Error: input JSON must be a list of job objects.", file=sys.stderr)
        return 1

    normalized = normalize_jobs(data)
    formatted_json = json.dumps(normalized, indent=2, ensure_ascii=False)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(formatted_json + "\n", encoding="utf-8")
    else:
        print(formatted_json)

    # Send status logs to stderr so stdout stays pure JSON when piped
    print(f"Normalized {len(normalized)} jobs.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
