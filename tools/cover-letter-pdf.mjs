#!/usr/bin/env node
// cover-letter-pdf.mjs — render a cover letter with the candidate's phone link.
//
// Shortlisted helper for cover letters. Same
// steps as generate-cover-letter.mjs main() (build HTML from the payload, run
// the shared fact gate, render through generate-pdf.mjs as kind "cover"), plus
// two the shipped script does not do: the phone number links to
// config/profile.yml candidate.phone_link, and the built HTML is saved beside
// the PDF so data/tools/cv-page-fill.mjs can measure it.
//
// Usage: node data/tools/cover-letter-pdf.mjs <payload.json> [--report NNN]
// The payload is the generate-cover-letter.mjs schema; output_path names the PDF.

import { readFileSync, writeFileSync } from 'fs';
import { resolve } from 'path';
import * as yaml from 'js-yaml';
import { buildHtml, letterInputTexts, safeOutputPath } from '../../generate-cover-letter.mjs';
import { assertFacts, printFactWarnings } from '../../verify-cv-facts.mjs';

const args = process.argv.slice(2);
const payloadPath = args.find(a => !a.startsWith('--') && args[args.indexOf(a) - 1] !== '--report');
const reportNum = args.includes('--report') ? args[args.indexOf('--report') + 1] : undefined;
if (!payloadPath) {
  console.error('Usage: node data/tools/cover-letter-pdf.mjs <payload.json> [--report NNN]');
  process.exit(1);
}

const escapeHtml = s => String(s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const payload = JSON.parse(readFileSync(resolve(payloadPath), 'utf8'));
const outputPath = resolve(safeOutputPath(payload.output_path));
let html = buildHtml(payload);

// Link the phone number, which generate-cover-letter.mjs prints as plain text.
const phone = payload.candidate?.phone;
const phoneLink = (yaml.load(readFileSync(resolve('config/profile.yml'), 'utf8')) || {}).candidate?.phone_link;
if (phone && phoneLink) {
  const text = escapeHtml(phone);
  if (!html.includes(text)) {
    console.error(`Phone "${phone}" not found in the rendered letter; link not set.`);
    process.exit(1);
  }
  html = html.replace(text, `<a href="${escapeHtml(phoneLink)}">${text}</a>`);
  console.log(`Phone link set: ${phoneLink}`);
}

const factCheck = assertFacts(html, { label: 'cover letter', planTexts: letterInputTexts(payload) });
if (factCheck.verdict === 'warn') printFactWarnings(factCheck, console.error);

const htmlPath = outputPath.replace(/\.pdf$/i, '.html');
writeFileSync(htmlPath, html);
console.log(`Cover letter HTML: ${htmlPath}`);

const { renderHtmlToPdf } = await import('../../generate-pdf.mjs');
await renderHtmlToPdf(html, outputPath, { reportNum, kind: 'cover', inputPath: htmlPath });
console.log(`Cover letter PDF: ${outputPath}`);
