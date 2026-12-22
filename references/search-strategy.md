# Search Strategy

This guide defines **where** to search for jobs, **how** to build effective queries, and **what raw data** to collect before normalization and deduplication.

Source priorities match `sources.priority_order` in [`config/preferences.yaml`](../config/preferences.yaml).

---

## 1. Source Priority Tiers

### Tier 1 — Official Company Career Pages & ATS Platforms (Highest Priority)
Always prefer direct, official listings because they are fresher, less likely to be expired, and link straight to the application form.
- Common ATS domains to search:
  - `site:apply.workable.com`
  - `site:boards.greenhouse.io`
  - `site:jobs.lever.co`
  - `site:jobs.ashbyhq.com`
  - Direct company `/careers` or `/jobs` pages (especially tech companies operating in Thessaloniki/Greece and EU remote-first employers)

### Tier 2 — Reliable Regional & Global Job Boards
Use job boards to widen coverage across startups, mid-size firms, and graduate programs.
- **Greece:** Kariera.gr, Skywalker.gr, Jobfind.gr
- **EU / Global:** Indeed, Glassdoor, Welcome to the Jungle, European tech job boards (e.g., EuroTechJobs, Wellfound where accessible)

### Tier 3 — LinkedIn (Supplementary)
Search publicly indexed LinkedIn job listings only when accessible.
- Never attempt to log in as the user, bypass login walls, evade anti-bot protections, or solve CAPTCHAs.
- When the same job appears on both LinkedIn and a company career page, keep the **Tier 1 official link** during deduplication.

---

## 2. Domain-Clustered Query Patterns

Combine **target domain** + **seniority** + **location/mode** + **freshness** (using search filters or recent-date terms for the last `freshness.max_age_days` days).

Run focused clusters instead of one vague query:

1. **AI / Machine Learning / Data**
   - `("junior" OR "graduate" OR "entry-level" OR "internship") ("AI" OR "Machine Learning" OR "Data") ("Thessaloniki" OR "Greece" remote)`
   - `site:apply.workable.com ("AI" OR "ML" OR "Data") ("Thessaloniki" OR "Greece") ("junior" OR "intern" OR "graduate")`
2. **Python / Backend**
   - `("junior" OR "graduate" OR "entry-level") ("Python" OR "Backend" OR "FastAPI" OR "Django") ("Thessaloniki" OR "Greece" remote)`
   - `site:boards.greenhouse.io ("Python" OR "Backend") ("Greece" OR "EU") ("junior" OR "graduate")`
3. **Java / Software Engineering**
   - `("junior" OR "graduate" OR "entry-level") ("Java" OR "Spring" OR "Software Engineer") ("Thessaloniki" OR "Greece" remote)`
   - `site:jobs.lever.co ("Software Engineer" OR "Java") ("Greece" OR "Europe") ("junior" OR "intern")`
4. **Full-stack**
   - `("junior" OR "graduate" OR "entry-level" OR "internship") ("Full-stack" OR "Full stack") ("Thessaloniki" OR "Greece" remote)`

When the user adds cities to `locations.additional` (e.g., `"Athens, Greece"`) or new fields to `fields.target`, expand the queries accordingly.

---

## 3. Required Raw Job Fields

For every candidate listing discovered, capture the following fields in a JSON list so the output plugs directly into `scripts/normalize_jobs.py` and `scripts/deduplicate_jobs.py`:

| Field | Description | Example |
| :--- | :--- | :--- |
| `title` | Exact job title from the posting | `"Junior Python Developer"` |
| `company` | Employer name | `"Example Tech"` |
| `location` | City/country or remote region | `"Thessaloniki, Greece"` |
| `work_mode` | `remote`, `hybrid`, `on-site`, or `unknown` | `"hybrid"` |
| `seniority` | `internship`, `graduate`, `junior`, `entry-level`, etc. | `"junior"` |
| `employment_type` | `full-time`, `internship`, `part-time`, etc. | `"full-time"` |
| `posted_date` | ISO date `YYYY-MM-DD` or `"unverified"` | `"2026-12-18"` |
| `source` | Source name or tier label | `"workable"` |
| `url` | Direct verified link to the posting | `"https://apply.workable.com/..."` |
| `description_summary` | Brief factual summary of stack, duties, and requirements | `"FastAPI, PostgreSQL, Docker; 0-1 yrs exp."` |

---

## 4. Anti-Hallucination & Safety Rules

- **Never invent listings, companies, salaries, dates, or URLs.** Every job in the report must come from a real page visited or returned by search tools in the current run.
- **Verify links and status:** Prefer the canonical application URL and skip closed/expired pages.
- **Respect site access boundaries:** If a source is blocked, gated by a login wall, or protected by a CAPTCHA/anti-bot check, skip it and note the limitation transparently in the report.

---

## 5. Execution Modes

- **Weekly Mode (scheduled):**
  - Search all 3 tiers broadly for the last `freshness.max_age_days` days (default: `30`).
  - Aim to collect enough raw listings to surface up to `report.max_jobs` (`15`) quality matches after filtering and deduplication.
- **On-Demand Mode (user-triggered):**
  - Follow the same priority tiers and filters, focusing on any extra constraints the user specifies in chat (e.g., `"only AI roles today"` or `"include Athens"`).
  - If the user overrides a preference in chat for a single run, apply the override without silently rewriting `config/preferences.yaml`.
