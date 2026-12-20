#!/usr/bin/env python3
"""Strip producer/creator metadata from CV and cover-letter PDFs so they show only the candidate's
name, with no trace of the browser engine or AI tool that rendered them. Rewrites in place.
Usage: python3 data/tools/clean-pdf-meta.py <pdf> [<pdf> ...]
Name comes from config/cv-bullets.json header.full_name (or --name="Full Name")."""
import io, json, os, sys
import pypdf
args = [a for a in sys.argv[1:] if not a.startswith('--name=')]
name = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--name=')), None)
if not name and os.path.exists('config/cv-bullets.json'):
    name = json.load(open('config/cv-bullets.json', encoding='utf-8'))['header']['full_name']
if not args or not name: sys.exit(__doc__)
for f in args:
    r = pypdf.PdfReader(f); w = pypdf.PdfWriter()
    for p in r.pages: w.add_page(p)
    w._info = None
    is_cover = 'cover' in os.path.basename(f).lower()
    w.add_metadata({'/Title': f'{name} - {"Cover Letter" if is_cover else "CV"}', '/Author': name})
    b = io.BytesIO(); w.write(b); open(f, 'wb').write(b.getvalue())
    print('cleaned:', f)
