// The Cloudflare build watch paths in tools/perf/watch-paths.mjs may only skip pushes that
// change nothing Cloudflare publishes or builds from. GitHub's Verify must keep running on
// every push regardless.
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { WATCH_EXCLUDE, WATCH_INCLUDE, buildInputs, isExcluded, matchesRule, wouldBuild } from '../tools/perf/watch-paths.mjs';

const root = fileURLToPath(new URL('..', import.meta.url));
const git = (args, input) => execFileSync('git', args, { cwd: root, encoding: 'utf8', input, maxBuffer: 64 * 1024 * 1024 });
const listing = (output) => output.split('\0').filter(Boolean);

test('rules use only the wildcard forms Cloudflare accepts', () => {
  for (const rule of [...WATCH_INCLUDE, ...WATCH_EXCLUDE]) {
    assert.ok(!rule.slice(1, -1).includes('*'), `${rule}: "*" may only start or end a rule`);
    assert.ok(!rule.includes(','), `${rule}: the dashboard splits rules on commas`);
  }
  assert.equal(matchesRule('docs/*', 'docs/audits/a/b.md'), true, '"*" crosses folders');
  assert.equal(matchesRule('*README.md', 'tools/x/README.md'), true);
  assert.equal(matchesRule('docs/*', 'js/docs/x.js'), false);
});

test('no published file is skipped', () => {
  const tracked = listing(git(['ls-files', '-z']));
  const ignored = new Set(listing(git(['-c', 'core.excludesFile=.assetsignore', 'check-ignore', '--no-index', '-z', '--stdin'], tracked.join('\0') + '\0')));
  const published = tracked.filter(path => !ignored.has(path));
  assert.ok(published.length > 1000, 'published files were not listed');
  assert.deepEqual(published.filter(isExcluded), []);
  // The build writes data/cache/ and data/cache-manifest.json; they are published too.
  assert.equal(isExcluded('data/cache/0123456789abcdef0123.json') || isExcluded('data/cache-manifest.json'), false);
});

test('no input of the publish build is skipped', () => {
  const inputs = buildInputs();
  for (const path of ['tools/perf/build-data-cache.mjs', 'tools/perf/assets-ignore.mjs', 'tools/perf/landing-totals.mjs',
    'js/data/content-repository.js', 'js/ui/student.js', 'wrangler.jsonc', '.assetsignore', 'package-lock.json']) {
    assert.ok(inputs.includes(path), `${path} should be traced as a build input`);
  }
  assert.deepEqual(inputs.filter(isExcluded), []);
});

test('docs- and test-only pushes skip Cloudflare; anything else builds', () => {
  assert.equal(wouldBuild(['docs/SITE-SIZE.md', 'tests/site-size.test.mjs', 'README.md']), false);
  assert.equal(wouldBuild(['.github/workflows/verify.yml', 'supabase/migrations/1_x.sql', 'supabase/tests/x.sql']), false);
  assert.equal(wouldBuild(['docs/x.md', 'js/main.js']), true);
  assert.equal(wouldBuild(['tools/perf/landing-totals.mjs']), true);
  assert.equal(wouldBuild(['tools/igcsehist/package.py']), false, 'Python authoring scripts are never published');
  assert.equal(wouldBuild(['tools/igcsehist/catalogue.mjs']), true, 'tools/ stays watched');
  assert.equal(wouldBuild(['supabase/config.toml']), true);
  assert.equal(wouldBuild([]), true, 'Cloudflare builds pushes with no file changes');
  assert.equal(wouldBuild(['docs/x.md'], 20), true, 'Cloudflare builds pushes of 20+ commits');
});

test('GitHub Verify runs on every pull request and every push to main', () => {
  const workflow = readFileSync(new URL('../.github/workflows/verify.yml', import.meta.url), 'utf8');
  const on = workflow.slice(workflow.indexOf('\non:'), workflow.indexOf('\npermissions:'));
  assert.match(on, /pull_request:/);
  assert.match(on, /branches: \[main\]/);
  assert.doesNotMatch(on, /paths(-ignore)?:/, 'Verify must not filter by path');
});
