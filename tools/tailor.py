#!/usr/bin/env python3
"""Shortlisted CV builder. Builds a one-page tailored CV for one job from your fact bank,
using career-ops' own builders and checkers, then renders a clean PDF.

Run from the career-ops folder root:
  python3 data/tools/tailor.py --selftest
  python3 data/tools/tailor.py <slug> [<slug> ...]          build + check (HTML)
  python3 data/tools/tailor.py --render <slug> "<Company> - <Role>"   render PDF into output/Pending/<folder>/

Inputs:
  config/cv-bullets.json         header, roles, bullet bank, required bullets, education, guards
  data/shortlisted/cv-jobs.json  one entry per job slug (title, summary, comp, bullets per role, skills, kw)
  config/shortlisted.yml         cv_rules (optional; defaults below)
Content comes only from these files. Nothing is invented here.
"""
import json, os, re, shutil, subprocess, sys

BULLETS_FILE = 'config/cv-bullets.json'
JOBS_FILE = 'data/shortlisted/cv-jobs.json'
CONFIG_FILE = 'config/shortlisted.yml'
RULES = {'file_name': 'Resume - {full_name}.pdf', 'page_format': 'a4', 'ats_min': 95, 'keyword_cap': 3,
         'fill_min': 92, 'fill_max': 99, 'max_bottom_gap_pt': 15}


