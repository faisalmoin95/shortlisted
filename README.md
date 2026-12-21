# Shortlisted

**An AI job-search agent that applies, follows up and networks for you, every day, while you keep your day job.**

Shortlisted is a self-contained job-search agent for Claude: a daily routine that works through your job sites one by one, sends a tailored one-page CV with every application, gets you in front of the people who posted the job, keeps a networking pipeline warm for months, and posts on LinkedIn in your voice. It was built and refined over months of real daily use in a real job hunt, and every rule in it exists because something went wrong without it.

You fill in your own details once. After that, you say **"run shortlisted"** and read the report.

## What it does every run

| Step | What happens |
|---|---|
| Scan | Every search you set, on every job site you enabled, newest first. Closed or expired posts are dropped before scoring. Duplicates are matched on company, normalised title and location across every site, so the same role on LinkedIn, Indeed and a local board is applied to once, even when the title is worded differently or an agency reposted it. |
| Score | Reads the whole post and scores the fit 1 to 5 against your profile and your skip rules (pay floor, city, seniority, requirements you don't meet). |
| Tailor | Builds a new one-page CV for that one job, only from your own fact bank. Checked for invented facts (every number, employer and school must be in your own CV), ATS readiness, keyword stuffing, page fill, a gap at the bottom, banned AI phrases, claims you must never make, and PDF metadata that would show it was machine-made. |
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
- Claude with browser control. Best: the Claude desktop app with **Claude in Chrome**, so it works in your own signed-in browser. Claude Code with a browser tool also works.
- Python 3.9 or newer. The installer adds the rest (Playwright with Chromium for the PDFs, pypdf, PyYAML).
- Optional: Gmail (or another mail connector) for email applications and replies.

Nothing else. No Node.js, no other toolkit to install first.

## Install
```bash
git clone https://github.com/faisalmoin95/shortlisted.git
cd shortlisted
bash install.sh                                        # macOS, Linux, WSL, Git Bash
# Windows PowerShell:
# powershell -ExecutionPolicy Bypass -File install.ps1
```
No git? Click **Code > Download ZIP** on this page, unzip it, and run the installer inside the folder.

The installer sets up the Python packages and the PDF browser, creates your private files (`cv.md`, `config/shortlisted.yml`, `config/cv-bullets.json`, `data/`), and copies the four skills into `~/.claude/skills/`. Re-run it after updating; it never overwrites your files. Your private files are listed in `.gitignore`, so they can never be committed by accident.

Using the Claude app instead of Claude Code? Run `bash scripts/package-skills.sh` and add each zip in `dist/` as a skill in the app. Connect the Shortlisted folder to the chat so the skills can read it.

Try the CV builder on the sample first:
```bash
cp config/cv.example.md cv.md && cp config/cv-bullets.example.json config/cv-bullets.json && cp config/cv-jobs.example.json data/cv-jobs.json
python3 tools/cvkit.py build general
python3 tools/cvkit.py render general "Example Co - Senior Accountant"
```

## Set up (about 20 minutes, once)
Open Claude with the Shortlisted folder connected and say **"set up shortlisted"**. It will:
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
Everything personal stays in your own copy of the folder, in files Git ignores: your CV, fact bank, answers, logs and drafts. This repository contains only templates and rules. Never commit your filled-in files to a public fork.

## How it is organised
```
skills/            shortlisted-setup, shortlisted-daily, shortlisted-network, shortlisted-posts
playbook/          RUNBOOK, SCORING, NETWORKING
playbook/portals/  LinkedIn, Indeed, company ATS forms, email applications, agencies, template, library/
tools/             cvkit.py (CV and cover-letter builder, fact check, ATS check, PDF), cv-template.html, dedupe.py (duplicates and closed posts)
config/            example settings, example fact bank, example CV
templates/data/    starting copies of your tracking files, writing rules, outreach research and house rules
cv.md, config/shortlisted.yml, config/cv-bullets.json, data/, output/   yours, created by the installer, never committed
```

## Contributing
Notes for more job sites and regions are the most useful contribution: copy `playbook/portals/_template.md`. Run `scripts/check-no-personal-data.sh` before every pull request.

## Credits
Created by Mohammed Faisal Main Bhuyan. Shortlisted grew out of a personal job-search setup that started on [career-ops](https://github.com/santifer/career-ops) by Santiago Fernández de Valderrama; it now runs on its own and shares no code with it. Not affiliated with or endorsed by career-ops, LinkedIn, Indeed or any job site.

## Disclaimer
Automating activity on LinkedIn and other job sites may break their terms of service and can get an account restricted. Shortlisted keeps to conservative limits and stops at the first warning, but you use it at your own risk, on your own account, and you are responsible for every application and message sent in your name. Read [SAFETY.md](SAFETY.md).

MIT License.
