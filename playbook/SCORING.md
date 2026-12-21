# Scoring a job post (1 to 5)

Read the whole post first. Score against `cv.md`, `config/cv-bullets.json` and the filters in `config/shortlisted.yml`. Write the score and a one-line reason into `seen-jobs.tsv`.

## Gates (any one = skip, no score)
- The post is closed, expired, filled or past its deadline.
- `tools/dedupe.py check` says DUPLICATE (same company, normalised title and location already seen or applied to on any site).
- A hard requirement in `filters.hard_gates` that the post insists on ("must", "required", "only").
- Stated pay below `filters.min_pay`.
- Seniority outside `filters.seniority`, or more than `filters.max_years_required` years demanded.
- Wrong city and not workable remotely under `filters.remote`; part-time when not allowed.
- A title in `search.skip_titles`.
- Scam signals (playbook/portals/email-apply.md).

## Score (weights add to 5)
| Part | Weight | 1.0 | 0.5 | 0 |
|---|---|---|---|---|
| Core duties | 2.0 | Most listed duties are things the bullet bank proves | About half | Few |
| Must-have skills and tools | 1.0 | All present in cv.md | Most | Several missing |
| Level and years | 0.75 | Matches | One level off | Two or more off |
| Industry or context | 0.5 | Same or adjacent industry | Transferable | Unrelated |
| Practicalities | 0.75 | Location, pay (if stated), contract type all fit | One unknown | One poor fit |

Multiply each part's 1.0 / 0.5 / 0 by its weight and add. Round to one decimal.

## Notes
- Meeting about 60 percent of the listed requirements is normally enough to apply; don't score a post down for nice-to-haves.
- Unstated pay is not a penalty.
- If the score is within 0.2 of the threshold, say which single fact would move it, so the user can correct the bank.
