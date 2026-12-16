import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { questionBody } from '../js/ui/question-view.js';

const cases = [
  ['EDX_9MA0_2020_OCTOBER_01', 'Q14_U02', 7, 42, /40 cm.*20 cm.*until the balloon is empty/],
  ['EDX_9MA0_2020_OCTOBER_31', 'Q01_U02', 7, 2, /P\(B\) = 0\.4/],
  ['EDX_9MA0_2025_JUNE_02', 'Q09_U02', 3, 22, /N = 3000 when t = T/],
];

const reviews = JSON.parse(readFileSync(new URL('../data/imports/maths/part-display-overrides.json', import.meta.url)));
for (const [paper, part, marks, page, given] of cases) {
  test(paper + ' ' + part + ' displays the source condition before the prompt', t => {
    const id = paper + '_' + part;
    const pack = JSON.parse(readFileSync(new URL('../data/packs/maths/' + paper + '.json', import.meta.url)));
    const q = pack.questions.find(question => question.question_id === id);
    assert.equal(q.marks, marks);
    assert.equal(q.provenance.question_source_sha256, reviews[id].source_sha256);
    assert.match(q.provenance.prompt_context_review, new RegExp('Question paper page ' + page + '\\.'));
    assert.equal(q.content.question_html, reviews[id].question_html);
    // Markup is audited text without attributes. The browser sanitizer needs a template host.
    globalThis.document = { createElement: () => ({ innerHTML: '', content: { childNodes: [] } }) };
    t.after(() => { delete globalThis.document; });
    const body = String(questionBody(q));
    assert.match(body.replace(/<[^>]+>/g, ''), given);
    assert.ok(body.indexOf(q.content.question_html) < body.indexOf(q.content.question_image_url));
  });
}
