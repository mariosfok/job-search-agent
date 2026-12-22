# Scoring System (100-Point Rubric)

Score **only** listings that have already passed every hard filter in [`references/matching-rules.md`](./matching-rules.md).

---

## Weights Overview

| Criterion | Max Points | Candidate Profile Source (`config/candidate.example.yaml`) |
| :--- | ---: | :--- |
| Technical skills | 30 | `skills` (`programming_languages`, `frameworks_and_libraries`, `ai_and_data`, `databases`, `tools_and_platforms`) |
| Relevant projects | 20 | `projects` (`summary`, `tech_stack`, `domain`) |
| Role responsibilities | 20 | `role_interests` |
| Experience / seniority | 15 | `seniority_profile`, `experience` |
| Education | 10 | `education` (`degree`, `field`, `relevant_coursework`) |
| Location / work mode | 5 | `basic_info.location`, `basic_info.work_authorization` |
| **Total** | **100** | |

---

## Criterion-by-Criterion Rubric

### 1. Technical Skills (0–30 points)
Compare required and preferred technical skills in the listing against `candidate.skills`.
- **24–30:** Matches most or all required skills plus several nice-to-have skills.
- **16–23:** Matches core required skills; 1–2 learnable secondary tools are missing.
- **8–15:** Partial overlap (e.g., shares programming language or domain, missing key frameworks).
- **0–7:** Minimal direct overlap with the requested stack.

### 2. Relevant Projects (0–20 points)
Evaluate whether `candidate.projects` demonstrate hands-on work similar to the role's domain or tech stack.
- **16–20:** Direct match — 1+ projects use similar tech stack and solve closely related problems.
- **10–15:** Strong transferable match — related domain or overlapping stack.
- **5–9:** Tangential software/data project experience.
- **0–4:** No clearly relevant projects listed in the CV.

### 3. Role Responsibilities (0–20 points)
Compare day-to-day duties described in the posting against `candidate.role_interests`.
- **16–20:** Core responsibilities align closely with the candidate's target interests.
- **10–15:** Balanced mix of target work and secondary tasks (e.g., testing, documentation, support).
- **5–9:** Mostly tangential responsibilities with limited overlap.
- **0–4:** Unclear or poorly aligned daily duties.

### 4. Experience / Seniority Fit (0–15 points)
Compare required background against `candidate.seniority_profile` and `candidate.experience`.
- **13–15:** Exact fit for the candidate's current level (`years_of_experience` and `current_level`).
- **9–12:** Slight stretch that remains realistic for a motivated entry-level/graduate candidate.
- **5–8:** Asks for prior internship/project experience slightly beyond the candidate's listed roles.
- **0–4:** Borderline edge case inside the hard filter cap (e.g., asks for 2 full years when candidate has 0).

### 5. Education (0–10 points)
Compare academic requirements against `candidate.education`.
- **8–10:** Degree, field, status, and coursework directly match the listing.
- **5–7:** Related degree/field (e.g., CS/ECE/Data equivalent) or graduation timing is slightly flexible.
- **2–4:** Degree requirement is broader or only partially related.
- **0–1:** Notable mismatch (e.g., prefers a completed Master's/PhD while candidate holds/pursues a BSc).

### 6. Location / Work Mode (0–5 points)
Score convenience based on `config/preferences.yaml` and `candidate.basic_info.location`.
- **5:** Located in `locations.primary` (on-site/hybrid) OR fully remote covering Greece/EU.
- **3–4:** Located in `locations.additional` (requires relocation or longer commute) or hybrid with occasional travel.
- **1–2:** Remote with timezone or minor regional constraints inside EU.
- **0:** Edge case requiring further confirmation (should be rare after hard filtering).

---

## Match Tiers

Aligned with `report.thresholds` and `report.min_score` in [`config/preferences.yaml`](../config/preferences.yaml):

| Tier | Score Range | Action |
| :--- | :--- | :--- |
| **Excellent Match** | `85–100` | Highlight at the top of the report; prioritize applying first. |
| **Good Match** | `75–84` | Strong candidate fit; include with clear strengths and minor gaps. |
| **Potential Match** | `60–74` | Worth reviewing if aligned with learning goals; call out key gaps. |
| **Below Threshold** | `< 60` | Exclude from the main ranked list (report count only). |

## Tie-Breaking Order

When two listings receive the exact same total score, rank them using this order:
1. **Employment priority:** `employment.preferred` (`full-time`) ahead of `acceptable` (`internship`, `part-time`).
2. **Freshness:** More recently posted listing first (verified dates ahead of `"unverified"`).
3. **Source quality:** Official company career page / ATS link ahead of job board or LinkedIn mirror.

## Explainability Requirement

Every job included in the final report **must** provide:
- The **total score** and **per-criterion breakdown** (e.g., `Skills 26/30 | Projects 18/20 | ...`).
- **Why it matches:** 2–3 concrete points linked directly to the candidate's CV.
- **Gaps / Watchouts:** 1–2 honest points (missing tool, unverified date, unlisted salary, stretch requirement) so the user saves time deciding whether to apply.
