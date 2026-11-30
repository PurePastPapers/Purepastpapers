import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, stat } from 'node:fs/promises';
import { spawnSync } from 'node:child_process';
const root = new URL('../', import.meta.url);
const read = path => readFile(new URL(path, root), 'utf8');
test('public HTML stays aligned with the live merged content and works without scripts', async () => {
  const build = spawnSync(process.execPath, ['tools/public/build.mjs', '--check'], {cwd: root, encoding:'utf8'});
  assert.equal(build.status, 0, build.stdout + build.stderr);
  const subjects = JSON.parse(await read('data/subjects.json'));
  for (const [path, canonical] of [['index.html','/'],['papers/index.html','/papers/'],['subjects/index.html','/subjects/']]) {
    const html = await read(path);
    assert.ok(html.includes(`<link rel="canonical" href="https://purepastpapers.com${canonical}"`));
    assert.match(html, /<h1>/);
    assert.match(html, /<meta property="og:image" content="https:\/\/purepastpapers.com\//);
    for (const [,href] of html.matchAll(/(?:href|src)="(\/[^"#?]*)[^"#]*"/g)) {
      if (href === '/') continue;
      const asset = href.endsWith('/') ? `${href}index.html` : href;
      assert.ok((await stat(new URL(asset.slice(1), root))).isFile(), `${path}: missing ${href}`);
    }
    if (path !== 'index.html') {
      assert.doesNotMatch(html, /<script/);
      for (const subject of subjects) assert.ok(html.includes(encodeURIComponent(subject.subject_id)), subject.subject_id);
    }
  }
});
test('sitemap lists only actual public pages and private responses keep their rules', async () => {
  const sitemap = await read('sitemap.xml');
  const locs = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m=>m[1]);
  assert.deepEqual(locs,['https://purepastpapers.com/','https://purepastpapers.com/papers/','https://purepastpapers.com/subjects/','https://purepastpapers.com/privacy/']);
  assert.match(await read('robots.txt'), /Sitemap: https:\/\/purepastpapers.com\/sitemap.xml/);
  const headers = await read('_headers');
  assert.match(headers, /\/study-summary\/\n  Cache-Control: private, no-store\n  X-Robots-Tag: noindex, nofollow, noarchive/);
  assert.match(await read('wrangler.jsonc'), /"not_found_handling": "404-page"/);
  assert.match(await read('404.html'), /content="noindex, nofollow"/);
});
