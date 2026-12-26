#!/usr/bin/env python3
"""Shortlisted duplicate and closed-listing checks. Run from the Shortlisted folder.

  python3 tools/dedupe.py check --company "Acme LLC" --title "Sr. Accountant (Dubai)" --location "Dubai" [--portal linkedin --id 123]
      -> NEW, DUPLICATE <where>, or LIKELY-DUPLICATE <where> (exit 0 / 1 / 2)
  python3 tools/dedupe.py closed [--deadline 2026-01-31] < page.txt
      -> CLOSED <reason> or OPEN (exit 1 / 0). Pipe in the job page's visible text.
      The phrase list is English only. For any language, read the closing date on the page
      and pass it as --deadline YYYY-MM-DD.

A job is the same job when the company matches (legal suffixes ignored), the titles match after
normalising (abbreviations, punctuation, city names, "urgent/hiring" noise removed), and the
locations match. Titles and companies in any script are compared, but not translated: the same role
advertised in two languages is not matched. If one side has no location, it is reported as LIKELY-DUPLICATE for the agent to judge.
Searches data/seen-jobs.tsv and data/applications.md, so a role seen on LinkedIn is caught on Indeed
or a local board even with a different URL and a slightly different title.
"""
import argparse, csv, datetime, os, re, sys, unicodedata

SEEN, APPS = os.path.join('data', 'seen-jobs.tsv'), os.path.join('data', 'applications.md')
LEGAL = r'\b(llc|l\.l\.c|ltd|limited|inc|co|company|corp|corporation|plc|est|establishment|wll|w\.l\.l|fze|fzco|fzllc|sa|gmbh|bv|pvt|private|group|holding|holdings|the)\b'
ABBR = {'sr': 'senior', 'snr': 'senior', 'jr': 'junior', 'jnr': 'junior', 'acct': 'accountant', 'accts': 'accounts', 'mgr': 'manager',
        'asst': 'assistant', 'exec': 'executive', 'admin': 'administrator', 'ap': 'accounts payable', 'ar': 'accounts receivable',
        'gl': 'general ledger', 'fp&a': 'fpa', 'hrbp': 'hr business partner'}
NOISE = r'\b(urgent|urgently|hiring|required|needed|wanted|vacancy|job|opening|immediate|joiner|joining|asap|apply now|full time|full-time|permanent|contract|f/m|m/f|m/f/d)\b'
CLOSED = [r'no longer accepting applications', r'this job (?:has )?expired', r'job (?:has been |is )?closed', r'position (?:has been |is )?filled',
          r'(?:posting|listing|vacancy|job) (?:is )?no longer (?:available|active|open)', r'applications? (?:are |is )?closed',
          r'this (?:position|role|job) (?:is )?no longer available', r'we are no longer (?:hiring|recruiting) for this',
          r'the (?:closing|application) date has passed', r'job not found', r'this job is no longer open']


def fold(s):
    """Lower-case and unify spelling variants without losing any script."""
    s = unicodedata.normalize('NFD', unicodedata.normalize('NFKC', s or '').casefold())
    # drop Latin/Greek/Cyrillic accents, Arabic vowel marks and tatweel, zero-width joiners
    s = re.sub(r'[\u0300-\u036f\u064b-\u065f\u0670\u0640\u200b-\u200f]', '', s)
    return unicodedata.normalize('NFC', s)


def words(s):
    """Keep letters, combining marks (vowel signs in Bangla, Hindi, Thai...), digits and &."""
    return ''.join(c if c == '&' or unicodedata.category(c)[0] in 'LMN' else ' ' for c in s).split()


def norm_company(s):
    s = ' '.join(words(fold(s).replace('.', '')))
    return re.sub(r'\s+', ' ', re.sub(LEGAL, ' ', s)).strip()


def norm_title(s, cities=()):
    s = fold(s)
    s = re.sub(r'\(.*?\)|\[.*?\]|【.*?】', ' ', s)
    for c in cities:
        if c:
            s = re.sub(r'(?<!\w)' + re.escape(fold(c)) + r'(?!\w)', ' ', s)
    s = re.sub(NOISE, ' ', s)
    s = s.replace('fp&a', 'fpa')
    toks = [ABBR.get(t, t) for t in words(s) if not t.isdigit()]
    return set(' '.join(toks).split()) - {'and', 'of', 'for', 'the', 'a', 'in', 'at', 'to', 'with'}


def norm_loc(s):
    s = fold(s)
    if 'remote' in s:
        return 'remote'
    return re.split(r'[,|/\u060c\u3001-]', s)[0].strip()


def same_title(a, b):
    if not a or not b:
        return False
    return a == b or a <= b or b <= a or len(a & b) / len(a | b) >= 0.75


def rows():
    out = []
    if os.path.exists(SEEN):
        with open(SEEN, encoding='utf-8') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                out.append(('seen-jobs.tsv', r.get('portal', ''), r.get('job_id', ''), r.get('company', ''), r.get('title', ''),
                            r.get('location', ''), r.get('date', ''), r.get('decision', '')))
    if os.path.exists(APPS):
        head = None
        for line in open(APPS, encoding='utf-8'):
            if not line.startswith('|') or set(line.strip()) <= set('|-: '):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            low = [c.lower() for c in cells]
            if 'company' in low and head is None:
                head = low; continue
            if head:
                g = lambda k: cells[head.index(k)] if k in head and head.index(k) < len(cells) else ''
                out.append(('applications.md', g('portal'), '', g('company'), g('role') or g('title'), g('location'), g('date'), g('status')))
    return out


def check(a):
    loc = norm_loc(a.location)
    cities = [a.location.split(',')[0].strip()] if a.location else []
    comp, title = norm_company(a.company), norm_title(a.title, cities)
    likely = None
    for src, portal, jid, c, t, l, d, dec in rows():
        if a.portal and a.id and portal == a.portal and jid == a.id:
            print(f'DUPLICATE same {portal} id {jid} in {src} ({d}, {dec})'); return 1
        if norm_company(c) != comp or not same_title(title, norm_title(t, cities + [l.split(',')[0].strip()] if l else cities)):
            continue
        l2 = norm_loc(l)
        where = f'{src}: {c} | {t} | {l or "no location"} | {portal} {jid} | {d} {dec}'.strip()
        if loc and l2 and loc == l2:
            print('DUPLICATE ' + where); return 1
        if not loc or not l2:
            likely = likely or where
    if likely:
        print('LIKELY-DUPLICATE (one side has no location) ' + likely); return 2
    print('NEW'); return 0


def closed(deadline=''):
    text = re.sub(r'\s+', ' ', sys.stdin.read().lower())
    if deadline and datetime.date.fromisoformat(deadline) < datetime.date.today():
        print('CLOSED deadline passed ' + deadline); return 1
    for p in CLOSED:
        m = re.search(p, text)
        if m:
            print('CLOSED ' + m.group(0)); return 1
    print('OPEN'); return 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('check')
    c.add_argument('--company', required=True); c.add_argument('--title', required=True)
    c.add_argument('--location', default=''); c.add_argument('--portal', default=''); c.add_argument('--id', default='')
    sub.add_parser('closed').add_argument('--deadline', default='')
    a = ap.parse_args()
    sys.exit(check(a) if a.cmd == 'check' else closed(a.deadline))
