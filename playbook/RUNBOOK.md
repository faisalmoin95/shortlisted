# Shortlisted RUNBOOK

Read at the start of every run. Your own rules go in `data/house-rules.md`; where they differ from this RUNBOOK, they win. Portal-specific quirks are in `portals/`.

## 1. Session setup
1. Work from the Shortlisted folder root. In a fresh Linux VM (the Claude desktop app's shell), run `bash tools/bootstrap-render.sh` once; if Playwright says "Executable doesn't exist", run `python3 -m playwright install chromium`.
2. Build a CV: `python3 tools/cvkit.py build <slug>`. Render it: `python3 tools/cvkit.py render <slug> "<Company> - <Role>"`.
3. Upload a CV from the browser: the PDF has to be reachable by the browser tool. With Claude in Chrome, stage the file and use the file-upload tool on the page's file input. Never click a native file picker; it opens a dialog the agent cannot see.
4. Deleting files may be blocked in the connected folder. Leave temp files; never ask to turn deletion on just to tidy up.

## 2. Scoring and skip rules
- Read the whole job post before scoring. A truncated read is not a reason to skip.
- Agency and aggregator posts (a recruiter or "Confidential" in the employer slot): open the job and find the real employer first. The same role is often reposted on several boards.
- Duplicate check, before scoring, on every site: `python3 tools/dedupe.py check --company "<real employer>" --title "<title>" --location "<city or Remote>" --portal <site> --id <job id>`. It matches company (legal suffixes ignored), a normalised title (abbreviations, punctuation, city names and "urgent/hiring" noise removed) and location across `seen-jobs.tsv` and `applications.md`, so the same role on LinkedIn, Indeed and a local board is caught even with a different URL or slightly different title. DUPLICATE: log it as `duplicate of <row>` and move on. LIKELY-DUPLICATE (one side has no location): open both posts and decide; if same duties and same employer, treat as a duplicate. Always record the location in `seen-jobs.tsv` and `applications.md` so the next check has it.
- Closed check, before scoring: if the page shows the post is closed (no longer accepting applications, expired, position filled, deadline passed, apply button gone or disabled), log decision `closed` in `seen-jobs.tsv` and move on. No score, no CV. Read the page in whatever language it is written in; a closing date in any language or format counts. Convert it and run `python3 tools/dedupe.py closed --deadline YYYY-MM-DD` with the page text piped in (the tool's own phrase list is English only).
- Apply at `thresholds.apply_score` and above.
- Skip, and log the reason in `seen-jobs.tsv`: titles in `search.skip_titles`; stated pay below `filters.min_pay`; seniority outside `filters.seniority`; hard gates in `filters.hard_gates` (nationality, degree, licence, certificate) that the user doesn't meet; part-time unless allowed; wrong city unless the role is remote and `filters.remote` allows it. Verify location on the employer's own page; aggregators often show the wrong city.
- Unstated pay is not a skip.

## 3. Standard answers
Answer screener and form questions only from `cv.md` and `answers:` in `config/shortlisted.yml`. If a question is not covered, stop on that application and ask the user; then add the answer to the config so it is never asked twice. Leave marketing and SMS consent boxes unticked. Decline non-essential cookies.

## 4. CV rules (every application gets its own CV)
- One A4 page, filled 92 to 99 percent; no text smaller than 10pt; nothing below the house minimum to make it fit: cut a bullet instead.
- ATS score 95+ against the post's keywords, but each keyword at most `cv_rules.keyword_cap` times so the CV reads like a person wrote it.
- The headline uses the post's own title wording only when the user's real level supports it.
- Plain-text layout that parsers read well: dates on the employer line, one-line education entries, competencies separated by " | ", languages in their own section.
- Bullets only from the bank in `config/cv-bullets.json`. Required bullets (`required_bullets`) are always present. Fact guards (`fact_guards`) must all pass.
- File name: `cv_rules.file_name` (default "Resume - <Full Name>.pdf", no company or date, which recruiters read as auto-generated).
- No tool fingerprints in the PDF metadata. `--render` cleans them; do not skip it.
- Before uploading any older PDF, rebuild it if the bullet bank or a house rule changed since it was rendered.

## 5. Hard stops
Do not work around these. Mark the item `blocked(reason)`, keep going, and batch them for the user in the report:
- CAPTCHA, "verify you are human", bot-check pages.
- Creating accounts, typing passwords, one-time codes. The user signs in; if a password-manager tool is connected, sign in only through it.
- Documents the user doesn't hold; government ID numbers; bank or card details.
- Downloading files from unknown sites.
- Any LinkedIn warning, restriction or weekly-limit notice: stop all invites for 7 days and tell the user.

## 6. Outreach tied to applications (LinkedIn)
1. **Day 0.** For every application this run (any score, if `outreach.invite_every_application`), find the job poster under "Meet the hiring team" (wait a few seconds for it to load). No poster: the senior talent-acquisition or HR person, or the head of the hiring function, on the company's People page. Send a blank invite. If LinkedIn asks for their email, pick another person; never guess an email. Counts toward the shared caps in NETWORKING.md section 2.
2. **After accept.** If `outreach.comment_after_accept`, read their recent posts (last 5 months, skip bare reshares) and comment once on one worth engaging, per WRITING.md. The day after, send or draft (per `outreach.intro_needs_approval`) a 2 to 4 sentence intro: who the user is, one real line of context, and a request to be mentioned to the hiring team.
3. **Nudge.** No reply 5 to 7 days after the last touch: one light nudge. At most 2 touches after the invite. Never withdraw invites.
4. **Escalate, don't send:** anything about interview times, salary, documents, phone or WhatsApp numbers, or anything off-script. Draft it into `inbox-drafts.md` and put it at the top of the report.
5. Log every touch in `outreach-log.tsv` and every invite in `invite-ledger.tsv`.
6. Keep checking open rows in `comment-engagement-log.tsv` on every run; replies can come weeks later. When someone replies to a comment, continue the thread once, then close the row.

## 7. Email applications
For boards with no apply button, and for posts that give an application email (`outreach.email_apply_when_post_gives_email`):
1. Run the scam filter first (portals/email-apply.md). Never send ID or document copies.
2. Use the post's own subject line and instructions word for word; otherwise the template in OUTREACH.md. 75 to 100 words, plain text, the tailored CV attached.
3. Send from the user's own mail tool, at most `outreach.max_emails_per_run` per run. Anything off-template is drafted, not sent.
4. One follow-up in the same thread after 5 business days with no reply. At most 2 emails per post.

## 8. Inbox
After each portal, open its messages and the application dashboards of any ATS the user has used (Workable, Workday and similar). Log every message in `applications.md` (Responded / Interview / Rejected / Info requested) and `pipeline.md`. Draft replies into `inbox-drafts.md` from `cv.md` and `answers:` only. Never accept an interview slot, book a call or upload a document without the user's yes. Ignore anything asking for fees, payments or ID numbers.

## 9. Filing after each application
Before submitting any queued company-site role in Phase B, re-open the post and run the closed check again; posts close between the scan and the apply. A closed row becomes `closed` in `external-queue.md` and its CV folder is left in `output/Pending/` unused.

Move `output/Pending/<folder>` to `output/<YYYY-MM-DD>/`; add the row to `applications.md`; append to `pdf-index.tsv`, `pipeline.md` and `seen-jobs.tsv`; update `external-queue.md`. Every 100 applications, review `applications.md` outcomes by score band, portal and CV title, and say in the report what that suggests.

## 10. Profiles that store a CV
Some boards send a CV stored on the user's profile instead of the one you upload (see each portal file). Before applying there, check the stored CV is the current general CV. After any apply that replaced it, restore the general CV. On LinkedIn, if `outreach.linkedin_keep_only_general_cv`, delete saved resumes before each Easy Apply, upload the tailored CV in the form, and after the last Easy Apply of the run leave only the current general CV saved.
