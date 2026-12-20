---
name: shortlisted-setup
description: First-time setup for Shortlisted. Trigger on "set up shortlisted", /shortlisted-setup, or when shortlisted-daily finds setup_complete is not true. Interviews the user, reads their existing CV, and writes cv.md, the CV fact bank, the standard form answers, portal list, limits and writing voice into their career-ops folder.
---

# Shortlisted setup

Your job here is to collect, once, everything the daily run will otherwise have to ask about. Ask in small batches (3 to 5 questions at a time), use multiple-choice questions where your tools support them, and write each answer to disk as soon as you have it so nothing is lost if the session ends.

Never invent a fact for the user. If a field has no answer, leave it empty and list it at the end as "still missing".

## Step 1. Check the install
- The career-ops folder is reachable and `node --version`, `python3 --version` work. If career-ops itself is not installed, point the user to https://github.com/santifer/career-ops (its own setup creates `cv.md` and `config/profile.yml`), then come back.
- `data/shortlisted/` and `data/tools/tailor.py` exist. If not, the user has not run `install.sh` / `install.ps1` from this repo: tell them to.
- Copy `config/shortlisted.example.yml` to `config/shortlisted.yml` and `config/cv-bullets.example.json` to `config/cv-bullets.json` if they don't exist yet. Never overwrite existing ones.

## Step 2. Read what they already have
Ask for their current CV (PDF or Word) and their LinkedIn profile URL. Read the CV fully. From it, draft:
- `cv.md` (career-ops format), if it is empty or still the example.
- In `config/cv-bullets.json`: `header`, `roles` (one entry per job: key, company, role, dates, one-line context), `education`, `languages`.
- A first `bullets` bank: for every role, 4 to 8 bullets in "action + what + measurable result" form, each built only from what the CV says. Give each a short key such as `cur_payroll`, `prev_ar`.
Show the user the bullet bank and ask them to correct numbers, add achievements the CV left out, and remove anything they would not defend in an interview. This bank is the only source the daily run may use, so it is worth 10 minutes.

## Step 3. Targets and filters (writes `config/shortlisted.yml`)
Ask:
1. Target job titles (3 to 8) and any titles to always skip.
2. City or cities, whether remote counts, and whether they would relocate.
3. Minimum monthly pay (and currency). Unstated pay: apply or skip?
4. Seniority they fit, years of experience, and hard gates they cannot meet (degree, licence, nationality, specific certificates). These become skip rules.
5. Score threshold (default 3.0 on the career-ops 1 to 5 scale; lower means more volume, more noise).

## Step 4. Standard answers for forms (writes `answers:`)
Ask only what application forms in their market actually ask: current and expected pay (and how to answer if asked: exact, range, or "open to negotiation"), notice period and whether they can join immediately, work authorisation and sponsorship, visa or residence status, driving licence, nationality, date of birth if their market's forms ask for it, languages with levels, years per tool or skill, willingness to travel. Say plainly that these are stored only in their own folder.

## Step 5. Job sites (writes `portals:`)
LinkedIn and Indeed are on by default; ask which country's Indeed to use. Then ask which other job sites they use or want to use.
- If a ready note exists in `data/shortlisted/portals/library/`, copy it into `data/shortlisted/portals/`.
- If not, copy `_template.md` to `data/shortlisted/portals/<site>.md`, open the site with the user signed in, and fill the note in yourself: search page and filters, how listings and job ids look, the apply flow, whether a stored profile CV is sent, where the inbox is.
- Add each site under `portals:` with `enabled: true`, in the order they want them run.
For every enabled site, ask the user to sign in themselves in their browser now. Never type a password and never create an account for them. Note any site that needs an account they don't have yet.

## Step 6. Outreach, networking and posts
Ask, and write the answers to the `outreach:`, `networking:` and `posts:` sections:
1. Send a blank LinkedIn invite to the poster or hiring manager of each job they apply to? (Recommended yes.)
2. Networking side-line: monthly connection goal (the default 300 keeps under LinkedIn's weekly limit), which industries and former employers to prioritise, how many months of engagement before any referral ask (default 3).
3. Comments on other people's posts: post directly, or hold for approval? (Default: hold.)
4. Their own LinkedIn posts: how many a week, which days and time, and 5 to 10 topics they can speak to from real experience.
5. Gmail or another mail tool connected for email applications and replies?

Explain the hard limits in `SAFETY.md` in two sentences: invite caps, and the full stop on any LinkedIn warning.

## Step 7. Voice
Ask for 2 or 3 messages or posts they wrote themselves (not AI-written). Add what you notice (sentence length, greeting style, words they use and avoid) to the "Your voice" section of `data/shortlisted/WRITING.md`. Ask which phrases they never want to see.

## Step 8. House rules
Create `data/shortlisted/house-rules.md` with a dated line for each special rule the user gives you ("never mention X", "always add Y line under employer Z", "answer No to non-compete questions"). Tell them that from now on they can say "add a house rule: ..." in any run and it goes here.

## Step 9. Test and finish
1. Run `python3 data/tools/tailor.py --selftest`, then build and render the `general` slug from the bullet bank. Show the PDF and fix until it passes every check.
2. Set `setup_complete: true`.
3. Tell the user: what is set up, what is still missing, which portals need an account or sign-in, and that they start a run by saying "run shortlisted".
