#!/usr/bin/env node
// cv-page-fill.mjs — how much of a one-page CV's usable area the content fills.
//
// Shortlisted helper for the "fill the whole page" CV rule.
// Lives in data/tools (career-ops user layer) so updates never touch it.
//
// Usage: node data/tools/cv-page-fill.mjs <cv.html> [--format=a4|letter] [--margin=0.45in]
// Prints JSON: { fillPct, contentPx, usablePx, format, margin }.
// Margin defaults to config/profile.yml style.margin, then 0.6in (the
// generate-pdf.mjs default). Exit 0 always; the caller judges the number.

import { readFileSync } from 'fs';
import { resolve } from 'path';
import { pathToFileURL } from 'url';
import { chromium } from 'playwright';

const args = process.argv.slice(2);
const htmlPath = args.find(a => !a.startsWith('--'));
if (!htmlPath) {
  console.error('Usage: node data/tools/cv-page-fill.mjs <cv.html> [--format=a4|letter] [--margin=0.45in]');
  process.exit(1);
}
const opt = name => args.find(a => a.startsWith(`--${name}=`))?.split('=')[1];

function profileMargin() {
  try {
    const yml = readFileSync(resolve('config/profile.yml'), 'utf8');
    const m = yml.match(/^style:\s*\n(?:\s+.*\n)*?\s+margin:\s*"?([\d.]+in)"?/m);
    return m ? m[1] : null;
  } catch {
    return null;
  }
}

const format = (opt('format') || 'a4').toLowerCase();
const margin = opt('margin') || profileMargin() || '0.6in';
const marginPx = parseFloat(margin) * 96;
const page = format === 'letter' ? { w: 8.5 * 96, h: 11 * 96 } : { w: 210 / 25.4 * 96, h: 297 / 25.4 * 96 };
const usableW = page.w - 2 * marginPx;
const usableH = page.h - 2 * marginPx;

const browser = await chromium.launch();
try {
  const tab = await browser.newPage({ viewport: { width: Math.round(usableW), height: Math.round(usableH) } });
  await tab.emulateMedia({ media: 'print' });
  await tab.goto(pathToFileURL(resolve(htmlPath)).href);
  await tab.addStyleTag({ content: `:root { --page-margin: ${margin}; } html, body { margin: 0 !important; }` });
  const { contentPx, minFontPx, smallest } = await tab.evaluate(() => {
    const el = document.querySelector('.page') || document.body;
    // Smallest font among elements that actually render text on the page, for
    // the "no squinting" house rule (minimum 10pt).
    let minFontPx = Infinity;
    let smallest = '';
    for (const node of el.querySelectorAll('*')) {
      const ownText = [...node.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
      if (!ownText) continue;
      const cs = getComputedStyle(node);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const size = parseFloat(cs.fontSize);
      if (size < minFontPx) {
        minFontPx = size;
        smallest = `${node.tagName.toLowerCase()}.${node.className || ''}`;
      }
    }
    return { contentPx: el.getBoundingClientRect().height, minFontPx, smallest };
  });
  console.log(JSON.stringify({
    fillPct: Math.round((contentPx / usableH) * 100),
    contentPx: Math.round(contentPx),
    usablePx: Math.round(usableH),
    minFontPt: Math.round(minFontPx * 0.75 * 10) / 10,
    smallestElement: smallest,
    format,
    margin,
  }));
} finally {
  await browser.close();
}
