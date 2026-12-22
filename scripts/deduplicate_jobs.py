"""Remove duplicate job listings while keeping the highest-priority source link.

Uses only the Python standard library so this skill stays portable with zero installs.
"""

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

# Common legal suffixes stripped from company names so "Acme Tech" matches "Acme Tech Inc."
COMPANY_SUFFIXES = {"inc", "ltd", "llc", "gmbh", "sa", "corp", "co"}

# Placeholder values considered "missing" when merging two duplicate records
MISSING_VALUES = {"", "unknown", "unverified", "unspecified"}

# Source priority labels matching references/search-strategy.md
TIER_1_SOURCES = {
    "workable",
    "greenhouse",
    "lever",
    "ashby",
    "smartrecruiters",
    "company_career_page",
}
TIER_2_SOURCES = {
    "kariera",
    "skywalker",
    "jobfind",
    "indeed",
    "glassdoor",
    "welcometothejungle",
}


def canonical_key(text: str) -> str:
    """Lowercase text, strip punctuation and legal suffixes, and collapse spaces."""
    lowered = text.lower()
    # Replace anything that is not a letter, digit, or space with a space
    cleaned = re.sub(r"[^a-z0-9\s]", " ", lowered)
    tokens = [token for token in cleaned.split() if token not in COMPANY_SUFFIXES]
    return " ".join(tokens)


def source_priority(job: dict[str, Any]) -> int:
    """Rank job sources: Tier 1 official/ATS (3) > Tier 2 boards (2) > LinkedIn (1) > unknown (0)."""
    source = str(job.get("source", "")).lower()
    url = str(job.get("url", "")).lower()

    # Check explicit ATS platforms and official career-page label first
    if source in TIER_1_SOURCES or any(hint in url for hint in ("workable", "greenhouse", "lever.co", "ashbyhq")):
        return 3
    # Check Tier 2 job boards and Tier 3 LinkedIn BEFORE generic "/jobs" path matching
    if source in TIER_2_SOURCES or any(hint in url for hint in ("kariera", "skywalker", "jobfind", "indeed", "glassdoor", "welcometothejungle")):
        return 2
    if "linkedin" in source or "linkedin" in url:
        return 1
    # Any other domain with "/careers" or "/jobs" is treated as a company career page
    if "/careers" in url or "/jobs" in url:
        return 3
    return 0


def merge_records(primary: dict[str, Any], secondary: dict[str, Any]) -> dict[str, Any]:
    """Keep all filled values from primary and backfill missing fields from secondary."""
    merged = dict(primary)
    for key, secondary_value in secondary.items():
        primary_value = str(merged.get(key, "")).strip().lower()
        if primary_value in MISSING_VALUES and str(secondary_value).strip().lower() not in MISSING_VALUES:
            merged[key] = secondary_value
    return merged


def choose_better_record(existing: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    """Pick the stronger record by (source tier, verified date, summary length) and merge gaps."""
    def score_tuple(job: dict[str, Any]) -> tuple[int, int, int]:
        has_verified_date = 1 if str(job.get("posted_date", "")).lower() not in MISSING_VALUES else 0
        summary_length = len(str(job.get("description_summary", "")))
        return (source_priority(job), has_verified_date, summary_length)

    if score_tuple(candidate) > score_tuple(existing):
        return merge_records(candidate, existing)
    return merge_records(existing, candidate)


def deduplicate_jobs(jobs: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    """Deduplicate by URL first, then by canonical (company, title) pair."""
    unique_jobs: list[dict[str, Any]] = []
    index_by_url: dict[str, int] = {}
    index_by_company_title: dict[tuple[str, str], int] = {}
    duplicates_removed = 0

    for job in jobs:
        url = str(job.get("url", "")).strip()
        company_key = canonical_key(str(job.get("company", "")))
        title_key = canonical_key(str(job.get("title", "")))
        pair_key = (company_key, title_key) if company_key and title_key else None

        existing_index = None
        if url and url in index_by_url:
            existing_index = index_by_url[url]
        elif pair_key and pair_key in index_by_company_title:
            existing_index = index_by_company_title[pair_key]

        if existing_index is not None:
            # Duplicate found: keep the better record and merge any missing fields
            unique_jobs[existing_index] = choose_better_record(unique_jobs[existing_index], job)
            duplicates_removed += 1
        else:
            # New unique job: store it and record both lookup keys
            new_index = len(unique_jobs)
            unique_jobs.append(dict(job))
            existing_index = new_index

        if url:
            index_by_url[url] = existing_index
        if pair_key:
            index_by_company_title[pair_key] = existing_index

    return unique_jobs, duplicates_removed


def main() -> int:
    """Parse CLI arguments, deduplicate input jobs JSON, and write output JSON."""
    parser = argparse.ArgumentParser(description="Deduplicate normalized job listings JSON.")
    parser.add_argument("input_file", help="Path to normalized JSON file (list of job objects).")
    parser.add_argument("-o", "--output", help="Optional path for deduplicated JSON output.")
    args = parser.parse_args()

    input_path = Path(args.input_file)
    data = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        print("Error: input JSON must be a list of job objects.", file=sys.stderr)
        return 1

    unique_jobs, duplicates_removed = deduplicate_jobs(data)
    formatted_json = json.dumps(unique_jobs, indent=2, ensure_ascii=False)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(formatted_json + "\n", encoding="utf-8")
    else:
        print(formatted_json)

    # Send status logs to stderr so stdout stays pure JSON when piped
    print(f"Kept {len(unique_jobs)} unique jobs (removed {duplicates_removed} duplicates).", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
