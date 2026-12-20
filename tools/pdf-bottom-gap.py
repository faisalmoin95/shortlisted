#!/usr/bin/env python3
"""Pass (exit 0) only if the PDF is one page and the empty space between the last line of text
and the bottom margin is under one text line.
Usage: python3 data/tools/pdf-bottom-gap.py "<cv.pdf>" [--margin-in=0.6] [--max-gap=15]"""
import re, subprocess, sys
if len(sys.argv) < 2: sys.exit(__doc__)
arg = lambda n, d: float(next((a.split('=')[1] for a in sys.argv[2:] if a.startswith(f'--{n}=')), d))
margin, limit = arg('margin-in', 0.6) * 72, arg('max-gap', 15)
info = subprocess.run(['pdfinfo', sys.argv[1]], capture_output=True, text=True).stdout
pages = int(re.search(r'Pages:\s+(\d+)', info).group(1))
if pages != 1: print(f'FAIL: {pages} pages'); sys.exit(1)
x = subprocess.run(['pdftotext', '-f', '1', '-l', '1', '-bbox', sys.argv[1], '-'], capture_output=True, text=True).stdout
ys = [float(v) for v in re.findall(r'yMax="([\d.]+)"', x)]
h = float(re.search(r'<page width="[\d.]+" height="([\d.]+)"', x).group(1))
empty = (h - margin) - max(ys)
ok = empty <= limit
print(f"{'OK' if ok else 'FAIL'}: {empty:.0f}pt empty above the bottom margin ({empty / (h - 2 * margin) * 100:.1f}% of the text area); limit {limit:.0f}pt")
sys.exit(0 if ok else 1)
