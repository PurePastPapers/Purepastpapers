// Builds the data cache the site reads first (js/data/content-repository.js):
//
//   data/cache/<hash>.json      content-hashed, minified copies of the data files the
//                               site fetches, plus ONE file per subject holding all of
//                               its question packs (a subject used to need up to 330
//                               separate requests)
//   data/cache-manifest.json    which hashed file to use for each path and subject, and
//                               each subject's question availability for a visitor with
//                               no saved choices (so "Choose a subject" no longer
//                               downloads every question bank just to label its cards)
//
// Runs on every Cloudflare publish (wrangler.jsonc "build"), so it never goes stale.
// Both outputs are git-ignored. The original files stay published unchanged: the AI
// marking function reads the per-paper packs, and the site falls back to them if the
// manifest is missing.
//
//   node tools/perf/build-data-cache.mjs                 build into data/
//   node tools/perf/build-data-cache.mjs --out <dir>     build into <dir> instead

import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { publishedFilter } from './assets-ignore.mjs';
import { landingTotals } from './landing-totals.mjs';
import { collectReviewAvailability, writeReviewAvailability } from './examki-review-availability.mjs';
import { REVIEW_AVAILABILITY_BUCKETS } from '../../js/examki/review-availability.js';

const ROOT = resolve(fileURLToPath(new URL('../..', import.meta.url)));
const DATA = join(ROOT, 'data');
// --out <dir> writes cache/ and cache-manifest.json there instead (tests use this so
// the browser tests running alongside keep seeing the repo without a cache).
const outAt = process.argv.indexOf('--out');
const OUT = outAt > 0 ? resolve(process.argv[outAt + 1]) : DATA;
const CACHE = join(OUT, 'cache');
const MANIFEST = join(OUT, 'cache-manifest.json');
const started = Date.now();

const readJson = (path) => JSON.parse(readFileSync(join(DATA, path), 'utf8'));
const hashOf = (text) => createHash('sha256').update(text).digest('hex').slice(0, 20);

rmSync(CACHE, { recursive: true, force: true });
rmSync(MANIFEST, { force: true });
mkdirSync(CACHE, { recursive: true });

// Cloudflare refuses any single file over 25 MiB; a subject over this limit keeps
// loading its packs one by one.
const MAX_FILE_BYTES = 20 * 1024 * 1024;
const written = new Set();
function store(value) {
  const text = JSON.stringify(value);
  if (Buffer.byteLength(text) > MAX_FILE_BYTES) return null;
  const hash = hashOf(text);
  if (!written.has(hash)) {
    writeFileSync(join(CACHE, `${hash}.json`), text);
    written.add(hash);
  }
  return hash;
}

// Files .assetsignore keeps off the live site must not reach it inside a bundle.
// Anything held back leaves that file or subject uncached.
const published = publishedFilter(readFileSync(join(ROOT, '.assetsignore'), 'utf8'));

// 1. Plain data files, under the same names the site asks for.
const files = {};
const add = (path) => {
  const hash = existsSync(join(DATA, path)) && published(path) ? store(readJson(path)) : null;
  if (hash) files[path] = hash;
};
add('subjects.json');
add('packs/index.json');
for (const dir of ['specs', 'papers', 'questions', 'curriculum']) {
  if (!existsSync(join(DATA, dir))) continue;
  for (const name of readdirSync(join(DATA, dir)).sort()) if (name.endsWith('.json')) add(`${dir}/${name}`);
}
const subjects = readJson('subjects.json');
for (const subject of subjects) for (const path of Object.values(subject.textbooks || {})) if (typeof path === 'string') add(path);

// 2. One file per subject with its packs, in index order (as getPacks loads them).
const index = readJson('packs/index.json');
const bySubject = new Map();
for (const entry of index.packs || []) {
  if (entry.enabled === false) continue;
  if (!entry.subject_id) throw new Error(`Pack ${entry.file} has no subject_id: every subject would load it, so it cannot be bundled.`);
  if (!bySubject.has(entry.subject_id)) bySubject.set(entry.subject_id, []);
  bySubject.get(entry.subject_id).push(entry);
}
const packs = {};
for (const [subjectId, entries] of bySubject) {
  const held = entries.find(entry => !published(`packs/${entry.file}`));
  if (held) { console.warn(`${subjectId}: ${held.file} is not published, so this subject is not bundled`); continue; }
  const hash = store(entries.map(entry => ({ ...readJson(`packs/${entry.file}`), file: entry.file })));
  if (hash) packs[subjectId] = hash;
  else console.warn(`${subjectId}: packs over ${MAX_FILE_BYTES} bytes together, left as separate files`);
}

// 3. Availability, with the site's own code and a guest's empty progress.
const store_ = new Map();
globalThis.localStorage = {
  getItem: key => store_.get(key) ?? null, setItem: (key, value) => store_.set(key, String(value)),
  removeItem: key => store_.delete(key), clear: () => store_.clear(),
  key: i => [...store_.keys()][i] ?? null, get length() { return store_.size; },
};
globalThis.sessionStorage = globalThis.localStorage;
const nativeFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => {
  const url = new URL(typeof input === 'string' ? input : input.url ?? String(input));
  if (url.protocol !== 'file:') return nativeFetch(input, init);
  const path = fileURLToPath(url);
  if (!existsSync(path)) return new Response('Not found', { status: 404 });
  return new Response(readFileSync(path), { status: 200, headers: { 'content-type': 'application/json' } });
};
const repository = await import(pathToFileURL(join(ROOT, 'js/data/content-repository.js')).href);
const student = await import(pathToFileURL(join(ROOT, 'js/ui/student.js')).href);

const totals = landingTotals(published);
const availability = {};
const reviewAvailability = Array.from({ length: REVIEW_AVAILABILITY_BUCKETS }, () => new Map());
let reviewComplete = true;
let failed = 0;
for (const subject of subjects) {
  try {
    const bundle = await repository.getBundle(subject.subject_id);
    const guest = student.scopeBundle(bundle, { preferences: null });
    const result = student.questionAvailability(guest);
    const { state, modes } = result;
    const paths = ['specs', 'papers', 'questions'].map(dir => `${dir}/${subject.subject_id}.json`);
    if (paths.every(published) && (bySubject.get(subject.subject_id) || []).every(entry => published(`packs/${entry.file}`))) {
      totals.add(guest, student.bundleLeaves(guest), result);
      collectReviewAvailability(bundle, reviewAvailability);
    } else {
      reviewComplete = false;
    }
    availability[subject.subject_id] = { state, modes };
  } catch (error) {
    failed += 1; // the site checks this subject live, as before
    console.warn(`availability skipped for ${subject.subject_id}: ${error.message}`);
  }
  repository.invalidateContent(); // keep memory flat across 200+ subjects
}

writeReviewAvailability(OUT, reviewAvailability, reviewComplete && !failed);
writeFileSync(MANIFEST, JSON.stringify({ version: 1, built_at: new Date().toISOString(), files, packs, availability, totals: failed ? undefined : totals.read() }));

if (!failed) console.log('Public catalogue:', totals.read());
console.log(`data cache: ${written.size} files, ${Object.keys(packs).length} subject pack files, `
  + `${Object.keys(availability).length} availability entries (${failed} skipped) in ${((Date.now() - started) / 1000).toFixed(1)} s`);
