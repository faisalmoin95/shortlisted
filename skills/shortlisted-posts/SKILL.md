---
name: shortlisted-posts
description: The user's own LinkedIn posts for Shortlisted. Trigger on "write my posts", "plan my LinkedIn content", /shortlisted-posts, or as part of shortlisted-daily. Writes a calendar of posts from the user's real experience, schedules them in LinkedIn's own scheduler, replies to comments, and logs results.
---

# Shortlisted posts

Read `config/shortlisted.yml` (`posts:`), `cv.md`, `config/cv-bullets.json`, `data/shortlisted/WRITING.md`, `data/shortlisted/house-rules.md`, the current calendar in `data/linkedin-posts/` and `data/linkedin-posts/post-log.tsv`.

## Writing a batch
1. One calendar file per month: `data/linkedin-posts/calendar-<YYYY-MM>.md`. Cadence, days and time come from `posts:`. Default: one post a weekday, none at weekends, because a second post within 24 hours tends to cut the first one's reach.
2. Topics come from `posts.topics`. Each post rests on one real thing the user did or saw, drawn from `cv.md` or something they told you. If you need a story you don't have, ask for it; never make one up.
3. Shape: a first line that makes a professional in their field stop scrolling, a short concrete story or observation, one takeaway, and a question people can actually answer. 120 to 250 words. No hashtag walls (3 at most), no emoji lists, nothing from the banned list in WRITING.md.
4. Never name colleagues, clients under NDA, internal figures, salaries or anything the employer would consider confidential.
5. Show the batch to the user the first time. After they approve the style, `posts.require_approval` decides whether later batches are scheduled directly.
6. Schedule with LinkedIn's own scheduler (the clock icon in the post composer). Do not post by hand at the time and do not use third-party schedulers.

## Every run
1. Check the Scheduled list still holds the remaining posts.
2. Open the latest post and read new comments. Reply once to each genuine comment, short and specific to what they said. Job, salary, interview, document or phone questions go to `data/inbox-drafts.md` for the user. Ignore spam.
3. People who comment on or react to the user's posts count as warm contacts for networking; add them to the pipeline.
4. Log date, topic, impressions, reactions and comments in `post-log.tsv`.
5. When 2 or fewer scheduled posts remain, write the next batch and say so in the report.
