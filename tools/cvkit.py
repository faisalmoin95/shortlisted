#!/usr/bin/env python3
"""Shortlisted CV kit: builds, checks and renders one-page tailored CVs and cover letters.
Standalone: needs only Python 3.9+, `pip install playwright pypdf pyyaml` and `playwright install chromium`.

Run from the Shortlisted folder:
  python3 tools/cvkit.py selftest
  python3 tools/cvkit.py build <slug>                       build the HTML and run every check
  python3 tools/cvkit.py render <slug> "<Company> - <Role>" render the PDF into output/Pending/<folder>/
  python3 tools/cvkit.py letter <letter.json>               render a cover letter PDF (see docs in the json example)

Inputs (all yours, none shipped with personal data):
  cv.md                  your full CV in plain markdown: the source of truth for every fact
  config/cv-bullets.json header, roles, bullet bank, required bullets, education, guards
  data/cv-jobs.json      one entry per job slug: title, summary, comp, bullets per role, skills, kw
  config/shortlisted.yml cv_rules (optional; defaults below)
"""
import html, io, json, os, re, sys

ROOT = os.getcwd()
P = lambda *a: os.path.join(ROOT, *a)
BANK, JOBS, CONFIG, CVMD = P('config', 'cv-bullets.json'), P('data', 'cv-jobs.json'), P('config', 'shortlisted.yml'), P('cv.md')
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cv-template.html')
RULES = {'file_name': 'Resume - {full_name}.pdf', 'page_format': 'a4', 'margin_in': 0.6, 'ats_min': 90,
         'keyword_cap': 3, 'fill_min': 92, 'fill_max': 99, 'min_font_pt': 10, 'max_bottom_gap_pt': 15}
PAGE = {'a4': (210 / 25.4, 297 / 25.4), 'letter': (8.5, 11)}


# ---------- loading ----------
def load_rules():
    r = dict(RULES)
    if os.path.exists(CONFIG):
        try:
            import yaml
            r.update((yaml.safe_load(open(CONFIG, encoding='utf-8')) or {}).get('cv_rules') or {})
        except ImportError:
            pass
    return r


def load_json(path, what):
    if not os.path.exists(path):
        sys.exit(f'Missing {path} ({what}). Run the shortlisted-setup skill first.')
    return json.load(open(path, encoding='utf-8'))


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


# ---------- HTML ----------
def md_inline(s):
    s = html.escape(str(s))
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)


def link(url, text):
    return f'<a href="{html.escape(url)}">{html.escape(text)}</a>' if url else html.escape(text)


def build_html(bank, job, rules, slug):
    h = bank['header']
    required = {k: v for k, v in (bank.get('required_bullets') or {}).items() if not k.startswith('_')}
    company_links = h.get('company_links') or {}
    exp_html = []
    for role in bank['roles']:
        keys = list((job.get('bullets') or {}).get(role['key'], []))
        if not keys and role['key'] not in required:
            continue
        for must in required.get(role['key'], []):
            if must not in keys:
                keys.insert(min(1, len(keys)), must)
                print(f'[required] added {must} under {role["company"]}')
        missing = [k for k in keys if k not in bank['bullets']]
        if missing:
            sys.exit(f'Unknown bullet keys under {role["key"]}: {missing}. Add them to config/cv-bullets.json first (facts only).')
        ctx = f'<div class="ctx">{md_inline(role["context"])}</div>' if role.get('context') and job.get('show_context', True) else ''
        lis = ''.join(f'<li>{md_inline(bank["bullets"][k])}</li>' for k in keys)
        exp_html.append(f'<div class="job"><div class="job-head"><span class="company">{link(company_links.get(role["company"]), role["company"])}</span>'
                        f' | <span class="dates">{html.escape(role["dates"])}</span></div>'
                        f'<div class="role">{html.escape(role["role"])}</div>{ctx}<ul>{lis}</ul></div>')
    edu = ''.join(f'<div class="edu">{md_inline(e["title"])}{(" | " + html.escape(e["year"])) if e.get("year") else ""}</div>'
                  for e in bank.get('education', []))
    skills = [(a, b) for a, b in job.get('skills', []) if a.strip().lower() != 'languages']
    langs = next((b for a, b in job.get('skills', []) if a.strip().lower() == 'languages'), bank.get('languages', ''))
    skills_html = ''.join(f'<div class="skill"><strong>{html.escape(a)}:</strong> {md_inline(b)}</div>' for a, b in skills)
    phone = link(h.get('phone_link') or ('tel:' + re.sub(r'[^\d+]', '', h['phone'])), h['phone'])
    li = h.get('linkedin') or {}
    contact = ' | '.join(x for x in [phone, link('mailto:' + h['email'], h['email']),
                                     link(li.get('url'), li.get('display', '')) if li else ''] if x)
    w, ht = PAGE[rules['page_format']]
    tpl = open(TEMPLATE, encoding='utf-8').read()
    out = (tpl.replace('{{PAGE_W}}', f'{w}in').replace('{{PAGE_H}}', f'{ht}in').replace('{{MARGIN}}', f'{rules["margin_in"]}in')
           .replace('{{NAME}}', html.escape(h['full_name'])).replace('{{TITLE}}', html.escape(job['title']))
           .replace('{{CONTACT}}', contact).replace('{{LOCATION}}', html.escape(h.get('location_line', '')))
           .replace('{{SUMMARY}}', md_inline(job['summary'])).replace('{{COMP}}', md_inline(job['comp']))
           .replace('{{EXPERIENCE}}', ''.join(exp_html)).replace('{{EDUCATION}}', edu)
           .replace('{{SKILLS}}', skills_html).replace('{{LANGUAGES}}', md_inline(langs) if langs else ''))
    if not langs:
        out = re.sub(r'<section class="languages">.*?</section>', '', out, flags=re.S)
    path = P('output', f'cv-{slugify(h["full_name"])}-{slug}.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(out)
    return path


# ---------- checks ----------
def visible_text(page_html):
    body = page_html.split('<body', 1)[-1]
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body))).strip()


