<!--
REPORT TEMPLATE INSTRUCTIONS (for the agent):
- Replace every {{PLACEHOLDER}} with verified data from the current run only.
- Never invent jobs, companies, dates, salaries, scores, or application links.
- Omit any tier section below if it has 0 matching jobs.
- Repeat the job card block once per matched job, ordered by score (apply tie-breaking from references/scoring-system.md).
-->

# Job Discovery Report — {{REPORT_DATE}}

- **Run Mode:** {{RUN_MODE}} (`Weekly` or `On-Demand`)
- **Date Window:** Last {{MAX_AGE_DAYS}} days
- **Target Locations:** {{TARGET_LOCATIONS}}
- **Target Fields:** {{TARGET_FIELDS}}

---

## Summary Metrics

| Metric | Count |
| :--- | ---: |
| **Total Matched Jobs** | {{TOTAL_MATCHED}} |
| **Excellent Matches (85–100%)** | {{EXCELLENT_COUNT}} |
| **Good Matches (75–84%)** | {{GOOD_COUNT}} |
| **Potential Matches (60–74%)** | {{POTENTIAL_COUNT}} |

---

## Top Opportunities (Quick Scan)

| # | Role | Company | Location / Mode | Score | Tier | Apply |
| ---: | :--- | :--- | :--- | ---: | :--- | :--- |
| 1 | {{JOB_TITLE}} | {{COMPANY}} | {{LOCATION}} ({{WORK_MODE}}) | {{SCORE}}% | {{TIER}} | [Apply]({{APPLICATION_URL}}) |

---

## Excellent Matches (85–100%)

<!-- Repeat this job card block for each job scoring 85–100 -->

### {{RANK}}. {{JOB_TITLE}} — {{COMPANY}} ({{SCORE}}%)

- **Location / Work Mode:** {{LOCATION}} ({{WORK_MODE}})
- **Employment / Seniority:** {{EMPLOYMENT_TYPE}} | {{SENIORITY}}
- **Posted Date:** {{POSTED_DATE}}
- **Source:** {{SOURCE}}
- **Application Link:** [Apply Here]({{APPLICATION_URL}})
- **Score Breakdown:** `Skills {{SKILLS_SCORE}}/30 | Projects {{PROJECTS_SCORE}}/20 | Responsibilities {{RESPONSIBILITIES_SCORE}}/20 | Experience {{EXPERIENCE_SCORE}}/15 | Education {{EDUCATION_SCORE}}/10 | Location {{LOCATION_SCORE}}/5`

**Why It Matches:**
- {{MATCH_REASON_1}}
- {{MATCH_REASON_2}}

**Gaps / Watchouts:**
- {{GAP_OR_WATCHOUT_1}}

---

## Good Matches (75–84%)

<!-- Repeat the same job card block above for each job scoring 75–84 -->

{{GOOD_MATCH_CARDS}}

---

## Potential Matches (60–74%)

<!-- Repeat the same job card block above for each job scoring 60–74 -->

{{POTENTIAL_MATCH_CARDS}}

---

## Pipeline & Filtering Summary

| Stage / Filter | Count |
| :--- | ---: |
| Raw listings collected | {{RAW_COUNT}} |
| Duplicates removed | {{DUPLICATES_REMOVED}} |
| Rejected: `stale_or_expired` | {{REJECTED_STALE}} |
| Rejected: `seniority_mismatch` | {{REJECTED_SENIORITY}} |
| Rejected: `location_or_mode_mismatch` | {{REJECTED_LOCATION}} |
| Rejected: `unpaid_or_excluded_compensation` | {{REJECTED_COMPENSATION}} |
| Rejected: `employment_type_excluded` | {{REJECTED_EMPLOYMENT}} |
| Rejected: `domain_mismatch` | {{REJECTED_DOMAIN}} |
| Rejected: `language_or_auth_mismatch` | {{REJECTED_LANGUAGE_OR_AUTH}} |
| Excluded: below minimum score (`< 60%`) | {{BELOW_THRESHOLD_COUNT}} |

- **Sources Checked:** {{SOURCES_CHECKED}}
- **Sources Skipped / Unavailable:** {{SOURCES_SKIPPED}}

---

## Recommended Next Steps

1. **Priority Applications:** {{TOP_PRIORITY_APPLICATIONS}}
2. **Recurring Skill Gaps:** {{RECURRING_SKILL_GAPS}}
