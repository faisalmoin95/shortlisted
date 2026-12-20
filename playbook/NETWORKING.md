# Networking side-line

Goal: grow connections that matter for the user's next job, then build real familiarity over months before ever asking for a referral. Referred candidates convert to hires several times more often than cold applicants, but only when the person referring actually knows the candidate.

## 1. Who to connect with
Fill the specifics in `config/shortlisted.yml` under `networking:`.
- **A. Ex-colleagues** now at target companies (People search, filtered by past company and current company).
- **B. Alumni** of the user's schools, programmes and professional bodies.
- **C. Heads of the user's function** at target companies (Head of Finance, Engineering Manager, Head of HR...). They can refer, but only once they know the user.
- **D. HR and talent acquisition** at target companies: connect only, never message. Read their posts for hiring news.
- **E. Recruiters and headhunters** in the user's market. Real agencies are paid by employers; anyone asking the user for a fee is a scam: skip.
- **F. Founders and leaders** of small and mid-size companies with the problems the user solves.
Target companies: everything in `external-sites.tsv` and `applications.md`, plus `networking.target_companies`. Priority industries (`networking.priority_industries`) get about half of each day's invites when enough good profiles exist.

## 2. Volume and safety (hard limits)
- One shared ledger, `data/invite-ledger.tsv`, for every invite from every task. Count from it before every invite; never from memory.
- Caps: `networking.daily_invite_cap` (default 20) per day and `networking.weekly_invite_cap` (default 80) per rolling 7 days, across application and networking invites combined. LinkedIn's own limit is roughly 100 a week for most accounts and lower for new or low-acceptance ones. Application invites take priority.
- Cold invites to 2nd and 3rd degree only, preferring people with a shared employer, school, group or mutual connection.
- Natural pace: spread invites through the run, never in a burst.
- Acceptance under 30 percent over a week: slow down and tighten targeting.
- Any warning, restriction, weekly-limit notice or verification screen: stop all invites for 7 days, log it in `networking-stats.tsv`, tell the user.
- Never import contacts, never use third-party automation tools or a VPN.
- If the monthly goal can only be met by breaking these limits, the limits win. Report the shortfall.

## 3. Engagement phase
- Day 0: blank invite.
- After accept: one comment on one of their posts within 3 days.
- Then one genuine interaction every 1 to 2 weeks: a comment, a reply, congratulations on a move.
- No CV, no job ask, no "pass my name on" in this phase. Category D never gets a message.
- After `networking.months_before_ask` (default 3) and at least 4 interactions, a person becomes eligible for an ask, and only for a specific open role that fits the user.

## 4. First message after accept (A, B, C, E, F; drafted, held for approval unless turned off)
2 to 4 sentences, different every time, facts only from `cv.md`:
1. One true, specific detail about them or their post.
2. Real shared ground: same employer, school, sector, tools, problem.
3. One small question about how they handled something, or how they got where they are.
4. Optionally: "happy to take 10 minutes whenever suits you".
Founders (F): open with a problem they likely have and one number from the user's bullet bank that shows the user solves it. Offer help, not a job ask.
Recruiters (E): state the lane in one line (title, city, one credential), ask what they are placing. No fee talk.

## 5. The referral ask
Only for a specific open role that matches: "I saw the <role> opening and it lines up closely with what I do: <one line>. Would you be comfortable mentioning me to the hiring team?" Draft, hold for approval, attach nothing until they ask.

## 6. Comments
Read the whole post first. Appreciate their specific idea, then add one short thought of the user's own that extends it: an angle, consequence or distinction they didn't state. 2 sentences, 3 at most. Never correct or outshine the author. No job ask, pitch, role or CV mention. One comment per profile per day across all tasks. If the post is about the user's own field, comment on the substance.

## 7. Dedupe (before every invite, comment or message)
Search the slug in `invite-ledger.tsv`, `outreach-log.tsv`, `networking-pipeline.tsv` and `comment-engagement-log.tsv`. Already invited, pending or connected: no new invite. Same person, one history: an application contact who is also a networking target gets one pipeline row. Never two text messages to the same person within 7 days across all tasks.

## 8. Tracking files
- `networking-pipeline.tsv`: date_invited, name, slug, company, title, category, degree, shared_ground, industry, priority_lane, accepted_date, interactions, last_interaction, stage (invited, engaging, eligible, asked, referred, dead), notes.
- `networking-stats.tsv`: date, invites_networking, invites_applications, accepted, total_connections, month_to_date, monthly_goal, warnings.
- `networking-drafts.md`: messages awaiting approval.
- Research day: review acceptance by category, adjust targeting, list people who reached the ask window.
