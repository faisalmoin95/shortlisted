---
name: shortlisted-daily
description: Shortlisted daily job-application run. Trigger on "run shortlisted" or /shortlisted-daily. Works portal by portal (scan, score, tailor a one-page CV per job, Easy Apply, queue company-site roles, LinkedIn invites and follow-ups, inbox check, drafted replies), then submits the external queue, then reports.
---

# Shortlisted daily run

This skill is thin on purpose. The rules and the state live in the user's Shortlisted folder, so they can change without re-saving the skill. Always read them; never run from memory.

The user's trigger phrase is their go-ahead for the submissions this run makes, inside the limits in `config/shortlisted.yml`. It is not a go-ahead for anything those limits exclude.

## 0. Preflight (stop and tell the user if any line fails)
1. The Shortlisted folder is reachable (connected folder in the Claude desktop app, or the working directory in Claude Code).
2. `config/shortlisted.yml`, `cv.md` and `config/cv-bullets.json` exist and `config/shortlisted.yml` has `setup_complete: true`. If not, stop and run the **shortlisted-setup** skill first.
3. A browser the agent can drive is connected (Claude in Chrome is best, because it uses the user's own sign-ins). Open one tab per portal only when you reach it.
4. CV rendering works: `bash tools/bootstrap-render.sh` (only needed in a fresh Linux VM) and `python3 tools/cvkit.py selftest`.
5. Check today's date in the user's time zone (`run.timezone`). If it is the configured research day (`run.research_day`), run step 1b before the portals.

## 1. Load the rules
Read, in this order: `playbook/RUNBOOK.md`, `data/house-rules.md` (the user's own rules; they win over the RUNBOOK where they differ), `config/shortlisted.yml`, `cv.md`, `playbook/SCORING.md`, `data/WRITING.md`, `data/OUTREACH.md`, then the state files: `data/seen-jobs.tsv`, `data/applications.md`, `data/external-queue.md`, `data/external-sites.tsv`, `data/outreach-log.tsv`, `data/invite-ledger.tsv`.
For each portal you reach, read its file in `playbook/portals/` before touching it.

Every message, note, comment or cover letter you write follows `data/WRITING.md`. If the user has a writing-style skill installed, use it too.

## 1a. Run order: one portal at a time, end to end
Portals run in the order listed under `portals:` in `config/shortlisted.yml` (only the ones with `enabled: true`; LinkedIn and Indeed by default, plus any sites the user added). If the user says "add a portal: <site>" during a run, follow the steps in `playbook/portals/README.md`, then include it from the next run. Finish all five steps on a portal before moving on:
1. **Easy applies.** Run every search in `search.queries` with the location filters in `search.locations`. Open each post, find the real employer behind agency posts, then run the closed check and `python3 tools/dedupe.py check` (company + normalised title + location across every site) as RUNBOOK section 2 says; skip and log closed posts and duplicates before any scoring. Read the full job post, score it with `playbook/SCORING.md` (1 to 5), apply the skip rules, and apply at `thresholds.apply_score` or above. Build a tailored CV for every application (section 2). Answer screeners only from `cv.md` and `answers:` in `config/shortlisted.yml`; a question they don't cover goes to the user, never a guess. Checkpoint after every application or skip (section 4).
2. **Company-site roles.** Anything that sends you to an employer site goes to `data/external-queue.md` with its CV already built. Do not submit yet. Log the domain in `data/external-sites.tsv`.
3. **Outreach for that portal's applications** (LinkedIn only): day-0 invites, follow-ups for people who accepted, nudges that are due. Rules in RUNBOOK section 6 and the shared caps in `playbook/NETWORKING.md` section 2.
4. **Inbox.** Open the portal's messages. Log every recruiter or poster message. Draft replies into `data/inbox-drafts.md`.
5. **Send what is approved.** Send only replies the user approved by number. Anything about interview times, salary, documents, phone numbers or anything off-script stays a draft and goes to the top of the report.

If a job post lists an email address for applications and `outreach.email_apply_when_post_gives_email` is true, do the Easy Apply and also email the same CV (RUNBOOK section 7).

## 1b. Research day only
Research what currently works for recruiter outreach, CV and ATS practice, and interviews in the user's field and country (8 or more sources). Compare acceptance and reply rates by note style in `outreach-log.tsv`. Write dated findings with sources into `data/OUTREACH.md`. Change templates or rules only where the evidence supports it, and say what changed in the report. On the first research day of each month, audit `cv.md` and the bullets in `config/cv-bullets.json` for one-page, action-plus-result, consistent dates; propose edits, and apply only edits that rephrase existing facts.

## 2. Tailored CV for every application
1. Add the job to `data/cv-jobs.json` under a new slug: title (the post's own title wording, only if the user's real level supports it), 2 to 3 line summary, core competencies, which bullet keys to use per role, skills, and the post's keywords.
2. `python3 tools/cvkit.py build <slug>` and read the output. It checks: every number, employer and school against `cv.md` (fact check), ATS readiness and keyword coverage, keyword overuse (`cv_rules.keyword_cap`), banned phrases, page fill and smallest font. Rewrite bullets or pick different ones until it says PASS.
3. `python3 tools/cvkit.py render <slug> "<Company> - <Role>"`. It renders one page into `output/Pending/<Company> - <Role>/`, replaces the PDF metadata with the user's name only, and confirms one page and no tool fingerprints. Cover letter, only when required: write `output/letter-<slug>.json` and run `python3 tools/cvkit.py letter output/letter-<slug>.json`.
4. Only facts from `cv.md` and `config/cv-bullets.json`. Never add a degree, title, employer, number or skill the user has not stated. If the post needs something they don't have, score it down or skip; never cover the gap with wording.

## 3. Phase B: the external queue (after all portals)
1. Rows at or above `thresholds.auto_submit_external` with no blocker are submitted only if `automation.auto_submit_external: true`. Otherwise every row is listed for the user to pick by number.
2. Sites with `account_required=no` in `external-sites.tsv` go first. Re-open every post before submitting: if it has closed since the scan, mark the row `closed` and skip it.
3. Cover letters only when the role requires one, written from `cv.md` facts per `WRITING.md`.
4. Hard stops (mark the row `blocked(reason)` and move on; never work around them): CAPTCHA or "verify you are human" checks, account creation, passwords (the user signs in; if a password manager tool is connected, use it), documents the user doesn't hold, government ID or bank details, downloads from unknown sites.

## 4. Checkpoint after every application or skip
Append to `data/seen-jobs.tsv` (with the skip reason if skipped), add the row to `data/applications.md`, log the PDF in `data/pdf-index.tsv`, add a line to `data/pipeline.md`, and move the CV folder from `output/Pending/` to `output/<YYYY-MM-DD>/` once submitted. A later run resumes from these files, so never skip this.

## 5. Networking and posts
After the application work and before the report: if `networking.enabled`, run the **shortlisted-network** steps; if `posts.enabled`, run the **shortlisted-posts** checks. Both share the invite ledger and caps.

## 6. Completion gate and report
Do not write the report until every enabled portal, every search, every inbox, Phase B and the email inbox each have a logged outcome: DONE, BLOCKED(exact reason) or NEEDS-USER. A 404 or an odd page is not an outcome: try the site's navigation, its search box or another URL first.

The report, in this order:
1. Interviews, assessments and deadlines.
2. Warm leads (accepted invites, replies) and drafted replies awaiting approval, numbered so the user can say "send 1 and 3".
3. Applied, skipped (with reasons), queued, blocked. Batch every CAPTCHA and account-needed item so the user can clear them in one sitting.
4. The external-site table: | # | Score | Company / role | Found on | Apply link | ATS | Account needed? | Status | Why |. If there were none, say "0 external rows today" and why.
5. Networking line: invites sent today and this week against the caps, accepts, month to date against the goal.
6. What changed in the approach, if anything.
