import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { /* skipped below */ }

test('actual Drama and French resources move from both question views to marking', { skip: !chromium }, async t => {
  const { server, base } = await startTestServer();
  t.after(() => server.kill());
  const browser = await chromium.launch();
  t.after(() => browser.close());
  const page = await browser.newPage();
  await page.route('**/*', r => r.request().url().startsWith(base) ? r.continue() : r.abort());
  await page.goto(base + '/');
  for (const path of ['aqadrama/AQA_7262_2022_JUNE_W', 'aqaalfren/AQA_7652_2020_NOVEMBER_01']) {
    const q = JSON.parse(readFileSync(new URL('../data/packs/' + path + '.json', import.meta.url))).questions[0];
    const result = await page.evaluate(async q => {
      const { questionBody, linkedReferences, markSchemeBody } = await import('/js/ui/question-view.js');
      const links = fragment => {
        const template = document.createElement('template');
        template.innerHTML = String(fragment);
        return [...template.content.querySelectorAll('a')].map(a => a.href);
      };
      return { single: links(questionBody(q)), linked: links(linkedReferences({ parts: [q] })), review: links(markSchemeBody(q)) };
    }, q);
    const item = q.context.official_resources.find(r => /transcript|examiner report/i.test(r.label));
    assert.ok(item, path);
    assert.ok(!result.single.includes(item.url), path);
    assert.ok(!result.linked.includes(item.url), path);
    assert.equal(result.review.filter(url => url === item.url).length, 1, path);
    for (const r of q.context.official_resources.filter(r => r.kind === 'source_booklet')) {
      assert.ok(result.single.includes(r.url) && result.linked.includes(r.url));
    }
  }
});
