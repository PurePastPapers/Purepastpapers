#!/usr/bin/env node
// Prints the daily revision brief from the owner's private study summary.
//
//   node tools/study-summary/daily.mjs            fetch from Supabase (key header added by the
//                                                 cloud environment's network secret)
//   PPP_SUMMARY_KEY=... node tools/...daily.mjs   send the key from this shell instead
//   node tools/study-summary/daily.mjs --json     also print the top topics as JSON
//   node tools/study-summary/daily.mjs --week week.json --month month.json   use saved summaries
//
// See docs/private-study-summary.md ("Daily revision message") for setup and revocation.

import { readFile } from 'node:fs/promises';
import { SUPABASE_PUBLISHABLE_KEY, SUPABASE_URL } from '../../js/config/supabase.config.js';
import { studyRange } from '../../js/engine/study-summary.js';
import { buildReport } from './report.mjs';

const args = process.argv.slice(2);
const option = (name) => { const index = args.indexOf(name); return index >= 0 ? args[index + 1] : null; };

// The content repository fetches /data with fetch(); serve file: URLs from disk in Node.
const networkFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => {
  const url = input instanceof URL ? input : new URL(String(input));
  if (url.protocol !== 'file:') return networkFetch(input, init);
  try {
    return new Response(await readFile(url), { headers: { 'Content-Type': 'application/json' } });
  } catch {
    return new Response('', { status: 404 });
  }
};
const { getBundle, getSubjects, specIndex } = await import('../../js/data/content-repository.js');

async function fetchSummary({ from, to }) {
  const headers = { apikey: SUPABASE_PUBLISHABLE_KEY, 'Content-Type': 'application/json' };
  if (process.env.PPP_SUMMARY_KEY) headers['X-Summary-Key'] = process.env.PPP_SUMMARY_KEY;
  const response = await networkFetch(`${SUPABASE_URL}/rest/v1/rpc/study_summary_by_key`, {
    method: 'POST', headers, body: JSON.stringify({ p_from: from, p_to: to }),
  });
  if (!response.ok) {
    const reason = response.status === 404 ? 'the key was refused or the summary is switched off'
      : (await response.text()).slice(0, 300);
    throw new Error(`Study summary request failed (HTTP ${response.status}): ${reason}`);
  }
  return response.json();
}

const load = async (file) => JSON.parse(await readFile(file, 'utf8'));
const week = option('--week') ? await load(option('--week')) : await fetchSummary(studyRange(7));
const month = option('--month') ? await load(option('--month')) : await fetchSummary(studyRange(30));

const subjects = await getSubjects();
const known = new Set(subjects.map((subject) => subject.subject_id));
const wanted = new Set([...(month.enrolled || []), ...month.activity.map((row) => row.subject_id), ...(month.results || []).map((row) => row.subject_id)]);
if (month.activity.some((row) => !row.subject_id)) for (const id of known) wanted.add(id);
const bundles = new Map();
for (const id of wanted) {
  if (!known.has(id)) continue;
  try { bundles.set(id, await getBundle(id)); } catch (error) { console.error(`Skipped ${id}: ${error.message}`); }
}

const report = buildReport({ week, month, bundles, specIndex });
console.log(report.text);
if (args.includes('--json')) console.log(JSON.stringify(report.topics, null, 2));
