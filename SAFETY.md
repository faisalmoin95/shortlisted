# Safety and limits

Shortlisted acts in your name, on your accounts. These limits are built into the skills and the RUNBOOK. You can tighten them in `config/shortlisted.yml`; loosening the hard ones defeats their purpose.

## It never
- Types a password, a one-time code, or creates an account. You sign in yourself.
- Solves or works around CAPTCHAs, "verify you are human" pages or bot checks.
- Sends government ID numbers, bank or card details, or copies of documents.
- Invents anything on your CV or in a message: every fact comes from your own fact bank and saved answers.
- Accepts an interview slot, books a call, or answers salary, document or phone questions without your yes.
- Replies to anyone asking you for a fee.
- Imports your contacts, uses third-party LinkedIn automation tools, or a VPN.

## LinkedIn limits
- Invites from all tasks share one ledger and one cap: 20 a day and 80 in any 7 days by default. LinkedIn's own weekly limit is around 100 for most accounts and lower for new ones.
- Invites are spread out at a human pace, never sent in a burst.
- Acceptance under 30 percent over a week: it slows down and tightens targeting.
- Any warning, restriction, weekly-limit notice or verification screen: all invites stop for 7 days and you are told.
- One comment per person per day, never on a post it hasn't read in full. No two messages to the same person within 7 days.
- No referral ask until you've engaged with someone for months (3 by default) and only for a specific open role.

## Approvals (defaults)
| Action | Default |
|---|---|
| Easy Apply with a tailored CV | Your trigger phrase approves the run's applications |
| Company-site applications | Listed for you to pick (`automation.auto_submit_external: false`) |
| Recruiter replies | Always drafted for approval |
| Intro messages, first networking messages, referral asks | Drafted for approval |
| Comments on others' posts | Drafted for approval (`networking.comments_need_approval: true`) |
| Your own posts | First batch approved by you; later batches per `posts.require_approval` |
| Email applications | Sent from your mail, template-only, max 10 a run |

## Terms of service
LinkedIn's User Agreement prohibits automated activity, and other job sites have similar terms. Even at conservative limits there is a risk of restriction. You decide whether to accept that risk. Use it on your own account only.
