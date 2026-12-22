# Matching Rules (Hard Filters)

All rules in this document are **hard filters** applied **before** weighted scoring (`references/scoring-system.md`).

> **Core Rule:** If a job listing fails **any** hard filter below, reject it immediately. Do **not** calculate a score for it, and record a short rejection reason so the final report can summarize what was filtered out.

All thresholds reference keys in [`config/preferences.yaml`](../config/preferences.yaml) and [`config/candidate.example.yaml`](../config/candidate.example.yaml).

---

## 1. Freshness
- **Config key:** `freshness.max_age_days` (default: `30`)
- **Pass:** Posted within the last `max_age_days` days from the run date.
- **Reject:** Confirmed posting date is older than `max_age_days` days, or the listing is marked closed/expired.
- **Missing or unclear date:** Do **not** auto-reject if the date is absent on an official company career page. Keep the job and label its date as `"unverified"` so the user can check it manually.
- **Rejection tag:** `stale_or_expired`

## 2. Seniority & Required Experience
- **Config keys:** `seniority.allowed`, `seniority.excluded`, `seniority.max_required_years_experience` (default: `2`)
- **Pass:**
  - Role level matches `seniority.allowed` (e.g., `internship`, `graduate`, `junior`, `entry-level`), OR the title has no seniority label and required experience is within `max_required_years_experience` years (or unspecified entry-friendly requirements).
- **Reject:**
  - Title or role level matches any item in `seniority.excluded` (`mid-level`, `senior`, `staff`, `principal`, `lead`, `manager`, `director`, `architect`).
  - Required years of experience explicitly exceed `max_required_years_experience` (even if the title says `"Junior"`).
- **Rejection tag:** `seniority_mismatch`

## 3. Location & Work Mode
- **Config keys:** `locations.primary`, `locations.additional`, `locations.remote_regions`, `work_modes.allowed`, `work_modes.on_site_only_in_target_locations`
- **Target locations:** Union of `locations.primary` and `locations.additional`.
- **Pass:**
  - **Remote:** `remote` is in `work_modes.allowed` AND the role accepts candidates from `locations.remote_regions` (or is worldwide / unspecified within EU/Greece).
  - **Hybrid / On-site:** Work mode is in `work_modes.allowed` AND (if `on_site_only_in_target_locations: true`) the office city is in Target locations.
- **Reject:**
  - Work mode is not in `work_modes.allowed`.
  - Hybrid/on-site role is outside Target locations.
  - Remote role restricts hiring to regions outside `locations.remote_regions` (e.g., `"US only"`).
- **Rejection tag:** `location_or_mode_mismatch`

## 4. Compensation
- **Config keys:** `compensation.paid_only`, `compensation.exclude_unpaid_internships`
- **Pass:**
  - Explicitly paid role or internship.
  - Salary is **not listed** (many companies in Greece and the EU omit salary ranges from job postings). Do **not** reject a listing solely because pay is unlisted, unless it contains unpaid indicators.
- **Reject:**
  - Explicitly marked `"unpaid"`, `"volunteer"`, `"equity only"`, `"commission only"`, or `"without compensation"`.
  - Unpaid internship when `exclude_unpaid_internships: true`.
- **Rejection tag:** `unpaid_or_excluded_compensation`

## 5. Employment Type
- **Config keys:** `employment.preferred`, `employment.acceptable`, `employment.excluded`
- **Pass:** Matches `employment.preferred` (`full-time`) or `employment.acceptable` (`internship`, `part-time`).
- **Reject:** Matches `employment.excluded` (`freelance`, `volunteer`).
- **Note:** `employment.preferred` is also used later during tie-breaking in scoring.
- **Rejection tag:** `employment_type_excluded`

## 6. Domain & Role Relevance
- **Config keys:** `fields.target`, `fields.excluded_roles`
- **Pass:** Core responsibilities relate to at least one domain in `fields.target` (`AI`, `Machine Learning`, `Python`, `Backend`, `Java`, `Full-stack`, `Software Engineering`, `Data`).
- **Reject:** Role falls primarily under `fields.excluded_roles` (`sales`, `marketing`, `customer support`, `helpdesk`, `non-technical`), even if it mentions tech keywords.
- **Rejection tag:** `domain_mismatch`

## 7. Language & Work Authorization
- **Profile keys:** `basic_info.languages`, `basic_info.work_authorization`
- **Pass:**
  - Required languages are covered by `basic_info.languages` (or no strict extra language is required).
  - Role does not require work authorization/citizenship outside `basic_info.work_authorization`.
- **Reject:**
  - Explicitly requires fluency in a language not listed in `basic_info.languages` as a mandatory condition.
  - Explicitly states `"no sponsorship"` for a jurisdiction outside `basic_info.work_authorization`.
- **Rejection tag:** `language_or_auth_mismatch`

---

## Output of This Step

Produce two logical outputs after applying all 7 filters:

1. **`eligible_jobs`:** Listings that passed every filter → proceed to `references/scoring-system.md`.
2. **`rejected_summary`:** Total rejected count grouped by rejection tag (e.g., `seniority_mismatch: 9`, `stale_or_expired: 4`, `location_or_mode_mismatch: 3`). Include these counts briefly in the final report for transparency.