NUM = re.compile(r'(?<![\w.])(?:[A-Z]{3}\s?)?\d[\d,]*(?:\.\d+)?\s?(?:%|[KkMm]\b)?')


def norm_num(s):
    return re.sub(r'[\s,]', '', s).lower()


def fact_check(text, bank, cvmd):
    """Every number on the CV must exist in cv.md or the bullet bank; every employer and school in cv.md."""
    sources = cvmd + ' ' + ' '.join(bank['bullets'].values()) + ' ' + json.dumps(bank.get('header', {}))
    src_nums = {norm_num(m) for m in NUM.findall(sources)}
    src_plain = norm_num(sources)
    problems = []
    for m in set(NUM.findall(text)):
        n = norm_num(m)
        if len(re.sub(r'\D', '', n)) < 1 or n in src_nums or n in src_plain:
            continue
        problems.append(f'number "{m.strip()}" is not in cv.md or the bullet bank')
    low = cvmd.lower()
    for r in bank['roles']:
        if r['company'].lower() not in low:
            problems.append(f'employer "{r["company"]}" is not in cv.md')
    for e in bank.get('education', []):
        t = re.sub(r'\*', '', e['title']).split(',')[0].strip().lower()
        if t and t not in low:
            problems.append(f'education "{t}" is not in cv.md')
    for g in bank.get('fact_guards', []):
        if g.get('pattern') and re.search(g['pattern'], text.lower()):
            problems.append('fact guard: ' + g.get('message', g['pattern']))
    return problems


def ats_check(text, job):
    """Shortlisted's own ATS-readiness heuristic (not any vendor's score): sections, contact, keywords, title."""
    t = text.lower()
    score, notes = 0, []
    sections = ['summary', 'experience', 'education', 'skills']
    found = [s for s in sections if s in t]
    score += 25 * len(found) / len(sections)
    if len(found) < len(sections):
        notes.append('missing sections: ' + ', '.join(set(sections) - set(found)))
    contact = bool(re.search(r'[\w.+-]+@[\w-]+\.[\w.]+', text)) + bool(re.search(r'\+?\d[\d\s-]{7,}', text))
    score += 7.5 * contact
    kws = [k.strip() for k in job.get('kw', '').split(',') if k.strip()]
    hits = [k for k in kws if k.lower() in t]
    cov = (len(hits) / len(kws) * 100) if kws else 100
    score += 0.45 * cov
    title_words = [w for w in re.findall(r'[a-z]+', job['title'].lower()) if len(w) > 2]
    score += 15 * (sum(w in t for w in title_words) / len(title_words) if title_words else 1)
    return round(score), round(cov), [k for k in kws if k not in hits], notes


