---
name: job-search-agent
description: >-
  Discovers, normalizes, deduplicates, filters, and scores real job listings
  against a candidate's uploaded CV and preferences. Use this skill when the
  user uploads or shares a CV to find matching jobs, asks for a weekly or
  on-demand job discovery report, or wants open roles evaluated transparently
  with hard filters and a 100-point scoring rubric.
---

# Job Search Agent

Orchestrate a transparent, CV-first job discovery workflow. Keep all private files (`config/candidate.yaml`, `cv/`, `data/`, `reports/`) out of Git.

## Inputs & Prerequisites

- **Candidate Profile:** A CV uploaded/pasted in chat (PDF, DOCX, or text), or an existing local `config/candidate.yaml`.
- **Search Preferences:** [`config/preferences.yaml`](./config/preferences.yaml) (cities, work modes, seniority, fields, date window, thresholds).

## Workflow

Execute these steps in order:

1. **Load or Extract Candidate Profile (CV-First)**
   - Check whether the user provided a CV in the current chat or already has a local `config/candidate.yaml`.
   - If neither exists, **stop and ask the user to upload or paste their CV** before searching.
   - Extract the candidate's details following the schema in [`config/candidate.example.yaml`](./config/candidate.example.yaml).
   - Offer to save the extracted profile locally to `config/candidate.yaml` (gitignored) for future runs; never write personal data into `candidate.example.yaml`.

2. **Load Preferences & Execution Mode**
   - Read [`config/preferences.yaml`](./config/preferences.yaml).
   - Determine the run mode: `Weekly` (scheduled recurring run) or `On-Demand` (user-requested run).
   - Apply any temporary filters requested in chat (e.g., extra city or field) for this run only; do not edit `config/preferences.yaml` unless asked.

3. **Discover Real Listings**
   - Read [`references/search-strategy.md`](./references/search-strategy.md) and search in tier order: Tier 1 (official career pages & ATS) → Tier 2 (job boards) → Tier 3 (LinkedIn where publicly accessible).
   - Never fabricate listings, companies, salaries, dates, or URLs. Never bypass login walls, anti-bot gates, or CAPTCHAs; note skipped sources transparently.
   - Save collected raw listings (10-field JSON objects) to `data/raw_jobs.json` (gitignored).

4. **Normalize & Deduplicate**
   - Run the standard-library helper scripts (use `python3`, `python`, or `py` depending on the OS):
     - Normalize: `py scripts/normalize_jobs.py data/raw_jobs.json -o data/normalized_jobs.json` ([normalize_jobs.py](./scripts/normalize_jobs.py))
     - Deduplicate: `py scripts/deduplicate_jobs.py data/normalized_jobs.json -o data/deduplicated_jobs.json` ([deduplicate_jobs.py](./scripts/deduplicate_jobs.py))
   - Record the raw listing count and duplicate count reported on `stderr`.

5. **Apply Hard Filters (Before Scoring)**
   - Read [`references/matching-rules.md`](./references/matching-rules.md).
   - Evaluate every listing in `data/deduplicated_jobs.json` against all 7 hard filters.
   - Reject any failing listing immediately **without** calculating a score, and track rejection counts per tag (`stale_or_expired`, `seniority_mismatch`, `location_or_mode_mismatch`, `unpaid_or_excluded_compensation`, `employment_type_excluded`, `domain_mismatch`, `language_or_auth_mismatch`).

6. **Score & Rank Eligible Jobs**
   - Read [`references/scoring-system.md`](./references/scoring-system.md).
   - Score only listings that passed Step 5 using the 100-point rubric (`30 / 20 / 20 / 15 / 10 / 5`).
   - Group into tiers (`Excellent 85–100%`, `Good 75–84%`, `Potential 60–74%`; exclude `< 60%`), apply tie-breaking, and limit output to `report.max_jobs`.
   - For each kept job, include concrete CV-backed match reasons and honest gaps/watchouts.

7. **Generate & Validate Report**
   - Read [`templates/weekly-report.md`](./templates/weekly-report.md) and populate every section with verified data (omit empty tier sections).
   - Save the report to `reports/job-report-YYYY-MM-DD.md` (gitignored) when working in a local workspace, and present the summary directly to the user.

## Validation Checklist

Before returning the report, confirm:
- [ ] Every listed job and application URL comes from a verified source visited in this run.
- [ ] Zero jobs failing any hard filter appear in the ranked list.
- [ ] Per-criterion points sum exactly to each job's total score.
- [ ] No private CV, `config/candidate.yaml`, `data/`, or `reports/` files are staged in Git.

## Scheduling Note

- **On-Demand:** Trigger naturally in chat (e.g., *"Find matching jobs for my CV"*).
- **Weekly:** Schedule this skill once a week (e.g., using `/schedule` in Antigravity or a recurring cron/agent workflow) using the saved local `config/candidate.yaml` and `config/preferences.yaml`.
