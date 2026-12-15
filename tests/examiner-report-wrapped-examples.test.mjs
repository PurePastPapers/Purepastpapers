import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reportPanel } from '../js/data/examiner-reports.js';
import { sectionsFor } from '../js/engine/examiner-report.js';

const paperId = 'EDX_9BN0_2023_JUNE_03';
const load = kind => JSON.parse(readFileSync(new URL(`../data/${kind}/biology/${paperId}.json`, import.meta.url)));
const report = load('reports');
const pack = load('packs');

for (const [suffix, sectionId, start, page, sentenceEnd, fragment] of [
  ['Q06_U02', 's21', 35, 39, 'gene mutation that gained the mark.', 'mark.'],
  ['Q08_U01', 's29', 55, 56, 'next example for a clue.', 'clue.'],
  ['Q08_U02', 's30', 57, 57, 'decide on your behalf.', 'on your behalf.'],
]) {
  test(`9BN0/03 June 2023 ${suffix} keeps the wrapped line inside its example`, () => {
    assert.equal(report.source_sha256, '0650799d4f1b2b644e94de8615988ee6df7b0aecc16a1b611c317dffc1d71f5d');
    const key = paperId + '_' + suffix;
    const unit = pack.questions.find(q => q.question_id === key);
    const { matches } = sectionsFor(unit, report);
    const { section } = matches.find(m => m.relation === 'own' && m.section.id === sectionId);
    assert.equal(section.paras.filter(p => p.k === 'ex' && p.t.endsWith(sentenceEnd)).length, 1);
    assert.ok(!section.paras.some(p => p.t.trim() === fragment));
    for (const view of ['question', 'scheme']) {
      const rendered = String(reportPanel({ key, units: [unit], paper: pack.papers[0], view, verifiedReport: report }));
      const examples = rendered.match(/<details class="er-ex">[\s\S]*?<\/details>/)?.[0];
      assert.ok(examples?.includes(sentenceEnd + '</li>'));
      assert.ok(examples.includes(`#page=${page}"`));
      const visible = rendered.replace(examples, '');
      assert.ok(visible.includes(`#page=${start}"`));
      assert.ok(!visible.includes('>' + fragment + '<'));
      assert.ok(!visible.includes(sentenceEnd));
    }
  });
}