def measure(html_path, rules):
    from playwright.sync_api import sync_playwright
    w, h = PAGE[rules['page_format']]
    usable_w, usable_h = (w - 2 * rules['margin_in']) * 96, (h - 2 * rules['margin_in']) * 96
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': int(usable_w), 'height': int(usable_h)})
        pg.emulate_media(media='print')
        pg.goto('file://' + os.path.abspath(html_path))
        r = pg.evaluate('''() => { const el=document.querySelector('.page'); let min=1e9, who='';
          for (const n of el.querySelectorAll('*')) { if (![...n.childNodes].some(c=>c.nodeType===3&&c.textContent.trim())) continue;
            const s=parseFloat(getComputedStyle(n).fontSize); if (s<min){min=s; who=n.tagName.toLowerCase()+'.'+(n.className||'');} }
          return {h: el.getBoundingClientRect().height, min, who}; }''')
        b.close()
    return {'fill': round(r['h'] / usable_h * 100), 'gap_pt': round((usable_h - r['h']) * 0.75), 'min_font_pt': round(r['min'] * 0.75, 1),
            'smallest': r['who']}


def build(slug):
    rules, bank = load_rules(), load_json(BANK, 'your CV fact bank')
    jobs = load_json(JOBS, 'per-job CV plans')
    if slug not in jobs:
        sys.exit(f'No job "{slug}" in data/cv-jobs.json. Add it first.')
    job = jobs[slug]
    path = build_html(bank, job, rules, slug)
    text = visible_text(open(path, encoding='utf-8').read())
    cvmd = open(CVMD, encoding='utf-8').read() if os.path.exists(CVMD) else ''
    if not cvmd:
        print('WARNING: cv.md is missing; facts cannot be checked.')
    fails = []
    print(f'##### {slug}  ->  {os.path.relpath(path)}')
    probs = fact_check(text, bank, cvmd)
    print('facts: ' + ('OK' if not probs else 'BLOCKED\n  - ' + '\n  - '.join(probs)))
    fails += ['facts'] if probs else []
    score, cov, missing, notes = ats_check(text, job)
    print(f'ATS readiness {score} (min {rules["ats_min"]}) | keyword coverage {cov}% | missing {missing}' + (f' | {notes}' if notes else ''))
    fails += ['ats'] if score < rules['ats_min'] else []
    kws = [k.strip() for k in job.get('kw', '').split(',') if k.strip()]
    counts = sorted(((k, text.lower().count(k.lower())) for k in kws), key=lambda x: -x[1])
    over = [(k, n) for k, n in counts if n > int(rules['keyword_cap'])]
    print(f'keyword use (cap {rules["keyword_cap"]}): {counts[:5]}' + (f'  OVER CAP {over}' if over else ''))
    fails += ['keywords'] if over else []
    bad = [w for w in bank.get('banned_phrases', []) if w.lower() in text.lower()]
    print('banned phrases: ' + (str(bad) if bad else 'none'))
    fails += ['banned'] if bad else []
    try:
        m = measure(path, rules)
        ok_fill = rules['fill_min'] <= m['fill'] <= rules['fill_max']
        print(f"page fill {m['fill']}% (target {rules['fill_min']}-{rules['fill_max']}) | empty at bottom {m['gap_pt']}pt | "
              f"smallest text {m['min_font_pt']}pt ({m['smallest']})")
        fails += [] if ok_fill else ['fill']
        fails += ['font'] if m['min_font_pt'] < rules['min_font_pt'] else []
    except Exception as e:
        print('page fill: could not measure (' + str(e).splitlines()[0] + '). Run: playwright install chromium')
        fails.append('measure')
    print('RESULT: ' + ('PASS' if not fails else 'FIX ' + ', '.join(fails)))
    return path, not fails


# ---------- PDF ----------
def to_pdf(html_path, pdf_path, rules, title_suffix, name):
    from playwright.sync_api import sync_playwright
    import pypdf
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.goto('file://' + os.path.abspath(html_path))
        m = f'{rules["margin_in"]}in'
        pg.pdf(path=pdf_path, format='A4' if rules['page_format'] == 'a4' else 'Letter', print_background=True,
               margin={'top': m, 'bottom': m, 'left': m, 'right': m})
        b.close()
    r = pypdf.PdfReader(pdf_path)
    w = pypdf.PdfWriter()
    for page in r.pages:
        w.add_page(page)
    w.add_metadata({'/Title': f'{name} - {title_suffix}', '/Author': name, '/Producer': name, '/Creator': name})
    buf = io.BytesIO(); w.write(buf); open(pdf_path, 'wb').write(buf.getvalue())
    data = open(pdf_path, 'rb').read()
    marks = sorted(set(x.decode().lower() for x in re.findall(rb'(?i)chromium|skia|headless|playwright|claude|anthropic|openai', data)))
    return len(pypdf.PdfReader(pdf_path).pages), marks


