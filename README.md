# Shortlisted

**An AI job-search agent that applies, follows up and networks for you, every day, while you keep your day job.**

Shortlisted sits on top of [career-ops](https://github.com/santifer/career-ops), the open-source job-search toolkit that scans boards, scores postings and tailors CVs. career-ops gives you the engine. Shortlisted makes it run on its own: a daily routine that works through your job sites one by one, sends a tailored one-page CV with every application, gets you in front of the people who posted the job, keeps a networking pipeline warm for months, and posts on LinkedIn in your voice. It was built and refined over months of real daily use in a real job hunt, and every rule in it exists because something went wrong without it.

You fill in your own details once. After that, you say **"run shortlisted"** and read the report.

## What it does every run

| Step | What happens |
|---|---|
| Scan | Every search you set, on every job site you enabled, newest first. Anything already seen or applied to is skipped, including the same job reposted under an agency's name. |
| Score | Reads the whole post and scores the fit 1 to 5 against your profile and your skip rules (pay floor, city, seniority, requirements you don't meet). |
| Tailor | Builds a new one-page CV for that one job, only from your own fact bank. Checked for ATS score, keyword stuffing, page fill, a gap at the bottom, banned AI phrases, claims you must never make, and PDF metadata that would show it was machine-made. |
| Apply | Easy Apply on the spot, answering screener questions from your saved answers. Company-site roles go into a queue with their CV ready. If a post gives an email address, it also emails your CV. |
| Reach the poster | A connection invite to the person who posted the job (or the hiring manager), then a comment on their post once they accept, then a short intro asking to be mentioned to the hiring team. |
| Inbox | Reads every portal's messages and your email, logs recruiter replies, and drafts answers for you to approve by number. |
| Queue | Submits the company-site queue (or lists it for you to pick from), easiest sites first. |
| Network | Grows your connections toward a monthly goal inside safe limits, engages with them for months, and only then drafts a referral ask for a specific open role. |
| Post | Writes and schedules your own LinkedIn posts from your real experience, and replies to comments. |
| Report | Interviews and deadlines first, then warm leads, drafts to approve, what was applied, skipped and blocked, the full table of company-site roles, and networking numbers. |
| Improve | Once a week it researches what's working in outreach, CVs and interviews, compares your own acceptance and reply rates, and updates its templates. |

## What you do, and what it never does
You do the parts that need a human:
- Sign in to each job site in your browser. It never types a password and never creates an account.
- Solve any "verify you are human" check. It stops and batches them for you.
- Approve recruiter replies, salary answers, interview times and anything that shares documents.
- Read the report.

See [SAFETY.md](SAFETY.md) for the full list of limits.

## Requirements
- [career-ops](https://github.com/santifer/career-ops) installed (Node.js 20+), with its own setup done.
- Claude with browser control. Best: the Claude desktop app with **Claude in Chrome**, so it works in your own signed-in browser. Claude Code with a browser tool also works.
- Python 3 with `pypdf`, and `pdfinfo` / `pdftotext` (poppler-utils).
- Optional: Gmail (or another mail connector) for email applications and replies.

## Install
```bash
git clone https://github.com/<your-account>/shortlisted.git
cd shortlisted
bash install.sh ~/career-ops          # macOS, Linux, WSL, Git Bash
# Windows PowerShell:
# powershell -ExecutionPolicy Bypass -File install.ps1 -CareerOps C:\Users\you\career-ops
```
The installer copies the playbook into `career-ops/data/shortlisted/`, the CV tools into `career-ops/data/tools/`, empty tracking files into `career-ops/data/`, and the four skills into `~/.claude/skills/`. Re-run it to update; it never overwrites your config, CV, rules or logs.

Using the Claude app instead of Claude Code? Run `bash scripts/package-skills.sh` and add each zip in `dist/` as a skill in the app.

## Set up (about 20 minutes, once)
Open Claude with your career-ops folder connected and say **"set up shortlisted"**. It will:
1. Read your current CV and turn it into a fact bank of achievement bullets that you correct and approve. Every CV it ever builds comes only from this bank.
2. Ask your target titles, cities, pay floor, and the requirements you don't meet.
3. Ask the standard form answers your market uses (notice period, work authorisation and so on), once.
4. Set up your job sites. **LinkedIn and Indeed are on by default.** Add any others yourself: notes for some regional boards are ready in `portals/library/`, and for any other site the agent explores it with you and writes its own note.
5. Set your networking goal, posting rhythm and approval preferences.
6. Learn your writing voice from a few messages you wrote yourself.
7. Build and check your general CV.

## Daily use
| Say | What runs |
|---|---|
| `run shortlisted` | The whole daily run |
| `run networking` | Only the networking side-line |
| `write my posts` | A new batch of LinkedIn posts |
| `send 1, 3` | Sends drafts 1 and 3 from the report |
| `add a portal: <site>` | Adds a job site |
| `add a house rule: <rule>` | Saves a rule that wins over the defaults |

You can schedule the daily run with your Claude app's scheduled tasks. Your computer and browser need to be on for it to work.

## Your data
Everything personal stays in your own career-ops folder: your CV, fact bank, answers, logs and drafts. This repository contains only templates and rules. Never commit your filled-in files to a public fork.

## How it is organised
```
skills/            shortlisted-setup, shortlisted-daily, shortlisted-network, shortlisted-posts
playbook/          RUNBOOK, NETWORKING, OUTREACH (research + templates), WRITING (voice rules), house-rules
playbook/portals/  LinkedIn, Indeed, company ATS forms, email applications, agencies, template, library/
config/            shortlisted.example.yml, cv-bullets.example.json, cv-jobs.example.json, cv.example.md (a sample to try the CV builder)
tools/             tailor.py (per-job CV builder and checker), PDF and link helpers
templates/data/    empty tracking files
```

## Contributing
Notes for more job sites and regions are the most useful contribution: copy `playbook/portals/_template.md`. Run `scripts/check-no-personal-data.sh` before every pull request.

## Credits
Built on [career-ops](https://github.com/santifer/career-ops) by Santiago Fernández de Valderrama (MIT). Shortlisted is an independent add-on and is not affiliated with or endorsed by career-ops, LinkedIn, Indeed or any job site. Created by Mohammed Faisal Main Bhuyan.

## Disclaimer
Automating activity on LinkedIn and other job sites may break their terms of service and can get an account restricted. Shortlisted keeps to conservative limits and stops at the first warning, but you use it at your own risk, on your own account, and you are responsible for every application and message sent in your name. Read [SAFETY.md](SAFETY.md).

MIT License.
