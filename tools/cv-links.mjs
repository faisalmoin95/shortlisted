#!/usr/bin/env node
// cv-links.mjs — add the candidate's own hyperlinks to a built CV.
//
// Shortlisted helper. Lives in data/tools (career-ops user layer) so career-ops
// updates never touch it. build-cv-html.mjs links
// the phone to tel: and leaves employer names as plain text; this rewrites the
// built HTML from config/profile.yml:
//   candidate.phone_link     → href of the phone number
//   candidate.company_links  → { "Company as in cv.md": "https://..." },
//                              wraps each matching employer name in a link
// Run it after build-cv-html.mjs and before verify-cv-facts / generate-pdf.
//
// Usage: node data/tools/cv-links.mjs <cv.html>
// Both links are optional. Exit 1 only when a configured phone link cannot be set.

import { readFileSync, writeFileSync } from 'fs';
import { resolve } from 'path';
import * as yaml from 'js-yaml';

const htmlPath = process.argv[2];
if (!htmlPath) {
  console.error('Usage: node data/tools/cv-links.mjs <cv.html>');
  process.exit(1);
}

const escapeHtml = s => String(s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const isHttps = u => typeof u === 'string' && /^https:\/\//.test(u);

const candidate = (yaml.load(readFileSync(resolve('config/profile.yml'), 'utf8')) || {}).candidate || {};
let html = readFileSync(resolve(htmlPath), 'utf8');
let ok = true;

// Phone number → candidate.phone_link.
const phoneLink = candidate.phone_link;
if (!phoneLink) {
  console.log('No candidate.phone_link in config/profile.yml; phone stays a tel: link.');
} else if (!isHttps(phoneLink)) {
  console.error('config/profile.yml candidate.phone_link is not an https:// URL.');
  ok = false;
} else if (html.includes(`href="${escapeHtml(phoneLink)}"`)) {
  console.log(`Phone link already set: ${phoneLink}`);
} else {
  const telLinks = html.match(/<a href="tel:[^"]*">/g) || [];
  if (telLinks.length === 1) {
    html = html.replace(telLinks[0], `<a href="${escapeHtml(phoneLink)}">`);
    console.log(`Phone link set: ${phoneLink}`);
  } else {
    console.error(`Expected exactly one tel: link, found ${telLinks.length}.`);
    ok = false;
  }
}

// Employer names → candidate.company_links.
const links = candidate.company_links || {};
html = html.replace(/<span class="job-company">([\s\S]*?)<\/span>/g, (whole, inner) => {
  if (/<a\s/.test(inner)) return whole; // already linked
  const name = inner.trim();
  const entry = Object.entries(links).find(([company]) => escapeHtml(company) === name);
  if (!entry || !isHttps(entry[1])) {
    // Optional: employer names stay plain text unless you add them to candidate.company_links.
    if (Object.keys(links).length) console.log(`No https:// company_links entry for "${name}"; left as plain text.`);
    return whole;
  }
  console.log(`Company link set: ${entry[0]} → ${entry[1]}`);
  return `<span class="job-company"><a href="${escapeHtml(entry[1])}">${inner}</a></span>`;
});

writeFileSync(resolve(htmlPath), html);
process.exit(ok ? 0 : 1);
