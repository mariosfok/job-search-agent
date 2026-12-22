# Job Search Agent Skill

A portable **Agent Skill** that turns compatible AI coding agents (Antigravity, Claude Code, and any agent supporting the `SKILL.md` format) into a structured job search assistant.

Instead of maintaining a full web app, this repository defines clear instructions, matching rules, a transparent scoring system, and small standard-library Python helpers. Any user can attach their CV, optionally customize search preferences, and receive ranked job opportunities with direct application links and clear explanations.

## How It Works (Workflow)

1. **Candidate Profile (CV-first onboarding):** The user provides their CV (PDF, DOCX, or text). The agent extracts skills, projects, education, and experience level (optionally saving them locally to `config/candidate.yaml`).
2. **Discovery:** Searches all available sources, prioritizing official company career pages (e.g., Workable, Greenhouse, Lever) and reliable job boards, supplemented by LinkedIn where accessible.
3. **Normalize & Deduplicate:** Cleans raw job listings into a consistent structure and removes duplicate postings across sources using lightweight Python scripts.
4. **Hard Filters:** Eliminates non-matching listings *before* scoring (e.g., seniority mismatches, unpaid roles, expired listings, wrong location).
5. **Weighted Scoring:** Evaluates every remaining job against the candidate profile using a transparent 100% scoring rubric.
6. **Ranked Report:** Outputs a structured report (on-demand or weekly) grouped into Excellent, Good, and Potential matches with direct application links and explanations.

## Repository Structure

```text
job-search-agent/
│
├── SKILL.md                       # Main agent instructions & workflow (entry point)
├── README.md                      # Project overview, setup, and usage guide
├── .gitignore                     # Keeps private CVs, profiles, and reports out of Git
├── LICENSE                        # MIT License
│
├── config/
│   ├── candidate.example.yaml     # Schema template for a candidate profile extracted from a CV
│   └── preferences.yaml           # Search filters (locations, work mode, seniority, fields, date)
│
├── references/
│   ├── matching-rules.md          # Hard filters applied before scoring
│   ├── scoring-system.md          # Detailed 100% weighted scoring rubric
│   └── search-strategy.md         # Source priorities and search query guidelines
│
├── templates/
│   └── weekly-report.md           # Output template for weekly & on-demand reports
│
└── scripts/
    ├── normalize_jobs.py          # Standardizes raw job entries (Python standard library only)
    └── deduplicate_jobs.py        # Removes duplicate job listings across sources
```

## Installation

Place or clone this repository inside your agent's `skills/` directory:

- **Antigravity**
  - Project-level: `.agents/skills/job-search-agent/`
  - Global: `~/.gemini/config/skills/job-search-agent/`
- **Claude Code**
  - Project-level: `.claude/skills/job-search-agent/`
  - Global: `~/.claude/skills/job-search-agent/`

## Quick Start

1. **Provide your CV:** Attach or paste your CV (PDF, DOCX, or plain text) in the agent chat. The agent builds your profile based on `config/candidate.example.yaml` and can save it locally to `config/candidate.yaml`.
2. **Customize preferences (optional):** Edit `config/preferences.yaml` to add or change locations, work modes, seniority levels, target fields, or publication date window.
3. **Run the search:**
   - **On-demand:** Ask the agent to find matching jobs right now.
   - **Weekly:** Schedule the skill to run once a week (e.g., via `/schedule` in Antigravity or a cron workflow) to generate a recurring report.

## Scoring System

Hard filters are **always applied before scoring**, so a Senior role cannot score 70% and appear as a Junior opportunity. Remaining listings are evaluated across six criteria:

| Criterion | Weight |
| :--- | ---: |
| Technical skills | 30% |
| Relevant projects | 20% |
| Role responsibilities | 20% |
| Experience / seniority | 15% |
| Education | 10% |
| Location / work mode | 5% |
| **Total** | **100%** |

## Privacy

Because this repository is designed to be public and reusable, `.gitignore` excludes personal and generated files by default:

- `config/candidate.yaml` (your extracted profile)
- `cv/`, `*.pdf`, and `*.docx` (your CV documents)
- `reports/` and `data/` (your generated reports and intermediate job data)

Never force-add these files to version control if your repository is public.

## License

This project is licensed under the MIT License — see the [LICENSE](./LICENSE) file for details.
