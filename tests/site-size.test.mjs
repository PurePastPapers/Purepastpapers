// wrangler.jsonc deploys this checkout as Cloudflare Workers static assets.
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { statSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const STATIC_FILE_LIMIT = 20_000;
const STATIC_FILE_BYTES = 25 * 1024 * 1024;

function listing(output) {
  return output.split('\0').filter(Boolean);
}

test('deployment excludes review inputs and preserves declared textbook runtime files', () => {
  const inputs = [
    'data/imports/maths/coverage.json', 'data/imports/politics/review.json',
    'supabase/config.toml', 'js/vendor/supabase/build-lock.json',
    'js/vendor/flashcards/sql-wasm-node.cjs', 'assets/references/maths-textbook-contents/P1.png',
    'data/packs/edxialmaths/EDX_IAL_P1_2025_JUNE.json', 'data/edxialmaths-assets/EDX_IAL_P1_2025_JUNE.json',
    'data/specs/EDX_IAL_MATH_YMA01.json',
    'data/packs/edxurdu/EDX_1UR0_2020_NOVEMBER_1F.json', 'data/edxurdu-assets/EDX_1UR0_2020_NOVEMBER_1F.json',
    'data/packs/ocrgcselatin/OCR_J282_2024_JUNE_04.json', 'data/ocrgcselatin-assets/OCR_J282_2024_JUNE_04.json',
    '.agents/rules/purepastpapers.md', '.wrangler/state.json', '.env.production',
  ];
  const subjects = JSON.parse(readFileSync(path.join(root, 'data/subjects.json'), 'utf8'));
  const runtime = [
    ...subjects.flatMap(subject => Object.values(subject.textbooks || {})).map(file => `data/${file}`),
    'js/vendor/supabase/supabase-js-2.119.2.mjs',
    'js/vendor/supabase/LICENSE.txt',
    'js/vendor/supabase/licenses/supabase-auth-js-LICENSE.txt',
    'js/vendor/supabase/licenses/supabase-phoenix-LICENSE.md',
  ];
  const ignored = new Set(listing(execFileSync('git',
    ['-c', 'core.excludesFile=.assetsignore', 'check-ignore', '--no-index', '-z', '--stdin'],
    { cwd: root, encoding: 'utf8', input: [...inputs, ...runtime].join('\0') + '\0' })));
  for (const file of inputs) assert(ignored.has(file), `${file} must stay private to the build`);
  for (const file of runtime) {
    assert(!ignored.has(file), `${file} is required at runtime`);
    assert(statSync(path.join(root, file)).isFile(), `${file} must exist`);
  }
});

test('published files fit Cloudflare Workers static asset limits', (t) => {
  const git = (args, options = {}) => execFileSync('git', args, {cwd: root, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, ...options});
  const candidates = new Set(listing(git(['ls-files', '-z', '--cached', '--others', '--exclude-standard'])));
  const ignored = new Set(listing(git(
    ['-c', 'core.excludesFile=.assetsignore', 'check-ignore', '--no-index', '-z', '--stdin'],
    {input: [...candidates].join('\0') + '\0'},
  )));
  let count = 0;
  let largest = {name: '', size: 0};
  for (const name of candidates) {
    if (ignored.has(name)) continue;
    const file = statSync(path.join(root, name), {throwIfNoEntry: false});
    if (!file?.isFile()) continue;
    count++;
    if (file.size > largest.size) largest = {name, size: file.size};
  }
  assert(count > 0, 'No deployable assets were measured');
  assert(count <= STATIC_FILE_LIMIT, `${count} files exceed the Cloudflare static asset limit`);
  assert(largest.size <= STATIC_FILE_BYTES, `${largest.name} exceeds the Cloudflare per-asset limit`);
  t.diagnostic(`${count.toLocaleString('en-GB')} assets, largest ${largest.name} at ${largest.size.toLocaleString('en-GB')} bytes`);
});
