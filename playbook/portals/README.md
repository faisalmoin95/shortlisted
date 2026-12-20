# Portal notes

LinkedIn and Indeed are on by default. Every other job site is yours to add.

Each portal has one note: where things are on the page, the traps, and whether a stored profile CV gets sent instead of the one you upload. Sites change their layouts often; when a note is out of date, the agent fixes it on the spot and dates the change.

Always used: `linkedin.md`, `indeed.md`, `ats-forms.md` (company application forms), `email-apply.md` (sites with no apply button), `agencies.md`.

## Adding a job site
Say "add a portal: <site name or URL>" in any run, or do it by hand:
1. If a ready note exists in `library/` (for example `library/gulf/bayt.md`), copy it into this folder.
2. Otherwise copy `_template.md` to `<site>.md`. The agent can fill it in for you: it opens the site with you signed in, works out the search page, the card layout, the apply flow and the inbox, and writes them down.
3. Add the site under `portals:` in `config/shortlisted.yml` with `enabled: true`, in the position you want it to run.

## Library
- `library/gulf/`: Bayt, GulfTalent, NaukriGulf, Qureos, Tanqeeb, Sabbar, expatriates.com.

Pull requests with notes for more sites and regions are welcome. Keep them free of personal data (run `scripts/check-no-personal-data.sh`).
