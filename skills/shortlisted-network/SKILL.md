---
name: shortlisted-network
description: LinkedIn networking side-line for Shortlisted. Trigger on "run networking", /shortlisted-network, or as step 5 of shortlisted-daily. Grows relevant connections within safe daily and weekly caps, engages for months before any referral ask, drafts first messages for approval, and tracks everything in a shared ledger.
---

# Shortlisted networking

Read `data/shortlisted/NETWORKING.md` in full before doing anything; it holds the rules. Then read `config/shortlisted.yml` (`networking:` section), `data/shortlisted/WRITING.md`, `data/shortlisted/house-rules.md`, and the state files: `data/invite-ledger.tsv`, `data/networking-pipeline.tsv`, `data/networking-stats.tsv`, `data/comment-engagement-log.tsv`, `data/outreach-log.tsv`.

## Each run
1. **Safety check first.** If `data/networking-stats.tsv` records a LinkedIn warning, a weekly-limit notice or a human-verification screen in the last 7 days, send no invites this run; do steps 3 and 4 only and say so in the report.
2. **Accepted invites since the last run.** Log the accept date in the pipeline. Within 3 days, engage with one of their recent posts (step 4 rules).
3. **New invites, up to the caps.** Count today's rows and the last 7 days' rows in `invite-ledger.tsv` across both tasks (application invites and networking). Application invites come first; networking uses what is left of `networking.daily_invite_cap` and `networking.weekly_invite_cap`. Work through the categories in NETWORKING.md section 1 in rotation, priority industries first. Before every invite, dedupe the slug across all four logs. Blank invites unless the user configured notes. Space them out with natural pauses. Append the ledger row immediately after each invite.
4. **Engagement.** 5 to 10 comments on posts by people in the `engaging` stage, never two on the same person in one day, never one on a post you haven't read in full. If `networking.comments_need_approval` is true, write them to `data/networking-drafts.md` instead of posting.
5. **First messages.** For each new accept in categories A, B, C, E or F (never D, the HR and talent people), draft a first message into `data/networking-drafts.md`. Do not send unless the user approved it or turned approval off.
6. **Referral asks.** List people who have reached `networking.months_before_ask` and at least 4 genuine interactions and who work where a matching role is open. Draft the ask; hold it for approval.
7. **Update** `networking-pipeline.tsv` and `networking-stats.tsv`.
8. **Report** one line: invites today / cap, this week / cap, accepts, month to date against the goal, priority-lane share, and anything that needs the user.

## Never
Import contacts, use third-party automation tools or a VPN, invite anyone a log already holds, message the same person twice within 7 days, pitch or attach a CV before the person has engaged, invent a fact about the user, or keep going after LinkedIn shows any warning.