def load_rules():
    if not os.path.exists(CONFIG_FILE):
        return RULES
    rules = dict(RULES)
    try:
        import yaml  # optional
        cfg = yaml.safe_load(open(CONFIG_FILE, encoding='utf-8')) or {}
        rules.update(cfg.get('cv_rules') or {})
    except ImportError:
        txt = open(CONFIG_FILE, encoding='utf-8').read()
        block = re.search(r'^cv_rules:\s*\n((?:[ \t]+.*\n?)*)', txt, re.M)
        if block:
            for k, v in re.findall(r'^\s+(\w+):\s*"?([^"#\n]+?)"?\s*(?:#.*)?$', block.group(1), re.M):
                rules[k] = int(v) if v.isdigit() else v
    return rules


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def run(cmd):
    r = subprocess.run(cmd, shell=True, env=dict(os.environ), capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


def tmpdir():
    d = os.environ.get('TAILOR_TMP') or os.path.join('/tmp', 'tailor_' + str(os.getuid() if hasattr(os, 'getuid') else 'u'))
    os.makedirs(d, exist_ok=True)
    return d


def load():
    bank = json.load(open(BULLETS_FILE, encoding='utf-8'))
    jobs = json.load(open(JOBS_FILE, encoding='utf-8')) if os.path.exists(JOBS_FILE) else {}
    return bank, jobs


def build(slug, bank, job, rules):
    h = bank['header']
    required = {k: v for k, v in (bank.get('required_bullets') or {}).items() if not k.startswith('_')}
    exp = []
    for role in bank['roles']:
        keys = list((job.get('bullets') or {}).get(role['key'], []))
        if not keys and role['key'] not in required:
            continue
        for must in required.get(role['key'], []):
            if must not in keys:
                keys.insert(min(1, len(keys)), must)
                print(f'[required] {slug}: added {must} under {role["company"]}')
        missing = [k for k in keys if k not in bank['bullets']]
        if missing:
            sys.exit(f'Unknown bullet keys for {role["key"]}: {missing}. Add them to {BULLETS_FILE} first (facts only).')
        e = {'company': role['company'], 'role': role['role'], 'dates': role['dates'],
             'bullets': [bank['bullets'][k] for k in keys]}
        if role.get('context') and job.get('show_context', True):
            e['context'] = role['context']
        exp.append(e)
    payload = {
        'lang': job.get('lang', 'en'), 'page_format': rules['page_format'],
        'candidate': {'name': h['full_name'], 'title': job['title'], 'phone': h['phone'], 'email': h['email'],
                      'linkedin': h['linkedin'], 'location': h['location_line']},
        'sections': {'summary': 'Professional Summary', 'competencies': 'Core Competencies',
                     'experience': 'Work Experience', 'education': 'Education', 'skills': 'Skills'},
        'summary': job['summary'], 'competencies': job['comp'], 'experience': exp,
        'education': bank.get('education', []),
        'skills': [{'category': a, 'items': b} for a, b in job.get('skills', []) if a.strip().lower() != 'languages'],
    }
    langs = [b for a, b in job.get('skills', []) if a.strip().lower() == 'languages'] or [bank.get('languages', '')]
    if langs[0]:
        payload['sections']['interests'] = 'Languages'
        payload['interests'] = [langs[0]]  # own section so parsers find it
    js = os.path.join(tmpdir(), f'cv-{slugify(h["full_name"])}-{slug}.json')
    json.dump(payload, open(js, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return js


def html_path(bank, slug):
    return f'output/cv-{slugify(bank["header"]["full_name"])}-{slug}.html'


def check(slug, bank, job, rules):
    js = build(slug, bank, job, rules)
    html = html_path(bank, slug)
    rc, tpl = run('node cv-templates.mjs resolve cv')
    tpl = tpl.strip().splitlines()[-1] if tpl.strip() else ''
    out = [f'##### {slug}']
    steps = [f'node verify-cv-structure.mjs {js}', f'node cv-title-check.mjs {js} --summary',
             f'node build-cv-html.mjs {js} {html} {tpl}'.strip(), f'node data/tools/cv-links.mjs {html}',
             f'node verify-cv-facts.mjs {html}']
    for c in steps:
        if not os.path.exists(c.split()[1]):
            out.append(f'[skip] {c.split()[1]} not found in this career-ops version')
            continue
        rc, o = run(c)
        out.append(f'[{rc}] {c.split()[1]}: ' + ' / '.join([l for l in o.strip().splitlines() if l.strip()][-3:])[:400])
    if not os.path.exists(html):
        print('\n'.join(out)); sys.exit('HTML was not built; fix the errors above.')
    rc, o = run(f'node verify-ats.mjs {html} --keywords "{job.get("kw", "")}" --json')
    try:
        j = json.loads(o[o.find('{'):])
        kc = j.get('keywordCoverage') or {}
        score = j.get('score')
        out.append(f"ATS {score} (min {rules['ats_min']}) | coverage {kc.get('percent', kc.get('coverage'))} | missing {kc.get('missing')}")
    except Exception:
        out.append('ATS: could not parse verify-ats output: ' + o[:300])
    rc, o = run(f'node data/tools/cv-page-fill.mjs {html} --format={rules["page_format"]}')
    out.append(f'fill (target {rules["fill_min"]}-{rules["fill_max"]}%): ' + o.strip()[-300:])
    body = open(html, encoding='utf-8').read()
    txt = re.sub(r'<[^>]+>', ' ', body.split('<body', 1)[-1]).lower()
    kws = [k.strip() for k in job.get('kw', '').split(',') if k.strip()]
    counts = sorted(((k, txt.count(k.lower())) for k in kws), key=lambda x: -x[1])
    over = [(k, n) for k, n in counts if n > int(rules['keyword_cap'])]
    out.append(f'keywords (cap {rules["keyword_cap"]}): top {counts[:4]}' + (f' OVER CAP {over}' if over else ' OK'))
    bad = [w for w in bank.get('banned_phrases', []) if w.lower() in txt]
    out.append('banned phrases: ' + (str(bad) if bad else 'none'))
    for g in bank.get('fact_guards', []):
        if 'pattern' in g and re.search(g['pattern'], txt):
            out.append(f"FACT GUARD BROKEN: {g.get('message', g['pattern'])}")
    print('\n'.join(out))


def render(slug, folder, bank, rules):
    html = html_path(bank, slug)
    if not os.path.exists(html):
        sys.exit(f'{html} not found; run: python3 data/tools/tailor.py {slug}')
    d = os.path.join('output', 'Pending', folder)
    os.makedirs(d, exist_ok=True)
    pdf = os.path.join(d, rules['file_name'].format(full_name=bank['header']['full_name']))
    rc, o = run(f'node generate-pdf.mjs "{html}" "{pdf}" --format={rules["page_format"]} --max-pages=1 --strict-pages')
    print(f'[{rc}] render: ' + ' / '.join([l for l in o.strip().splitlines() if l.strip()][-4:])[:800])
    if rc != 0 or not os.path.exists(pdf):
        sys.exit('PDF not rendered. Fix the problem above (a fact-check failure means a bullet says something cv.md does not support).')
    rc, o = run(f'python3 data/tools/clean-pdf-meta.py "{pdf}"'); print(f'[{rc}] metadata: {o.strip()[-200:]}')
    rc, o = run(f'python3 data/tools/pdf-bottom-gap.py "{pdf}" --max-gap={rules["max_bottom_gap_pt"]}'); print(f'[{rc}] bottom gap: {o.strip()}')
    rc, o = run(f'pdfinfo "{pdf}"')
    print('pdfinfo: ' + ' | '.join(l for l in o.splitlines() if l.split(':')[0] in ('Pages', 'Title', 'Author', 'Creator', 'Producer')))
    data = open(pdf, 'rb').read()
    print('tool fingerprints: ' + (str(sorted(set(m.decode().lower() for m in re.findall(rb'(?i)chromium|skia|headless|claude|anthropic|openai', data)))) or 'none'))
    print('links: ' + str(sorted(set(u.decode('latin-1') for u in re.findall(rb'/URI\s*\(([^)]+)\)', data)))))
    rc, o = run(f'pdftotext "{pdf}" - | grep -c "\\*\\*"'); print('literal ** left in text: ' + o.strip())
    print('PDF: ' + pdf)


def selftest():
    ok = True
    for f in ['build-cv-html.mjs', 'generate-pdf.mjs', 'verify-ats.mjs', 'cv-templates.mjs']:
        if not os.path.exists(f):
            print(f'MISSING career-ops file: {f} (run from the career-ops folder root)'); ok = False
    for f in [BULLETS_FILE, JOBS_FILE, 'data/tools/cv-links.mjs', 'data/tools/cv-page-fill.mjs',
              'data/tools/pdf-bottom-gap.py', 'data/tools/clean-pdf-meta.py']:
        if not os.path.exists(f):
            print(f'MISSING: {f} (run install, then shortlisted-setup)'); ok = False
    for b in ['node', 'pdfinfo', 'pdftotext']:
        if not shutil.which(b):
            print(f'MISSING program: {b}' + (' (poppler-utils)' if b.startswith('pdf') else '')); ok = False
    try:
        import pypdf  # noqa: F401
    except ImportError:
        print('MISSING python package: pypdf (pip install pypdf)'); ok = False
    print('selftest OK' if ok else 'selftest FAILED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        print(__doc__); sys.exit(0)
    if a[0] == '--selftest':
        selftest()
    rules = load_rules()
    bank, jobs = load()
    if a[0] == '--render':
        if len(a) < 3:
            sys.exit('usage: tailor.py --render <slug> "<Company> - <Role>"')
        render(a[1], a[2], bank, rules)
    else:
        for slug in a:
            if slug not in jobs:
                sys.exit(f'No job "{slug}" in {JOBS_FILE}. Add it first.')
            check(slug, bank, jobs[slug], rules)