def render(slug, folder):
    path, ok = build(slug)
    if not ok:
        sys.exit('Not rendered: fix the items above first.')
    rules, bank = load_rules(), load_json(BANK, 'your CV fact bank')
    name = bank['header']['full_name']
    pdf = P('output', 'Pending', folder, rules['file_name'].format(full_name=name))
    pages, marks = to_pdf(path, pdf, rules, 'CV', name)
    print(f'pages: {pages}' + ('' if pages == 1 else '  FIX: must be 1'))
    print('tool fingerprints in PDF: ' + (str(marks) if marks else 'none'))
    print('PDF: ' + os.path.relpath(pdf))
    if pages != 1 or marks:
        sys.exit(1)


def letter(spec_path):
    """Cover letter from a json: {"slug": ..., "folder": "<Company> - <Role>", "date": ..., "to": ..., "paragraphs": [...]}"""
    rules, bank = load_rules(), load_json(BANK, 'your CV fact bank')
    spec = json.load(open(spec_path, encoding='utf-8'))
    h = bank['header']
    cvmd = open(CVMD, encoding='utf-8').read() if os.path.exists(CVMD) else ''
    body = ' '.join(spec['paragraphs'])
    probs = [p for p in fact_check(body, bank, cvmd) if p.startswith('number')]
    if probs:
        sys.exit('Letter blocked:\n  - ' + '\n  - '.join(probs))
    w, ht = PAGE[rules['page_format']]
    contact = ' | '.join([link(h.get('phone_link') or 'tel:' + re.sub(r'[^\d+]', '', h['phone']), h['phone']), link('mailto:' + h['email'], h['email'])])
    paras = ''.join(f'<p>{md_inline(x)}</p>' for x in spec['paragraphs'])
    doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>@page{{size:{w}in {ht}in}} body{{font-family:Arial,Helvetica,"Liberation Sans",sans-serif;'
           f'font-size:11pt;line-height:1.45;color:#111}} h1{{font-size:18pt;margin:0}} .c{{font-size:10pt;margin:2pt 0 18pt}} a{{color:#0645AD}}</style></head>'
           f'<body><div class="page"><h1>{html.escape(h["full_name"])}</h1><div class="c">{contact}</div><p>{html.escape(spec.get("date", ""))}</p>'
           f'<p>{html.escape(spec.get("to", "Dear Hiring Team,"))}</p>{paras}<p>Best regards,<br>{html.escape(h["full_name"])}</p></div></body></html>')
    hp = P('output', f'letter-{spec.get("slug", "x")}.html'); open(hp, 'w', encoding='utf-8').write(doc)
    pdf = P('output', 'Pending', spec['folder'], f'Cover Letter - {h["full_name"]}.pdf')
    pages, marks = to_pdf(hp, pdf, rules, 'Cover Letter', h['full_name'])
    print(f'pages {pages} | fingerprints {marks or "none"} | PDF: {os.path.relpath(pdf)}')


def selftest():
    ok = True
    for f, what in [(BANK, 'config/cv-bullets.json'), (JOBS, 'data/cv-jobs.json'), (CVMD, 'cv.md'), (TEMPLATE, 'tools/cv-template.html')]:
        if not os.path.exists(f):
            print(f'MISSING {what}'); ok = False
    for mod, pip in [('playwright', 'playwright'), ('pypdf', 'pypdf'), ('yaml', 'pyyaml')]:
        try:
            __import__(mod)
        except ImportError:
            print(f'MISSING python package: pip install {pip}'); ok = False
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch().close()
    except Exception as e:
        print('MISSING browser for PDFs: run  playwright install chromium  (' + str(e).splitlines()[0][:120] + ')'); ok = False
    print('selftest OK' if ok else 'selftest FAILED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help', 'help'):
        print(__doc__); sys.exit(0)
    cmd = a[0]
    if cmd == 'selftest':
        selftest()
    elif cmd == 'build' and len(a) == 2:
        sys.exit(0 if build(a[1])[1] else 1)
    elif cmd == 'render' and len(a) == 3:
        render(a[1], a[2])
    elif cmd == 'letter' and len(a) == 2:
        letter(a[1])
    else:
        print(__doc__); sys.exit(2)
