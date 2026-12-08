// The publish-time data cache (tools/perf/build-data-cache.mjs) must change speed only:
// every subject has to load exactly as it does from the original files.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import test from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { publishedFilter } from '../tools/perf/assets-ignore.mjs';

const ROOT = resolve(fileURLToPath(new URL('..', import.meta.url)));

test('the .assetsignore reader matches how Cloudflare treats the rules under /data/', () => {
  const published = publishedFilter([
    '/data/imports/*', '!/data/imports/maths/', '/data/imports/maths/*', '!/data/imports/maths/links.json',
    '/data/packs/geog/HELD.json', '/data/packs/psych/*', '!/data/packs/psych/OK.json',
  ].join('\n'));
  assert.equal(published('imports/maths/links.json'), true);
  assert.equal(published('imports/maths/other.json'), false);
  assert.equal(published('imports/other/deep/file.json'), false);
  assert.equal(published('packs/geog/HELD.json'), false);
  assert.equal(published('packs/geog/FREE.json'), true);
  assert.equal(published('packs/psych/OK.json'), true);
  assert.equal(published('packs/psych/NO.json'), false);
  assert.equal(published('specs/ANY.json'), true);
});

test('every subject loads the same from the data cache as from the original files', { timeout: 600_000 }, async () => {
  const out = mkdtempSync(join(tmpdir(), 'ppp-data-cache-'));
  test.after?.(() => rmSync(out, { recursive: true, force: true }));
  execFileSync(process.execPath, [join(ROOT, 'tools/perf/build-data-cache.mjs'), '--out', out], { stdio: 'pipe' });
  const manifest = JSON.parse(readFileSync(join(out, 'cache-manifest.json'), 'utf8'));
  const published = publishedFilter(readFileSync(join(ROOT, '.assetsignore'), 'utf8'));

  // Nothing held back from the live site may be published inside a bundle.
  const index = JSON.parse(readFileSync(join(ROOT, 'data/packs/index.json'), 'utf8'));
  for (const entry of index.packs) {
    if (entry.enabled !== false && manifest.packs[entry.subject_id]) assert.ok(published(`packs/${entry.file}`), entry.file);
  }
  for (const path of Object.keys(manifest.files)) assert.ok(published(path), path);

  const memory = new Map();
  globalThis.localStorage = { getItem: k => memory.get(k) ?? null, setItem: (k, v) => memory.set(k, String(v)), removeItem: k => memory.delete(k), key: i => [...memory.keys()][i] ?? null, get length() { return memory.size; } };
  let useCache = false;
  const requested = [];
  globalThis.fetch = async (input) => {
    let path = fileURLToPath(new URL(String(input)));
    requested.push(path);
    const data = join(ROOT, 'data');
    if (path === join(data, 'cache-manifest.json') || path.startsWith(join(data, 'cache') + '/')) path = join(out, path.slice(data.length + 1));
    if (!useCache && path.endsWith('cache-manifest.json')) return new Response('', { status: 404 });
    if (!existsSync(path)) return new Response('', { status: 404 });
    return new Response(readFileSync(path), { status: 200 });
  };
  const url = pathToFileURL(join(ROOT, 'js/data/content-repository.js')).href;
  const original = await import(`${url}?original`);
  const cached = await import(`${url}?cached`);
  const subjects = JSON.parse(readFileSync(join(ROOT, 'data/subjects.json'), 'utf8'));
  const view = (bundle) => JSON.stringify({ papers: bundle.papers, questions: bundle.questions, spec: bundle.spec });
  let checked = 0;
  for (const { subject_id: id } of subjects) {
    useCache = false;
    let before;
    try { before = view(await original.getBundle(id)); } catch { continue; }
    useCache = true;
    requested.length = 0;
    const after = view(await cached.getBundle(id));
    assert.equal(after, before, `${id} differs when loaded from the cache`);
    if (manifest.packs[id]) {
      assert.ok(!requested.some(path => path.includes(`${join('data', 'packs')}/`) && !path.endsWith('index.json')), `${id} still fetched pack files one by one`);
    }
    original.invalidateContent();
    cached.invalidateContent();
    checked += 1;
  }
  assert.ok(checked > 150, `only ${checked} subjects checked`);
});
